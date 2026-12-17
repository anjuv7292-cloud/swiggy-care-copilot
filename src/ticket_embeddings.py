
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from src.text import clean_text


# 1. Load ticket dataset
tickets = pd.read_csv("data/raw/tickets.csv")

# Use lightly cleaned text, NOT stemmed text
texts = tickets["ticket_text"].fillna("").astype(str).apply(clean_text).tolist()


# 2. Load pretrained sentence embedding model
print("Loading all-MiniLM-L6-v2 model...")

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


# 3. Generate sentence embeddings
print("Generating ticket embeddings...")

embeddings = model.encode(
    texts,
    show_progress_bar=True,
    convert_to_numpy=True
)


# 4. Validate embedding dimensions
print("\nEMBEDDING RESULTS")
print("-----------------")

print("Number of tickets:", len(texts))
print("Embedding shape:", embeddings.shape)

assert embeddings.shape[0] == len(texts)
assert embeddings.shape[1] == 384

print("Validation successful: 384 dimensions per ticket.")


# 5. Save embeddings
np.save("data/processed/ticket_embeddings.npy", embeddings)

# Save ticket labels separately
tickets[["ticket_id", "category"]].to_csv(
    "data/processed/ticket_labels.csv",
    index=False
)

print("\nEmbeddings saved to data/processed/ticket_embeddings.npy")
print("Labels saved to data/processed/ticket_labels.csv")
