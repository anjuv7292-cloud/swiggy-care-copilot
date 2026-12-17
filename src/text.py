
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
