import pandas as pd
import numpy as np

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from src.text import preprocess, tfidf_manual

# Load dataset
df = pd.read_csv("data/raw/tickets.csv")

# Preprocess tickets
corpus = df["ticket_text"].apply(preprocess).tolist()

# Bag of Words
bow_vectorizer = CountVectorizer()
bow_matrix = bow_vectorizer.fit_transform(corpus)

# TF-IDF
tfidf_vectorizer = TfidfVectorizer()
tfidf_matrix = tfidf_vectorizer.fit_transform(corpus)

# Vocabulary and sparsity
vocabulary_size = len(bow_vectorizer.vocabulary_)

bow_zero_percentage = (
    1 - bow_matrix.count_nonzero() / (bow_matrix.shape[0] * bow_matrix.shape[1])
) * 100

tfidf_zero_percentage = (
    1 - tfidf_matrix.count_nonzero() / (tfidf_matrix.shape[0] * tfidf_matrix.shape[1])
) * 100

print("\nBAG OF WORDS AND TF-IDF RESULTS")
print("--------------------------------")
print("Total tickets:", len(corpus))
print("Vocabulary size:", vocabulary_size)
print("Bag of Words matrix shape:", bow_matrix.shape)
print("Bag of Words zero cells (%):", round(bow_zero_percentage, 4))
print("TF-IDF matrix shape:", tfidf_matrix.shape)
print("TF-IDF zero cells (%):", round(tfidf_zero_percentage, 4))

# Select first ticket containing refund
selected_index = next(
    (i for i, doc in enumerate(corpus) if "refund" in doc.split()),
    None
)

if selected_index is None:
    raise ValueError("No ticket containing refund was found.")

selected_document = corpus[selected_index]
tokens = selected_document.split()

# Manual TF-IDF calculation
term = "refund"
term_count = tokens.count(term)
total_terms = len(tokens)
total_documents = len(corpus)

documents_containing_term = sum(
    1 for doc in corpus if term in doc.split()
)

tf = term_count / total_terms
idf = np.log(total_documents / documents_containing_term)
manual_score = tfidf_manual(corpus, selected_index, term)

print("\nMANUAL TF-IDF CALCULATION")
print("--------------------------------")
print("Selected ticket index:", selected_index)
print("Original ticket:", df.loc[selected_index, "ticket_text"])
print("Preprocessed ticket:", selected_document)
print("Term:", term)
print("TF:", term_count, "/", total_terms, "=", round(tf, 6))
print("IDF: log(", total_documents, "/", documents_containing_term, ") =", round(idf, 6))
print("Manual TF-IDF:", round(manual_score, 6))

# Calculate scores for all unique terms in selected ticket
term_scores = {
    word: tfidf_manual(corpus, selected_index, word)
    for word in set(tokens)
}

top_terms = sorted(
    term_scores.items(),
    key=lambda item: item[1],
    reverse=True
)[:5]

print("\nTOP FIVE TERMS BY MANUAL TF-IDF")
for word, score in top_terms:
    print(word, ":", round(score, 6))
