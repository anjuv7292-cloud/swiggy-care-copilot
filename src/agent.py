
"""Integrated Swiggy Care Copilot agent."""

import re

from src.text import classify_ticket
from src.memory import Memory
from src.tools import (
    get_order_details,
    check_delay_compensation,
    predict_refund_risk,
    search_policy,
)
from src.llm import build_prompt, mock_llm


MIN_POLICY_SCORE = 0.25


def run_agent(message, session=None):
    """
    Process one customer message using perception, reasoning,
    tool execution and observation.

    Args:
        message: Customer's message.
        session: Existing Memory instance. A new one is created
                 when no session is supplied.

    Returns:
        Dictionary containing the answer, classification and trace.
    """

    if session is None:
        session = Memory()

    trace = []

    def record(thought, action, action_input, observation):
        trace.append({
            "thought": thought,
            "action": action,
            "action_input": action_input,
            "observation": observation,
        })

    def finish(response, category="unknown", confidence=0.0):
        session.add_turn("AI", response)

        return {
            "response": response,
            "category": category,
            "confidence": float(confidence),
            "trace": trace,
            "session": session,
        }

    # --------------------------------------------------
    # 1. PERCEIVE
    # --------------------------------------------------

    if not isinstance(message, str) or not message.strip():
        response = "Please enter a message so I can help you."
        record(
            "The customer message is empty or invalid.",
            "none",
            {},
            "No tools executed."
        )
        return finish(response)

    message = message.strip()
    session.add_turn("user", message)

    # Extract order-like identifiers.
    order_ids = re.findall(
        r"\bORD\d+\b",
        message,
        flags=re.IGNORECASE
    )

    order_ids = [order_id.upper() for order_id in order_ids]

    # Reject malformed order IDs before using any tools.
    malformed_ids = [
        order_id for order_id in order_ids
        if not re.fullmatch(r"ORD\d{6}", order_id)
    ]

    if malformed_ids:
        response = (
            "I couldn't recognise that order ID. "
            "Please provide an ID in the format ORD followed by six digits."
        )

        record(
            "The supplied order ID does not match the required format.",
            "none",
            {"order_ids": malformed_ids},
            "No tools executed."
        )

        return finish(response)

    category, confidence = classify_ticket(message)

    # Use the most recently remembered order when the customer
    # refers to it without repeating its ID.
    order_id = (
        order_ids[-1]
        if order_ids
        else session.key_facts.get("last_order_id")
    )

    record(
        "Classified the message and extracted its order reference.",
        "classify_ticket",
        {"message": message},
        {
            "category": category,
            "confidence": float(confidence),
            "order_id": order_id,
        }
    )

    lower_message = message.lower()

    # --------------------------------------------------
    # 2. REASON
    # --------------------------------------------------

    is_greeting = bool(
    re.match(r"^(hi|hello|hey)\b", lower_message)
    or re.fullmatch(
        r"(good morning|good afternoon|good evening)[!. ]*",
        lower_message
    ))

    is_memory_question = any(
        phrase in lower_message
        for phrase in [
            "remind me",
            "my name",
            "which order",
            "what did i ask earlier",
            "what did i ask before",
            "what was my earlier question",
        ]
    )

    is_compensation_question = any(
        word in lower_message
        for word in ["compensation", "wallet credit", "credit for", "compensate"]
    )

    is_late_delivery = (
        category == "late_delivery"
        or "very late" in lower_message
        or "delivery was late" in lower_message
    )

    is_risk_question = any(
        phrase in lower_message
        for phrase in ["refund risk", "risk score", "high risk"]
    )

    # --------------------------------------------------
    # 3. ACT
    # --------------------------------------------------

    # Greeting: no support tool is needed.
    if is_greeting:
        name = session.key_facts.get("customer_name")
        response = (
            f"Hello {name}! How can I help you today?"
            if name
            else "Hello! Welcome to Swiggy Care. How can I help you today?"
        )

        record(
            "This is a greeting and does not require policy retrieval.",
            "none",
            {},
            "Greeting response prepared."
        )

        return finish(response, category, confidence)

    # Memory questions: use persistent key facts and vector recall.
    if is_memory_question:
        facts = session.key_facts

        recalled = session.recall(message, k=5)
        earlier_turns = [
            item for item in recalled
            if item["turn_number"] < session.turn_number
        ]

        record(
            "The customer is asking about previous conversation details.",
            "memory_recall",
            {"query": message, "k": 5},
            earlier_turns
        )

        if "which order" in lower_message:
            remembered_order = facts.get("last_order_id")
            customer_name = facts.get("customer_name")

            if remembered_order:
                response = (
                    f"You complained about order {remembered_order}."
                )
                if customer_name:
                    response += f" Your name is {customer_name}."
            else:
                response = "I couldn't find an order ID in our conversation."

        elif "my name" in lower_message:
            customer_name = facts.get("customer_name")
            response = (
                f"Your name is {customer_name}."
                if customer_name
                else "You haven't shared your name with me yet."
            )

        else:
            # Find the most relevant earlier user message.
            relevant_turn = next(
                (
                    item for item in earlier_turns
                    if "mobile" in item["text"].lower()
                    or "number" in item["text"].lower()
                ),
                earlier_turns[0] if earlier_turns else None
            )

            if relevant_turn:
                response = (
                    "Earlier, you asked: "
                    f"'{relevant_turn['text']}'"
                )
            else:
                response = (
                    "I couldn't find that earlier question in our conversation."
                )

        return finish(response, category, confidence)

    # Order-specific processing.
    if order_id and (
        is_late_delivery
        or is_compensation_question
        or "order details" in lower_message
        or is_risk_question
    ):

        details = get_order_details(order_id)

        record(
            "Retrieve order details before performing further order actions.",
            "get_order_details",
            {"order_id": order_id},
            details
        )

        # An unknown order must stop here.
        if "error" in details:
            response = (
                "I'm sorry, but I couldn't find that order. "
                "Please check the order ID and try again."
            )
            return finish(response, category, confidence)

        # Late delivery or compensation request.
        if is_late_delivery or is_compensation_question:
            compensation = check_delay_compensation(order_id)

            record(
                "Calculate compensation using policy P01.",
                "check_delay_compensation",
                {"order_id": order_id},
                compensation
            )

            amount = compensation["compensation_inr"]
            delay = compensation["delay_min"]

            if amount:
                response = (
                    f"Your order was delayed by {delay} minutes. "
                    f"Under policy P01, you qualify for "
                    f"₹{amount} wallet credit."
                )
            else:
                response = (
                    f"Your order was delayed by {delay} minutes. "
                    "It does not qualify for late-delivery compensation "
                    "under policy P01."
                )

            return finish(response, category, confidence)

        # Explicit refund-risk request.
        if is_risk_question:
            risk = predict_refund_risk(order_id)

            record(
                "Predict the refund risk for the validated order.",
                "predict_refund_risk",
                {"order_id": order_id},
                risk
            )

            if "error" in risk:
                response = (
                    "I couldn't calculate the refund risk at this time."
                )
            else:
                response = (
                    f"The predicted refund risk is "
                    f"{risk['risk_probability']:.1%}. "
                    f"High risk: {'Yes' if risk['high_risk'] else 'No'}."
                )

            return finish(response, category, confidence)

    # --------------------------------------------------
    # POLICY QUESTION ROUTING
    # --------------------------------------------------

    policy_categories = {
        "refund_status",
        "wrong_or_missing_item",
        "payment_failure",
        "app_or_account",
        "food_quality",
        "late_delivery",
    }

    if category in policy_categories:
        policy_result = search_policy(message)
        results = policy_result["results"]

        record(
            "Retrieve the most relevant policy sections.",
            "search_policy",
            {"query": message},
            results
        )

        # Only sufficiently relevant policy content is supplied.
        selected_chunks = (
            results[:1]
            if results and results[0]["score"] >= MIN_POLICY_SCORE
            else []
        )

        # Build memory context for the policy prompt.
        key_facts = session.key_facts
        buffer_history = session.history_for_prompt()

        recalled = session.recall(message, k=2)
        recalled_context = "\n".join(
            f"Earlier user turn {item['turn_number']}: {item['text']}"
            for item in recalled
        )

        memory_context = (
            f"Key facts: {key_facts}\n"
            f"Recent conversation:\n{buffer_history}\n"
            f"Relevant earlier turns:\n{recalled_context}"
        )

        prompt = build_prompt(
            message,
            selected_chunks,
            history=memory_context
        )

        response = mock_llm(prompt)

        record(
            "Generate a response using only the retrieved policy context.",
            "mock_llm",
            {"policy_chunks": len(selected_chunks)},
            response
        )

        return finish(response, category, confidence)

    # --------------------------------------------------
    # FALLBACK
    # --------------------------------------------------

    response = (
        "I'm sorry, I couldn't determine the right way to help. "
        "Please provide a little more detail."
    )

    record(
        "No applicable action rule was identified.",
        "none",
        {},
        "No additional tools executed."
    )

    return finish(response, category, confidence)
