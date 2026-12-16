import pandas as pd


def read_orders(path):
    return pd.read_csv(path)


def read_tickets(path):
    return pd.read_csv(path)


def audit_orders(df):
    numeric = df.describe()

    return {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing": df.isnull().sum(),
        "duplicates": df.duplicated().sum(),
        "describe": numeric
    }

def clean_orders(df):

    df = df.copy()

    # Remove exact duplicate rows
    df = df.drop_duplicates().copy()

    # Convert order date
    df["order_date"] = pd.to_datetime(
        df["order_date"],
        format="%d-%m-%Y"
    )

    # Fill missing values using median
    df["restaurant_rating"] = df[
        "restaurant_rating"
    ].fillna(df["restaurant_rating"].median())

    df["customer_age"] = df[
        "customer_age"
    ].fillna(df["customer_age"].median())

    # Identify high-value orders
    q1 = df["order_value_inr"].quantile(0.25)
    q3 = df["order_value_inr"].quantile(0.75)

    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    df["is_high_value_order"] = (
        (df["order_value_inr"] < lower) |
        (df["order_value_inr"] > upper)
    )

    return df