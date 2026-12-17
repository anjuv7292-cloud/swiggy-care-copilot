
import os
import random

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

# 1. Set random seeds for reproducibility
random.seed(42)
np.random.seed(42)
torch.manual_seed(42)

# 2. Load sentence embeddings and labels
print("Loading ticket embeddings and labels...")

X = np.load("data/processed/ticket_embeddings.npy")
labels_df = pd.read_csv("data/processed/ticket_labels.csv")

y_text = labels_df["category"].values

# 3. Validate dataset
assert X.shape[0] == len(y_text), "Embeddings and labels do not match."
assert X.shape[1] == 384, "Expected 384 embedding dimensions."

print("Embedding shape:", X.shape)
print("Number of tickets:", len(y_text))

# 4. Encode category labels as integers
label_encoder = LabelEncoder()
y = label_encoder.fit_transform(y_text)

num_classes = len(label_encoder.classes_)

print("Categories:", list(label_encoder.classes_))

# 5. Stratified 80/20 train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("\nTRAINING AND TESTING SPLIT")
print("Training samples:", len(X_train))
print("Testing samples:", len(X_test))

# 6. Convert data into PyTorch tensors
X_train_tensor = torch.tensor(X_train, dtype=torch.float32)
X_test_tensor = torch.tensor(X_test, dtype=torch.float32)

y_train_tensor = torch.tensor(y_train, dtype=torch.long)
y_test_tensor = torch.tensor(y_test, dtype=torch.long)

# 7. Define the neural network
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


model = TicketMLP(
    input_dim=384,
    output_dim=num_classes
)

# 8. Define loss function and optimizer
criterion = nn.CrossEntropyLoss()

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=0.001,
    weight_decay=0.01
)

EPOCHS = 150

# 9. Train the MLP model
print("\nSTARTING MLP TRAINING...")

for epoch in range(EPOCHS):

    # Step 1: Set model to training mode
    model.train()

    # Step 2: Clear previous gradients
    optimizer.zero_grad()

    # Step 3: Forward pass
    outputs = model(X_train_tensor)

    # Step 4: Calculate loss
    loss = criterion(outputs, y_train_tensor)

    # Step 5: Backpropagation
    loss.backward()

    # Step 6: Update model weights
    optimizer.step()

    if (epoch + 1) % 10 == 0:
        print(
            f"Epoch [{epoch + 1}/{EPOCHS}], "
            f"Loss: {loss.item():.4f}"
        )

# 10. Evaluate the model
print("\nEVALUATING MLP MODEL...")

model.eval()

with torch.no_grad():
    test_outputs = model(X_test_tensor)
    predictions = torch.argmax(test_outputs, dim=1)

y_pred = predictions.numpy()

# 11. Display evaluation metrics
accuracy = accuracy_score(y_test, y_pred)
macro_f1 = f1_score(y_test, y_pred, average="macro")

print("\nMLP CLASSIFICATION RESULTS")
print("--------------------------")
print("Accuracy:", round(accuracy, 4))
print("Macro-F1:", round(macro_f1, 4))

print("\nCLASSIFICATION REPORT")
print(
    classification_report(
        y_test,
        y_pred,
        labels=np.arange(num_classes),
        target_names=label_encoder.classes_,
        zero_division=0
    )
)

print("\nCONFUSION MATRIX")
print(
    confusion_matrix(
        y_test,
        y_pred,
        labels=np.arange(num_classes)
    )
)

# 12. Save trained model
os.makedirs("models", exist_ok=True)

torch.save(
    {
        "model_state_dict": model.state_dict(),
        "input_dim": 384,
        "num_classes": num_classes,
        "classes": label_encoder.classes_.tolist(),
        "epochs": EPOCHS
    },
    "models/ticket_mlp_v1.pt"
)

print("\nMLP MODEL SAVED SUCCESSFULLY!")
print("Location: models/ticket_mlp_v1.pt")
