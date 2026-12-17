from src.text import clean_text, preprocess

samples = [
    "I was promised a refund but nothing has come back!!!",
    "Please check @support #urgent order #ORD000123",
    "Visit https://help.example.com/t/6474 for details",
    "My ORDER is delayed by 45 minutes!!!",
    "GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED"
]

print("CLEANING AND PREPROCESSING TESTS")

for sample in samples:
    print("\nOriginal:", sample)
    print("Cleaned:", clean_text(sample))
    print("Preprocessed:", preprocess(sample))
