
import os
import joblib
import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

df = pd.read_csv("data/processed/orders_features.csv")

customer_features = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]


# --------------------------------------------------
# 2. CREATE CUSTOMER-LEVEL DATASET
# --------------------------------------------------

customers = (
    df.groupby("customer_id")[customer_features]
    .first()
    .reset_index()
)

print("CUSTOMER DATASET SHAPE:")
print(customers.shape)


# --------------------------------------------------
# 3. STANDARDIZE CUSTOMER FEATURES
# --------------------------------------------------

scaler = StandardScaler()

X_scaled = scaler.fit_transform(
    customers[customer_features]
)


# --------------------------------------------------
# 4. EVALUATE DIFFERENT CLUSTER COUNTS
# --------------------------------------------------

results = []

for k in range(2, 7):

    model = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    labels = model.fit_predict(X_scaled)

    results.append({
        "K": k,
        "Inertia": model.inertia_,
        "Silhouette Score": silhouette_score(
            X_scaled,
            labels
        )
    })


results_df = pd.DataFrame(results)

print("\nK-MEANS EVALUATION RESULTS:")
print(results_df.to_string(index=False))


# --------------------------------------------------
# 5. FIT FINAL K-MEANS MODEL
# --------------------------------------------------

FINAL_K = 3

kmeans = KMeans(
    n_clusters=FINAL_K,
    random_state=42,
    n_init=10
)

customers["segment"] = kmeans.fit_predict(X_scaled)


# --------------------------------------------------
# 6. CREATE CUSTOMER SEGMENT FILE
# --------------------------------------------------

customer_segments = customers[
    ["customer_id", "segment"]
].copy()

os.makedirs("data/processed", exist_ok=True)
os.makedirs("models", exist_ok=True)

customer_segments.to_csv(
    "data/processed/customer_segments.csv",
    index=False
)


# --------------------------------------------------
# 7. JOIN SEGMENTS TO ORDER-LEVEL DATA
# --------------------------------------------------

orders_model = df.merge(
    customer_segments,
    on="customer_id",
    how="left"
)

orders_model.to_csv(
    "data/processed/orders_model.csv",
    index=False
)


# --------------------------------------------------
# 8. GENERATE CUSTOMER SEGMENT PROFILES
# --------------------------------------------------

segment_profile = (
    customers.groupby("segment")
    .agg(
        customer_count=("customer_id", "count"),
        avg_orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        avg_customer_tenure_days=(
            "customer_tenure_days",
            "mean"
        )
    )
)


# Calculate order-level refund rate for each segment
refund_rates = (
    orders_model.groupby("segment")["refund_requested"]
    .mean()
    .rename("refund_rate")
)

segment_profile = segment_profile.join(refund_rates)

print("\nCUSTOMER SEGMENT PROFILE:")
print(segment_profile.round(3))


# --------------------------------------------------
# 9. SAVE SCALER AND K-MEANS MODEL
# --------------------------------------------------

joblib.dump(
    {
        "scaler": scaler,
        "kmeans": kmeans,
        "features": customer_features
    },
    "models/segmenter.pkl"
)


# --------------------------------------------------
# 10. VERIFY OUTPUTS
# --------------------------------------------------

print("\nSEGMENT CUSTOMER COUNTS:")
print(customer_segments["segment"].value_counts().sort_index())

print("\nOUTPUT FILES SAVED:")
print("data/processed/customer_segments.csv")
print("data/processed/orders_model.csv")
print("models/segmenter.pkl")

print("\nSEGMENTATION COMPLETED SUCCESSFULLY!")
