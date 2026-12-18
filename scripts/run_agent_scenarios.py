"""Run the eight single-message scenarios (fresh session each) and print a Markdown table."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.agent import run_agent

TOOLS = {"get_order_details", "check_delay_compensation", "predict_refund_risk", "search_policy"}

SCENARIOS = [
    ("My order ORD000266 was late. Will I get compensation?", "104 min, INR 100"),
    ("My order ORD000047 was late. Will I get compensation?", "58 min, INR 50"),
    ("My order ORD000009 was late. Will I get compensation?", "30 min, INR 50"),
    ("My order ORD000001 was late. Will I get compensation?", "29 min, INR 0"),
    ("My order ORD000002 was late. Will I get compensation?", "8 min, INR 0"),
    ("My order ORD999999 was late. Will I get compensation?", "only get_order_details, polite refusal"),
    ("My order ORD00026 was late. Will I get compensation?", "no tool, polite refusal"),
    ("How long does a card refund take?", "cites P02"),
]


def main():
    print("| # | Message | Tools called | Delay (min) | Compensation (INR) | Answer | Expected | Match |")
    print("|---:|---|---|---:|---:|---|---|---|")
    for number, (message, expected) in enumerate(SCENARIOS, 1):
        result = run_agent(message)
        tools = [t["action"] for t in result["trace"] if t["action"] in TOOLS]
        comp = next((t["observation"] for t in result["trace"] if t["action"] == "check_delay_compensation"), {})
        delay, amount = comp.get("delay_min", "-"), comp.get("compensation_inr", "-")
        answer = result["answer"].replace("\n", " ").replace("|", "/")
        if number <= 5:
            exp_delay, exp_amount = map(int, re.findall(r"\d+", expected))
            ok = delay == exp_delay and amount == exp_amount and tools == ["get_order_details", "check_delay_compensation"]
        elif number == 6:
            ok = tools == ["get_order_details"]
        elif number == 7:
            ok = tools == []
        else:
            ok = "[P02]" in answer
        print(f"| {number} | {message} | {', '.join(tools) or 'none'} | {delay} | {amount} | {answer} | {expected} | {'Yes' if ok else 'NO'} |")


if __name__ == "__main__":
    main()
