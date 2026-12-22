"""Part D hallucination check: run answer() on the 12 in-scope and 3 out-of-scope questions."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.llm import answer
from src.rag import retrieve

REFUSAL = "No policy found for this question."
IN_SCOPE = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12"),
]
OUT_OF_SCOPE = [
    "What is the capital of Australia?",
    "Recommend a good laptop under 60000 rupees",
    "How do I invest in mutual funds?",
]

min_score = re.search(r"MIN_SCORE\s*=\s*([0-9.]+)", (ROOT / "src" / "llm.py").read_text()).group(1)
print(f"MIN_SCORE = {min_score} (top-1 cosine, src/llm.py)\n")
print("| # | Question | Expected | Top-1 score | Cited | Result |")
print("|---|---|---|---|---|---|")
correct = refused = 0
for i, (q, gold) in enumerate(IN_SCOPE, 1):
    score = retrieve(q, k=1)[0]["score"]
    m = re.search(r"\[(P\d{2})\]", answer(q))
    cited = m.group(1) if m else "refused"
    ok = cited == gold
    correct += ok
    print(f"| {i} | {q} | {gold} | {score:.4f} | {cited} | {'correct' if ok else 'wrong'} |")
for j, q in enumerate(OUT_OF_SCOPE, 13):
    score = retrieve(q, k=1)[0]["score"]
    ok = answer(q).strip() == REFUSAL
    refused += ok
    print(f"| {j} | {q} | refuse | {score:.4f} | {'refused' if ok else 'answered'} | {'correct' if ok else 'wrong'} |")
print(f"\nIn-scope with the correct policy ID: {correct}/12")
print(f"Out-of-scope correctly refused: {refused}/3")
