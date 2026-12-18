"""Run the 12-turn scripted session from the brief and print a Markdown transcript."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agent import run_agent
from src.memory import Memory, MAX_CONTEXT_TOKENS

TOOLS = {"get_order_details", "check_delay_compensation", "predict_refund_risk", "search_policy"}

TURNS = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?",
]


def main():
    session = Memory()
    print("| Turn | User | Answer | Tools called | Buffer view (tokens) | Older turns dropped | Recalled turns |")
    print("|---:|---|---|---|---:|---|---|")
    for number, text in enumerate(TURNS, 1):
        result = run_agent(text, session)
        tools = [t["action"] for t in result["trace"] if t["action"] in TOOLS]
        recalled = next((t["observation"] for t in result["trace"] if t["action"] == "memory_recall"), [])
        recalled_text = "; ".join(f"turn {r['turn_number']} ({r['similarity']:.4f})" for r in recalled) or "none"
        answer = result["answer"].replace("\n", " ").replace("|", "/")
        dropped = f"yes ({session.view_dropped} turns)" if session.view_dropped else "no"
        assert session.view_tokens <= MAX_CONTEXT_TOKENS
        print(f"| {number} | {text} | {answer} | {', '.join(tools) or 'none'} | "
              f"{session.view_tokens} | {dropped} | {recalled_text} |")


if __name__ == "__main__":
    main()
