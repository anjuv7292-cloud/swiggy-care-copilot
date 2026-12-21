from data import read_orders, audit_orders
import pandas as pd

orders = read_orders("data/raw/orders.csv")
result = audit_orders(orders)

print("Dataset shape:\n", result["shape"])
print("\nColumn data types:\n", result["dtypes"])
print("\nMissing values:\n", result["missing"])
print("\nDuplicate rows:\n", result["duplicates"])
print("\nDescriptive statistics:\n", result["describe"])

#EDA
#Five-number summary for numeric columns
columns = [
    "order_value_inr",
    "delivery_distance_km",
    "actual_delivery_min",
    "restaurant_rating"
]
print(orders[columns].describe().loc[
    ["min", "25%", "50%", "75%", "max"]
])

# Outlier detection using IQR method
for col in columns:
    q1 = orders[col].quantile(0.25)
    q3 = orders[col].quantile(0.75)

    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    count = (
        (orders[col] < lower) |
        (orders[col] > upper)
    ).sum()
    print(col, count)

#Correlation of numeric columns with refund_requested
numeric = orders.select_dtypes(include="number")
correlation = numeric.corr()["refund_requested"]
correlation = correlation.drop(
    "refund_requested"
)
correlation = correlation.reindex(
    correlation.abs().sort_values(
        ascending=False
    ).index
)

print(correlation)

#Refund rate by city tier, payment mode, and weather conditions
print(orders.groupby("city_tier")["refund_requested"].mean() * 100)
print(orders.groupby("payment_mode")["refund_requested"].mean() * 100)
print(orders.groupby("weather")["refund_requested"].mean() * 100)

#Skewness of numeric columns
print(orders[columns].skew())

#Clean the dataset
#Remove duplicates
orders = orders.drop_duplicates().reset_index(drop=True)

#Convert data types
orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d-%m-%Y")

#Fill missing values
orders["restaurant_rating"] = orders["restaurant_rating"].fillna(orders["restaurant_rating"].median())
orders["customer_age"] = orders["customer_age"].fillna(orders["customer_age"].median())


#Identify and create new columns for outliers with IQR method
q1 = orders["order_value_inr"].quantile(0.25)
q3 = orders["order_value_inr"].quantile(0.75)
iqr = q3 - q1

lower = q1 - 1.5 * iqr
upper = q3 + 1.5 * iqr
orders["is_high_value_order"] = ((orders["order_value_inr"] > upper) | (orders["order_value_inr"] < lower))

print("High-value orders:",
      orders["is_high_value_order"].sum())

print("Missing values after cleaning:",
      orders.isnull().sum().sum())

print("Duplicate rows after cleaning:",
      orders.duplicated().sum())

print("Unique order IDs:",
      orders["order_id"].nunique())
