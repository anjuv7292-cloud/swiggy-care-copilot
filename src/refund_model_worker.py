"""Isolated XGBoost prediction worker."""

import json
import sys

from src.predict import predict_one


def main():
    order_features = json.loads(sys.argv[1])
    result = predict_one(order_features)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
    