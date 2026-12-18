# Integrated Support Agent and Memory

## 1. Overview

The Swiggy Care Copilot integrates ticket classification, policy retrieval, order lookup, late-delivery compensation, and refund-risk prediction into a single support agent.

The agent follows four stages:

1. **Perceive:** Accept the customer message, validate input, extract order IDs, and classify the ticket.
2. **Reason:** Identify the appropriate action using the ticket category, order ID, policy requirements, and conversation memory.
3. **Act:** Execute the relevant Python tool.
4. **Observe:** Interpret the tool result, generate a grounded response, and record the interaction.

The implementation is available in `src/agent.py`.

## 2. Integrated Tools

| Tool | Purpose |
|---|---|
| `get_order_details()` | Retrieves order information and calculates delivery delay. |
| `check_delay_compensation()` | Applies policy P01 to calculate compensation. |
| `predict_refund_risk()` | Predicts refund risk using the trained XGBoost model. |
| `search_policy()` | Retrieves the most relevant policy sections using semantic search. |

All tools return structured dictionaries and include error handling for invalid or missing orders.

## 3. Agent Routing Rules

| Customer request | Agent action |
|---|---|
| Late delivery with a valid order ID | Retrieve order details and check compensation. |
| Compensation follow-up without an order ID | Use the last remembered order ID and check compensation. |
| Refund or policy question | Search the policy handbook. |
| Explicit refund-risk request | Retrieve order details and predict refund risk. |
| Unknown but well-formed order ID | Perform one order lookup and politely refuse if not found. |
| Malformed order ID | Reject the request without executing tools. |
| Empty message | Ask the customer to enter a message without executing tools. |
| Conversation-memory question | Retrieve key facts or relevant earlier turns. |

The agent also uses ticket classification to determine the appropriate policy retrieval route.

## 4. Conversation Memory

The `Memory` class in `src/memory.py` maintains three forms of memory.

### 4.1 Conversation buffer

Every user and AI turn is stored with its role and text.

### 4.2 Key-fact memory

The agent extracts and retains:
- Customer name.
- Customer city.
- Last mentioned order ID.

These facts remain available even when older