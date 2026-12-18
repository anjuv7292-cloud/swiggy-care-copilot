
import re
from pathlib import Path


POLICY_PATH = Path("data/raw/policies.md")


def load_handbook():
    """Load the complete policy handbook."""
    return POLICY_PATH.read_text(encoding="utf-8")


def find_policy_sections(text):
    """Identify policy sections and their character positions."""
    matches = list(
        re.finditer(r"^## (P\d{2}) - .+$", text, flags=re.MULTILINE)
    )

    sections = []

    for index, match in enumerate(matches):
        start = match.start()

        if index + 1 < len(matches):
            end = matches[index + 1].start()
        else:
            end = len(text)

        sections.append({
            "policy_id": match.group(1),
            "start": start,
            "end": end,
            "text": text[start:end].strip()
        })

    return sections


def chunk_sections(text):
    """Create one complete chunk for each policy section."""
    sections = find_policy_sections(text)

    chunks = []

    for section in sections:
        chunks.append({
            "chunk_id": section["policy_id"],
            "policy_id": section["policy_id"],
            "text": section["text"]
        })

    return chunks


def chunk_fixed(text, chunk_size=200):
    """Split the entire handbook into fixed-size character chunks."""
    sections = find_policy_sections(text)
    chunks = []

    for start in range(0, len(text), chunk_size):
        end = min(start + chunk_size, len(text))

        overlapping_policies = [
            section["policy_id"]
            for section in sections
            if start < section["end"] and end > section["start"]
        ]

        chunks.append({
            "chunk_id": f"FIXED_{len(chunks) + 1:03d}",
            "policy_ids": overlapping_policies,
            "start": start,
            "end": end,
            "text": text[start:end]
        })

    return chunks



# --------------------------------------------------
# TASK 2: EMBEDDINGS AND COSINE SIMILARITY
# --------------------------------------------------

import numpy as np
from itertools import combinations
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def cosine_sim(a, b):
    """
    Calculate cosine similarity manually using
    dot product and vector magnitudes.
    """
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)

    denominator = np.linalg.norm(a) * np.linalg.norm(b)

    if denominator == 0:
        return 0.0

    return float(np.dot(a, b) / denominator)


def embed_chunks(chunks, model):
    """Generate 384-dimensional embeddings for chunks."""
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True,
        convert_to_numpy=True
    )

    assert embeddings.shape[0] == len(chunks)
    assert embeddings.shape[1] == 384

    return embeddings


def verify_cosine_similarity(embedding_matrices):
    """
    Compare manual cosine similarity with sklearn
    across every unique pair in both matrices.
    """
    differences = []
    total_pairs = 0

    for matrix in embedding_matrices:
        for i, j in combinations(range(len(matrix)), 2):
            manual_score = cosine_sim(matrix[i], matrix[j])

            sklearn_score = cosine_similarity(
                matrix[i].reshape(1, -1),
                matrix[j].reshape(1, -1)
            )[0, 0]

            difference = abs(manual_score - sklearn_score)
            differences.append(difference)
            total_pairs += 1

    largest_difference = max(differences)

    assert largest_difference < 1e-6

    return total_pairs, largest_difference


def run_embedding_analysis():
    handbook = load_handbook()

    section_chunks = chunk_sections(handbook)
    fixed_chunks = chunk_fixed(handbook, chunk_size=200)

    print("\nLoading sentence-transformer model...")
    model = SentenceTransformer(MODEL_NAME)

    print("\nGenerating section chunk embeddings...")
    section_embeddings = embed_chunks(section_chunks, model)

    print("\nGenerating fixed-size chunk embeddings...")
    fixed_embeddings = embed_chunks(fixed_chunks, model)

    # Save both embedding matrices
    np.save(
        "data/processed/policy_section_embeddings.npy",
        section_embeddings
    )

    np.save(
        "data/processed/policy_fixed_embeddings.npy",
        fixed_embeddings
    )

    save_policy_store(
        section_chunks,
        section_embeddings,
        "data/processed/policy_section_store.json"
    )

    save_policy_store(
        fixed_chunks,
        fixed_embeddings,
        "data/processed/policy_fixed_store.json"
    )

    print("\nEMBEDDING RESULTS")
    print("-----------------")
    print("Section embedding shape:", section_embeddings.shape)
    print("Fixed-size embedding shape:", fixed_embeddings.shape)

    print("\nCOSINE SIMILARITY VALIDATION")
    print("---------------------------")

    total_pairs, largest_difference = verify_cosine_similarity(
        [section_embeddings, fixed_embeddings]
    )

    print("Total vector pairs tested:", total_pairs)
    print("Largest absolute difference:", largest_difference)
    print("Required maximum difference: 0.000001")
    print("Validation successful:", largest_difference < 1e-6)




# TASK 3: PERSISTENT POLICY RETRIEVAL STORE

import json


def save_policy_store(chunks, embeddings, store_path):
    """Save policy chunk IDs, original text, and embeddings."""
    store = []

    for chunk, embedding in zip(chunks, embeddings):
        store.append({
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk.get("policy_id", chunk.get("policy_ids", [])),
            "text": chunk["text"],
            "embedding": embedding.tolist()
        })

    store_path = Path(store_path)
    store_path.parent.mkdir(parents=True, exist_ok=True)

    with open(store_path, "w", encoding="utf-8") as file:
        json.dump(store, file, indent=2)

    print(f"Saved {len(store)} policy chunks to {store_path}")


def load_policy_store(store_path):
    """Load the saved policy retrieval store."""
    with open(store_path, "r", encoding="utf-8") as file:
        return json.load(file)


def retrieve(query, k=3, store="data/processed/policy_section_store.json"):
    """Retrieve the top k policy chunks using cosine similarity."""

    policy_store = load_policy_store(store)

    model = SentenceTransformer(MODEL_NAME, local_files_only=True)

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )[0]

    results = []

    for chunk in policy_store:
        chunk_embedding = np.array(chunk["embedding"])

        score = cosine_sim(query_embedding, chunk_embedding)

        results.append({
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk["policy_id"],
            "text": chunk["text"],
            "score": score
        })

    results.sort(key=lambda item: item["score"], reverse=True)

    return results[:k]

if __name__ == "__main__":
    print("Running policy chunking and embedding analysis...")

    handbook = load_handbook()
    section_chunks = chunk_sections(handbook)
    fixed_chunks = chunk_fixed(handbook, chunk_size=200)

    print("\nPOLICY CHUNKING RESULTS")
    print("-----------------------")
    print("Section chunks:", len(section_chunks))
    print("Fixed-size chunks:", len(fixed_chunks))

    run_embedding_analysis()
