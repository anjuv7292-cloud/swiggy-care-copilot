"""Integrated Swiggy Care Copilot agent.

run_agent() works in four stages: Perceive, Reason, Act and Observe.
The rule table it follows (R1 to R6) is documented in docs/agent_report.md.
"""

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


MIN_POLICY_SCORE = 0.20  # same top-1 cosine threshold as MIN_SCORE in src/llm.py

MEMORY_PHRASES = [
    "remind me", "what is my name", "what's my name", "which order",
    "what is my order", "what was my order", "what did i ask earlier",
    "what did i ask before", "what was my earlier question",
]
COMPENSATION_WORDS = ["compensation", "wallet credit", "credit for", "compensate"]
LATE_PHRASES = ["very late", "delivery was late", "arrived late", "delayed"]
RISK_PHRASES = ["refund risk", "risk score", "high risk"]


def run_agent(message, session=None):
    """Answer one customer message and return the answer and a trace.

    Args:
        message: The customer's message.
        session: An existing Memory object. A new one is created if None.

    Returns:
        Dictionary with the answer, the perceived input, the ticket
        category and confidence, the trace and the session. Every trace
        entry has the keys thought, action, action_input and observation.
    """
    if session is None:
        session = Memory()

    trace = []
    perceived = {"text": message, "order_ids": [], "category": "unknown", "confidence": 0.0}

    def record(thought, action, action_input, observation):
        trace.append({
            "thought": thought,
            "action": action,
            "action_input": action_input,
            "observation": observation,
        })

    def finish(response):
        session.add_turn("AI", response)
        return {
            "answer": response,
            "response": response,
            "input": perceived,
            "category": perceived["category"],
            "confidence": float(perceived["confidence"]),
            "trace": trace,
            "session": session,
        }

    def memory_context():
        """Build the key facts, buffer view and recalled turns for the prompt."""
        facts = session.key_facts
        recalled = [
            item for item in session.recall(message, k=3)
            if item["turn_number"] < session.turn_number
        ][:2]
        record(
            "Add the key facts, the buffer view and the two most similar earlier turns to the prompt.",
            "memory_recall",
            {"query": message, "k": 2},
            recalled,
        )
        recalled_text = "\n".join(
            f"Turn {item['turn_number']} (similarity {item['similarity']:.4f}): {item['text']}"
            for item in recalled
        ) or "none"
        history = (
            f"Key facts: name={facts.get('customer_name', 'unknown')}, "
            f"city={facts.get('city', 'unknown')}, "
            f"last order={facts.get('last_order_id', 'none')}\n"
            f"Buffer view:\n{session.history_for_prompt()}\n"
            f"Recalled turns:\n{recalled_text}"
        )
        return history, recalled

    def observe(chunks, history, thought):
        """Send the tool results and memory to mock_llm through build_prompt."""
        prompt = build_prompt(message, chunks, history=history)
        response = mock_llm(prompt)
        record(thought, "mock_llm", {"context_tags": [c["policy_id"] for c in chunks]}, response)
        return response

    # 1. PERCEIVE
    if not isinstance(message, str) or not message.strip():
        record("R1: the message is empty, so there is nothing to act on and no tool is called.",
               "none", {}, "No tools executed.")
        return finish("Please type your question or describe the problem so I can help you.")

    message = message.strip()
    session.add_turn("user", message)
    lower = message.lower()

    category, confidence = classify_ticket(message)
    order_ids = [oid.upper() for oid in re.findall(r"\bORD\d+\b", message, flags=re.IGNORECASE)]
    perceived.update({"text": message, "order_ids": order_ids,
                      "category": category, "confidence": float(confidence)})

    # 2. REASON
    malformed = [oid for oid in order_ids if not re.fullmatch(r"ORD\d{6}", oid)]
    if malformed:
        record("R1: the order ID is malformed (it must be ORD followed by six digits), so no tool is called.",
               "none", {"order_ids": malformed}, "No tools executed.")
        return finish("I'm sorry, I couldn't recognise that order ID. Please share it as ORD "
                      "followed by six digits, for example ORD000266.")

    is_memory_question = any(p in lower for p in MEMORY_PHRASES) and not order_ids
    is_compensation = any(w in lower for w in COMPENSATION_WORDS)
    mentions_late = any(p in lower for p in LATE_PHRASES)
    is_late = category == "late_delivery" or mentions_late
    is_risk = any(p in lower for p in RISK_PHRASES)
    is_greeting = bool(re.match(r"(hi|hello|hey|good (morning|afternoon|evening))\b", lower)) and "?" not in message

    remembered_id = session.key_facts.get("last_order_id")
    order_id = None
    if order_ids:
        order_id = order_ids[-1]
        rule_thought = (f"R3: the message contains the well-formed order ID {order_id}, so look it up "
                        f"and check P01 compensation, whatever the category ({category}).")
    elif (is_compensation or mentions_late) and remembered_id and not is_memory_question:
        order_id = remembered_id
        rule_thought = (f"R4: no order ID in the message, but it is about lateness or compensation, "
                        f"so use the remembered order {order_id}.")

    # 3. ACT and 4. OBSERVE
    if is_memory_question:
        history, recalled = memory_context()
        facts = session.key_facts
        if "which order" in lower or "my name" in lower:
            parts = []
            if "which order" in lower:
                parts.append(f"you complained about order {facts.get('last_order_id', 'that you have not mentioned yet')}")
            if "my name" in lower:
                parts.append(f"your name is {facts.get('customer_name', 'not shared yet')}")
            text = "From the key facts, " + " and ".join(parts) + "."
            thought = "R2: a memory question about the order or the name, so answer from the key facts."
        elif recalled:
            top = recalled[0]
            text = (f"In turn {top['turn_number']} you asked: \"{top['text']}\" "
                    f"(recalled from vector memory, similarity {top['similarity']:.4f}).")
            thought = "R2: a question about an earlier turn, so answer from the most similar recalled turn."
        else:
            text = "I couldn't find that earlier question in our conversation."
            thought = "R2: a question about an earlier turn, but nothing was recalled."
        response = observe([{"policy_id": "MEMORY", "text": text}], history, thought)
        return finish(response)

    if order_id:
        details = get_order_details(order_id)
        record(rule_thought, "get_order_details", {"order_id": order_id}, details)
        if "error" in details:
            return finish(f"I'm sorry, I couldn't find order {order_id}. "
                          "Please check the order ID and try again.")

        compensation = check_delay_compensation(order_id)
        record("Apply policy P01 to the order's delay.", "check_delay_compensation",
               {"order_id": order_id}, compensation)
        delay = compensation["delay_min"]
        amount = compensation["compensation_inr"]
        policy_id = compensation.get("policy_id", "P01")
        if amount:
            text = (f"Order {order_id} was delayed by {delay} minutes. Under policy {policy_id} "
                    f"you qualify for INR {amount} wallet credit.")
        else:
            text = (f"Order {order_id} was delayed by {delay} minutes, which is below the 30-minute limit "
                    f"in policy {policy_id}, so no late-delivery compensation applies (INR 0).")

        if is_risk:
            risk = predict_refund_risk(order_id)
            record("The customer asked about refund risk, so run the Part B model.",
                   "predict_refund_risk", {"order_id": order_id}, risk)
            if "error" not in risk:
                level = "at or above" if risk["high_risk"] else "below"
                text += f" The predicted refund risk score is {risk['risk_probability']:.1%}, which is {level} the risk threshold."

        details_text = ", ".join(f"{key}={value}" for key, value in details.items())
        chunks = [{"policy_id": policy_id, "text": text},
                  {"policy_id": "TOOL get_order_details", "text": details_text}]

        if not (is_late or is_compensation or is_risk):
            results = search_policy(message)["results"]
            record("R3: the message is about another issue as well, so also retrieve the relevant policy.",
                   "search_policy", {"query": message}, results)
            if results and results[0]["score"] >= MIN_POLICY_SCORE:
                chunks = results[:1] + chunks

        history, _ = memory_context()
        response = observe(chunks, history, "Answer from the first context chunk (the tool result or the policy).")
        return finish(response)

    if is_greeting:
        history, _ = memory_context()
        name = session.key_facts.get("customer_name")
        city = session.key_facts.get("city")
        text = f"Hello{' ' + name if name else ''}! Welcome to Swiggy Care"
        text += f". I have noted that you are from {city}" if city else ""
        text += ". How can I help you today?"
        response = observe([{"policy_id": "MEMORY", "text": text}], history,
                           "R5: a greeting, so no support tool is needed; greet using the key facts.")
        return finish(response)

    results = search_policy(message)["results"]
    record("R6: a policy question, so retrieve the top-3 policy sections.",
           "search_policy", {"query": message}, results)
    chunks = results[:1] if results and results[0]["score"] >= MIN_POLICY_SCORE else []
    history, _ = memory_context()
    response = observe(chunks, history,
                       f"Use the top policy only if its score is at least {MIN_POLICY_SCORE}; otherwise refuse.")
    return finish(response)
