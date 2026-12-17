
import numpy as np
import pandas as pd
import torch

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, f1_score

from src.text import preprocess
import joblib

class TicketMLP(torch.nn.Module):

    def __init__(self, input_dim, output_dim):
        super().__init__()

        self.network = torch.nn.Sequential(
            torch.nn.Linear(input_dim, 128),
            torch.nn.ReLU(),
            torch.nn.Dropout(0.3),

            torch.nn.Linear(128, 64),
            torch.nn.ReLU(),
            torch.nn.Dropout(0.2),

            torch.nn.Linear(64, output_dim)
        )

    def forward(self, x):
        return self.network(x)

    


# 1. Load ticket data
tickets = pd.read_csv("data/raw/tickets.csv")

# 2. Load TF-IDF model
tfidf_artifact = joblib.load("models/ticket_tfidf_v1.pkl")
vectorizer = tfidf_artifact["vectorizer"]
tfidf_model = tfidf_artifact["model"]

# 3. Load sentence embeddings
X_embeddings = np.load("data/processed/ticket_embeddings.npy")

labels = tickets["category"].values

label_encoder = LabelEncoder()
y = label_encoder.fit_transform(labels)

# 4. Recreate the same stratified split
indices = np.arange(len(tickets))

train_idx, test_idx = train_test_split(
    indices,
    test_size=0.20,
    random_state=42,
    stratify=y
)

y_test = y[test_idx]

# 5. TF-IDF predictions
processed_texts = tickets["ticket_text"].fillna("").apply(preprocess)

X_tfidf = vectorizer.transform(processed_texts)
X_tfidf_test = X_tfidf[test_idx]

tfidf_predictions = label_encoder.transform(
    tfidf_model.predict(X_tfidf_test)
)

# 6. Load trained MLP
mlp_model = TicketMLP(384, len(label_encoder.classes_))

checkpoint = torch.load(
    "models/ticket_mlp_v1.pt",
    map_location="cpu",
    weights_only=True
)

mlp_model.load_state_dict(checkpoint["model_state_dict"])
mlp_model.eval()

X_test_tensor = torch.tensor(
    X_embeddings[test_idx],
    dtype=torch.float32
)

with torch.no_grad():
    outputs = mlp_model(X_test_tensor)
    mlp_predictions = torch.argmax(outputs, dim=1).numpy()

# 7. Compare performance
print("\nMODEL COMPARISON")
print("----------------")

print(
    "TF-IDF Accuracy:",
    round(accuracy_score(y_test, tfidf_predictions), 4)
)
print(
    "TF-IDF Macro-F1:",
    round(f1_score(y_test, tfidf_predictions, average="macro"), 4)
)

print(
    "MLP Accuracy:",
    round(accuracy_score(y_test, mlp_predictions), 4)
)
print(
    "MLP Macro-F1:",
    round(f1_score(y_test, mlp_predictions, average="macro"), 4)
)

# 8. Extract actual misclassified tickets
tfidf_wrong = np.where(tfidf_predictions != y_test)[0]
mlp_wrong = np.where(mlp_predictions != y_test)[0]

print("\nMISCLASSIFICATION COUNTS")
print("TF-IDF:", len(tfidf_wrong))
print("MLP:", len(mlp_wrong))

# Combine errors from both models and retain unique tickets
wrong_positions = sorted(
    set(tfidf_wrong.tolist() + mlp_wrong.tolist())
)

records = []

for position in wrong_positions:
    original_index = test_idx[position]

    actual = label_encoder.inverse_transform(
        [y_test[position]]
    )[0]

    tfidf_pred = label_encoder.inverse_transform(
        [tfidf_predictions[position]]
    )[0]

    mlp_pred = label_encoder.inverse_transform(
        [mlp_predictions[position]]
    )[0]

    records.append({
        "ticket_id": tickets.iloc[original_index]["ticket_id"],
        "ticket_text": tickets.iloc[original_index]["ticket_text"],
        "actual_category": actual,
        "tfidf_prediction": tfidf_pred,
        "mlp_prediction": mlp_pred,
        "tfidf_wrong": tfidf_pred != actual,
        "mlp_wrong": mlp_pred != actual
    })

error_df = pd.DataFrame(records)

# 9. Display at least five actual unique errors
print("\nMISCLASSIFIED TEST TICKETS")
print("--------------------------")

if len(error_df) == 0:
    print("No misclassified tickets found.")
else:
    print(error_df.head(15).to_string(index=False))

# 10. Save all misclassified examples
error_df.to_csv(
    "data/processed/ticket_misclassifications.csv",
    index=False
)

print("\nMisclassification analysis saved to:")
print("data/processed/ticket_misclassifications.csv")

