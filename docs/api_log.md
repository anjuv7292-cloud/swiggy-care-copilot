# API Request and Response Log

## Server startup

Exact command used:

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Server address: `http://127.0.0.1:8000`

## POST endpoint tests

All request and response pairs below were captured from actual local API calls. Response times include the HTTP round trip.

### /predict-risk

#### Request 1

- HTTP status: **200**
- Response time: **705.525 ms**

**Request JSON**

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```

**Response JSON**

```json
{
  "order_id": "ORD001627",
  "refund_probability": 0.7080188989639282,
  "risk_threshold": 0.4,
  "high_risk": true
}
```

#### Request 2

- HTTP status: **200**
- Response time: **540.986 ms**

**Request JSON**

```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}
```

**Response JSON**

```json
{
  "order_id": "ORD001259",
  "refund_probability": 0.2872036099433899,
  "risk_threshold": 0.4,
  "high_risk": false
}
```

#### Request 3

- HTTP status: **422**
- Response time: **2.363 ms**

**Request JSON**

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878"
}
```

**Response JSON**

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "is_high_value_order"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD001627",
        "customer_id": "C0878"
      }
    }
  ]
}
```

### /triage

#### Request 1

- HTTP status: **200**
- Response time: **141.683 ms**

**Request JSON**

```json
{
  "ticket_text": "My order has not arrived and it is very late"
}
```

**Response JSON**

```json
{
  "category": "late_delivery",
  "confidence": 0.9985508322715759
}
```

#### Request 2

- HTTP status: **200**
- Response time: **6.243 ms**

**Request JSON**

```json
{
  "ticket_text": "The food I received was cold and poor quality"
}
```

**Response JSON**

```json
{
  "category": "food_quality",
  "confidence": 0.9936162233352661
}
```

#### Request 3

- HTTP status: **422**
- Response time: **0.947 ms**

**Request JSON**

```json
{
  "ticket_text": "   "
}
```

**Response JSON**

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body",
        "ticket_text"
      ],
      "msg": "Value error, Ticket text cannot be blank.",
      "input": "   ",
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

### /ask

#### Request 1

- HTTP status: **200**
- Response time: **2127.153 ms**

**Request JSON**

```json
{
  "message": "My order ORD000266 was very late.",
  "session_id": "api-log-session-001"
}
```

**Response JSON**

```json
{
  "session_id": "api-log-session-001",
  "response": "Your order was delayed by 104 minutes. Under policy P01, you qualify for ₹100 wallet credit.",
  "category": "late_delivery",
  "confidence": 0.9924098253250122,
  "trace": [
    {
      "thought": "Classified the message and extracted its order reference.",
      "action": "classify_ticket",
      "action_input": {
        "message": "My order ORD000266 was very late."
      },
      "observation": {
        "category": "late_delivery",
        "confidence": 0.9924098253250122,
        "order_id": "ORD000266"
      }
    },
    {
      "thought": "Retrieve order details before performing further order actions.",
      "action": "get_order_details",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_delivery_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Calculate compensation using policy P01.",
      "action": "check_delay_compensation",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ]
}
```

#### Request 2

- HTTP status: **200**
- Response time: **19.712 ms**

**Request JSON**

```json
{
  "message": "Will I get any compensation for that order?",
  "session_id": "api-log-session-001"
}
```

**Response JSON**

```json
{
  "session_id": "api-log-session-001",
  "response": "Your order was delayed by 104 minutes. Under policy P01, you qualify for ₹100 wallet credit.",
  "category": "refund_status",
  "confidence": 0.4092941880226135,
  "trace": [
    {
      "thought": "Classified the message and extracted its order reference.",
      "action": "classify_ticket",
      "action_input": {
        "message": "Will I get any compensation for that order?"
      },
      "observation": {
        "category": "refund_status",
        "confidence": 0.4092941880226135,
        "order_id": "ORD000266"
      }
    },
    {
      "thought": "Retrieve order details before performing further order actions.",
      "action": "get_order_details",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_delivery_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Calculate compensation using policy P01.",
      "action": "check_delay_compensation",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ]
}
```

#### Request 3

- HTTP status: **422**
- Response time: **1.018 ms**

**Request JSON**

```json
{
  "message": "   ",
  "session_id": "api-log-session-001"
}
```

**Response JSON**

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body",
        "message"
      ],
      "msg": "Value error, This field cannot be blank.",
      "input": "   ",
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

## Batch vs real-time prediction benchmark

| Measurement | Result |
|---|---:|
| Individual predictions | 100 |
| Total time for individual predictions | 0.9745 seconds |
| Average individual prediction | 9.745 ms |
| Batch size | 4,000 orders |
| Total batch prediction time | 0.0277 seconds |
| Average batch time per order | 0.007 ms |
| 20-order parity maximum difference | 0.0 |
| Parity tolerance | 1e-9 |

The first 20 batch probabilities were compared against individual predictions before CSV rounding. All matched within 1e-9.

Real-time prediction is appropriate when a customer-care agent needs an immediate risk estimate for one order. Batch prediction is better for periodic analysis of all orders, monitoring risk patterns, and generating reports. Batch processing reduces repeated model-loading and preparation overhead.
