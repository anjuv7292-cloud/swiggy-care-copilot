from data import read_orders, clean_orders
from features import build_features

orders = read_orders("data/raw/orders.csv")

cleaned = clean_orders(orders)

features = build_features(cleaned)

print("Feature dataset shape:", features.shape)

print(features.head())

print("Missing values:")
print(features.isnull().sum())

features.to_csv("data/processed/orders_features.csv", index=False)
