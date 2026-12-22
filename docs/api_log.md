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
- Response time: **558.844 ms**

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
- Response time: **534.874 ms**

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
- Response time: **0.809 ms**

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
- Response time: **1949.174 ms**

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
- Response time: **4.964 ms**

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
- Response time: **0.728 ms**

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
- Response time: **1449.720 ms**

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
  "response": "Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.\n\nSource: [P01]",
  "category": "late_delivery",
  "confidence": 0.9924098253250122,
  "trace": [
    {
      "thought": "R3: the message contains the well-formed order ID ORD000266, so look it up and check P01 compensation, whatever the category (late_delivery).",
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
      "thought": "Apply policy P01 to the order's delay.",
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
    },
    {
      "thought": "Add the key facts, the buffer view and the two most similar earlier turns to the prompt.",
      "action": "memory_recall",
      "action_input": {
        "query": "My order ORD000266 was very late.",
        "k": 2
      },
      "observation": []
    },
    {
      "thought": "Answer from the first context chunk (the tool result or the policy).",
      "action": "mock_llm",
      "action_input": {
        "context_tags": [
          "P01",
          "TOOL get_order_details"
        ]
      },
      "observation": "Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.\n\nSource: [P01]"
    }
  ]
}
```

#### Request 2

- HTTP status: **200**
- Response time: **26.595 ms**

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
  "response": "Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.\n\nSource: [P01]",
  "category": "refund_status",
  "confidence": 0.4092941880226135,
  "trace": [
    {
      "thought": "R4: no order ID in the message, but it is about lateness or compensation, so use the remembered order ORD000266.",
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
      "thought": "Apply policy P01 to the order's delay.",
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
    },
    {
      "thought": "Add the key facts, the buffer view and the two most similar earlier turns to the prompt.",
      "action": "memory_recall",
      "action_input": {
        "query": "Will I get any compensation for that order?",
        "k": 2
      },
      "observation": [
        {
          "turn_number": 1,
          "text": "My order ORD000266 was very late.",
          "similarity": 0.36931729316711426
        }
      ]
    },
    {
      "thought": "Answer from the first context chunk (the tool result or the policy).",
      "action": "mock_llm",
      "action_input": {
        "context_tags": [
          "P01",
          "TOOL get_order_details"
        ]
      },
      "observation": "Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.\n\nSource: [P01]"
    }
  ]
}
```

#### Request 3

- HTTP status: **422**
- Response time: **0.653 ms**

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

Measured by `measure_benchmark()` in `scripts/generate_api_log.py`, after one warm-up call so model loading is not timed.

| Measurement | Result |
|---|---:|
| Individual predictions | 100 |
| Total time for individual predictions | 0.4663 seconds |
| Average individual prediction | 4.663 ms |
| Batch size | 4,000 orders |
| Total batch prediction time | 0.0244 seconds |
| Average batch time per order | 0.0061 ms |
| 20-order parity maximum difference | 0 |
| Parity tolerance | 1e-9 |

The first 20 batch probabilities were compared against individual predictions before any CSV was written. All matched within 1e-9.

Real-time (`predict_one`, about 4.7 ms) suits the live paths: a customer typing in chat through `/ask`, where the agent's `predict_refund_risk` tool needs one order's risk inside the reply, and a care agent checking one order through `/predict-risk`.
Batch (`predict_batch`, 0.0061 ms per order) suits work that is not waiting on a customer: a nightly list of yesterday's high-risk orders for the care team to contact proactively, and daily monitoring of the risk-score distribution and the share flagged high risk.
Batch is about 765 times cheaper per order because the features and the model run once on the whole file as one vectorised pass, instead of once per request.
Real-time is still needed for chat, because a customer cannot wait for a nightly job.

