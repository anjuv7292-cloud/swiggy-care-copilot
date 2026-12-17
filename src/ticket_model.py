
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    f1_score
)

from src.text import preprocess


# 1. Load ticket dataset
tickets = pd.read_csv("data/raw/tickets.csv")

X = tickets["ticket_text"].fillna("").apply(preprocess)
y = tickets["category"]


# 2. Stratified 80/20 train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# 3. TF-IDF vectorization
# Fit only on training data to prevent data leakage
vectorizer = TfidfVectorizer()

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)


# 4. Train Logistic Regression
model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

model.fit(X_train_tfidf, y_train)


# 5. Generate predictions
y_pred = model.predict(X_test_tfidf)


# 6. Evaluate model
print("\nTF-IDF + LOGISTIC REGRESSION RESULTS")
print("------------------------------------")

print("\nTraining data shape:", X_train_tfidf.shape)
print("Testing data shape:", X_test_tfidf.shape)

print("\nClassification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

macro_f1 = f1_score(y_test, y_pred, average="macro")
print("Macro-F1 Score:", round(macro_f1, 4))

print("\nConfusion Matrix:")
labels = model.classes_

cm = confusion_matrix(y_test, y_pred, labels=labels)
print(pd.DataFrame(
    cm,
    index=labels,
    columns=labels
))


# 7. Save trained model and vectorizer
model_artifact = {
    "vectorizer": vectorizer,
    "model": model,
    "labels": list(labels)
}

joblib.dump(
    model_artifact,
    "models/ticket_tfidf_v1.pkl"
)

print("\nModel saved to models/ticket_tfidf_v1.pkl")
