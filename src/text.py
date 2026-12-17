
import re

from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from nltk.stem import PorterStemmer


# Initialise the stemmer and stop-word list
stemmer = PorterStemmer()
stop_words = set(ENGLISH_STOP_WORDS)


def clean_text(s):
    """
    Clean ticket text by:
    1. Lowercasing
    2. Removing URLs
    3. Removing user mentions
    4. Removing order references
    5. Removing hashtags
    6. Removing punctuation and digits
    7. Tokenising into words
    """

    if not isinstance(s, str):
        return ""

    # 1. Convert to lowercase
    text = s.lower()

    # 2. Remove web addresses
    text = re.sub(r"https?://\S+|www\.\S+", " ", text)

    # 3. Remove user mentions
    text = re.sub(r"@\w+", " ", text)

    # 4. Remove order references, including ORD000123
    text = re.sub(r"\border\s*#?\s*ord\d+\b", " ", text)
    text = re.sub(r"#?ord\d+\b", " ", text)

    # 5. Remove hashtags
    text = re.sub(r"#\w+", " ", text)

    # 6. Remove punctuation and digits
    text = re.sub(r"[^a-z\s]", " ", text)

    # 7. Tokenise into words
    tokens = re.findall(r"\b[a-z]+\b", text)

    return " ".join(tokens)


def preprocess(s):
    """
    Apply clean_text, remove stop words,
    and perform Porter stemming.
    """

    tokens = clean_text(s).split()

    # Remove stop words
    tokens = [word for word in tokens if word not in stop_words]

    # Apply stemming
    tokens = [stemmer.stem(word) for word in tokens]

    return " ".join(tokens)


import math
from collections import Counter


def tfidf_manual(corpus, doc_index, term):
    """
    Calculate TF-IDF manually.

    TF = count of term in document / total terms in document

    IDF = log(total documents / documents containing term)

    TF-IDF = TF * IDF
    """

    documents = [doc.split() for doc in corpus]

    # Select the required document
    document = documents[doc_index]

    # Calculate term frequency
    term_count = document.count(term)
    total_terms = len(document)

    if total_terms == 0 or term_count == 0:
        return 0.0

    tf = term_count / total_terms

    # Calculate inverse document frequency
    total_documents = len(documents)

    documents_containing_term = sum(
        1 for doc in documents if term in doc
    )

    idf = math.log(total_documents / documents_containing_term)

    # Calculate TF-IDF
    return tf * idf


# --------------------------------------------------
# Final ticket classification function using MLP
# --------------------------------------------------

_classifier_model = None
_sentence_model = None
_classifier_classes = None


def _load_ticket_classifier():
    """
    Load the saved MLP classifier and sentence embedding model.
    Models are loaded only once.
    """
    global _classifier_model
    global _sentence_model
    global _classifier_classes

    if _classifier_model is None:

        import torch
        import torch.nn as nn
        from sentence_transformers import SentenceTransformer

        class TicketMLP(nn.Module):

            def __init__(self, input_dim, output_dim):
                super().__init__()

                self.network = nn.Sequential(
                    nn.Linear(input_dim, 128),
                    nn.ReLU(),
                    nn.Dropout(0.3),

                    nn.Linear(128, 64),
                    nn.ReLU(),
                    nn.Dropout(0.2),

                    nn.Linear(64, output_dim)
                )

            def forward(self, x):
                return self.network(x)

        checkpoint = torch.load(
            "models/ticket_mlp_v1.pt",
            map_location="cpu",
            weights_only=True
        )

        _classifier_classes = checkpoint["classes"]

        _classifier_model = TicketMLP(
            checkpoint["input_dim"],
            checkpoint["num_classes"]
        )

        _classifier_model.load_state_dict(
            checkpoint["model_state_dict"]
        )

        _classifier_model.eval()

        _sentence_model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

    return _classifier_model, _sentence_model, _classifier_classes


def classify_ticket(text):
    """
    Classify a customer support ticket using sentence embeddings
    and the trained MLP model.

    Returns:
        category: Predicted ticket category
        confidence: Prediction confidence between 0 and 1
    """
    import torch

    model, sentence_model, classes = _load_ticket_classifier()

    # Lightly clean the input without stemming
    cleaned_text = clean_text(text)

    # Generate 384-dimensional sentence embedding
    embedding = sentence_model.encode(
        [cleaned_text],
        convert_to_numpy=True
    )

    # Convert embedding to PyTorch tensor
    input_tensor = torch.tensor(
        embedding,
        dtype=torch.float32
    )

    # Predict category and confidence
    model.eval()

    with torch.no_grad():
        logits = model(input_tensor)
        probabilities = torch.softmax(logits, dim=1)

        confidence, predicted_index = torch.max(
            probabilities,
            dim=1
        )

    category = classes[predicted_index.item()]
    confidence_score = confidence.item()

    return category, confidence_score
