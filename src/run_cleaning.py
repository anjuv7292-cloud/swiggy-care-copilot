from data import read_orders, clean_orders

orders = read_orders("data/raw/orders.csv")

cleaned = clean_orders(orders)

print("Shape:", cleaned.shape)

print("Missing values:")
print(cleaned.isnull().sum())

print("Duplicate order IDs:")
print(cleaned["order_id"].duplicated().sum())

cleaned.to_csv(
    "data/processed/orders_clean.csv",
    index=False
)