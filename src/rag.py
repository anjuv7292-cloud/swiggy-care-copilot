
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


# --------------------------------------------------
# TASK 4: RETRIEVAL EVALUATION
# --------------------------------------------------

EVALUATION_QUESTIONS = [
    {
        "question": "My food arrived more than an hour late. What compensation do I get?",
        "expected": "P01"
    },
    {
        "question": "How long will it take to get my money back after cancelling?",
        "expected": "P02"
    },
    {
        "question": "My order is missing raita. What can I do?",
        "expected": "P03"
    },
    {
        "question": "My biryani arrived cold and soggy. Can I get a refund?",
        "expected": "P04"
    },
    {
        "question": "My UPI payment was deducted but no order was placed.",
        "expected": "P05"
    },
    {
        "question": "Can I pay 3000 rupees using cash on delivery?",
        "expected": "P06"
    },
    {
        "question": "Can I cancel my order immediately after placing it?",
        "expected": "P07"
    },
    {
        "question": "Can I combine two promo codes on one order?",
        "expected": "P08"
    },
    {
        "question": "How do I update my registered mobile number?",
        "expected": "P09"
    },
    {
        "question": "The app freezes when I open my cart. What should I do?",
        "expected": "P10"
    },
    {
        "question": "Do Gold members pay delivery fees on small orders?",
        "expected": "P11"
    },
    {
        "question": "My complaint has not been resolved for three days. How can I escalate it?",
        "expected": "P12"
    }
]


STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "i", "my", "me", "to", "of", "for", "on",
    "in", "and", "or", "can", "do", "does", "how",
    "what", "when", "will", "it", "get", "we",
    "you", "your", "be", "after", "with", "from"
}


def keyword_retrieve(query, k=3, store="data/processed/policy_section_store.json"):
    """Rank policy chunks by query-word overlap."""

    policy_store = load_policy_store(store)

    query_words = {
        word.lower()
        for word in re.findall(r"\b\w+\b", query)
        if word.lower() not in STOPWORDS
    }

    results = []

    for chunk in policy_store:
        chunk_words = {
            word.lower()
            for word in re.findall(r"\b\w+\b", chunk["text"])
            if word.lower() not in STOPWORDS
        }

        matched_words = query_words.intersection(chunk_words)

        results.append({
            "chunk_id": chunk["chunk_id"],
            "policy_id": chunk["policy_id"],
            "text": chunk["text"],
            "score": len(matched_words),
            "matched_words": sorted(matched_words)
        })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:k]


def hybrid_retrieve(query, k=3):
    """Combine semantic similarity and keyword evidence."""

    semantic_results = retrieve(
        query,
        k=12,
        store="data/processed/policy_section_store.json"
    )

    keyword_results = keyword_retrieve(
        query,
        k=12,
        store="data/processed/policy_section_store.json"
    )

    keyword_scores = {
        item["policy_id"]: item["score"]
        for item in keyword_results
    }

    for item in semantic_results:
        keyword_score = keyword_scores.get(item["policy_id"], 0)

        item["semantic_score"] = item["score"]
        item["keyword_score"] = keyword_score

        # Semantic similarity remains the main signal.
        item["score"] = (
            0.7 * item["semantic_score"]
            + 0.3 * (keyword_score / 5)
        )

    semantic_results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return semantic_results[:k]


# TASK 4: RETRIEVAL EVALUATION

def is_correct(result, expected):
    """Check whether a retrieved chunk contains the expected policy."""
    policy_id = result["policy_id"]

    if isinstance(policy_id, list):
        return expected in policy_id

    return policy_id == expected


def run_retrieval_evaluation():
    """Compare semantic, fixed-size, and keyword retrieval."""

    methods = {
        "Section": {
            "store": "data/processed/policy_section_store.json",
            "function": retrieve
        },
        "Fixed": {
            "store": "data/processed/policy_fixed_store.json",
            "function": retrieve
        },
        "Keyword": {
            "store": "data/processed/policy_section_store.json",
            "function": keyword_retrieve
        }
    }

    results_by_method = {}

    for method_name, method in methods.items():
        print(f"\nEvaluating {method_name} retrieval...")

        method_results = []

        for item in EVALUATION_QUESTIONS:
            query = item["question"]
            expected = item["expected"]

            results = method["function"](
                query,
                k=3,
                store=method["store"]
            )

            top1_correct = is_correct(results[0], expected)
            top3_correct = any(
                is_correct(result, expected)
                for result in results
            )

            method_results.append({
                "question": query,
                "expected": expected,
                "results": results,
                "top1_correct": top1_correct,
                "top3_correct": top3_correct
            })

        results_by_method[method_name] = method_results

    print("\nRETRIEVAL EVALUATION SUMMARY")
    print("=" * 65)

    for method_name, method_results in results_by_method.items():
        hit1 = sum(item["top1_correct"] for item in method_results)
        hit3 = sum(item["top3_correct"] for item in method_results)

        print(f"\n{method_name} retrieval:")
        print(f"Hit@1: {hit1}/12 ({hit1 / 12 * 100:.2f}%)")
        print(f"Hit@3: {hit3}/12 ({hit3 / 12 * 100:.2f}%)")

    print("\nTOP-1 RESULTS FOR EACH QUESTION")
    print("=" * 65)

    for index, item in enumerate(EVALUATION_QUESTIONS, start=1):
        print(f"\n{index}. {item['question']}")
        print(f"Expected policy: {item['expected']}")

        for method_name, method_results in results_by_method.items():
            top1 = method_results[index - 1]["results"][0]
            policy_id = top1["policy_id"]

            if isinstance(policy_id, list):
                policy_id = "/".join(policy_id)

            print(
                f"{method_name}: {policy_id} "
                f"(score: {top1['score']:.4f})"
            )

    print("\nKEYWORD RETRIEVAL FAILURE CASES")
    print("=" * 65)

    for index, item in enumerate(EVALUATION_QUESTIONS):
        keyword_result = results_by_method["Keyword"][index]
        section_result = results_by_method["Section"][index]

        if (
            not keyword_result["top3_correct"]
            and section_result["top3_correct"]
        ):
            print(f"\nQuestion: {item['question']}")
            print(f"Expected: {item['expected']}")
            print(
                "Keyword matched words:",
                keyword_result["results"][0]["matched_words"]
            )
            print("Section semantic retrieval found the correct policy.")

    print("\nSECTION SEMANTIC RETRIEVAL FAILURES")
    print("=" * 65)

    for index, item in enumerate(EVALUATION_QUESTIONS):
        result = results_by_method["Section"][index]

        if not result["top3_correct"]:
            print(f"\nQuestion: {item['question']}")
            print(f"Expected policy: {item['expected']}")
            print("Top results:")

            for retrieved in result["results"]:
                print(
                    retrieved["policy_id"],
                    f"score: {retrieved['score']:.4f}"
                )

    return results_by_method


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
