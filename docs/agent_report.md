# Integrated Support Agent and Memory

## 1. Overview

Swiggy Care Copilot integrates ticket classification, policy retrieval, order lookup, late-delivery compensation, and refund-risk prediction into a single support agent.

The agent follows four stages:

1. **Perceive:** Accept the customer message, validate input, extract order IDs, and classify the ticket.
2. **Reason:** Select the appropriate action using the ticket category, order ID, policy requirements, and conversation memory.
3. **Act:** Execute the relevant Python tool.
4. **Observe:** Interpret the tool result, generate a grounded response, and record the interaction.

The implementation is available in `src/agent.py`.

## 2. Integrated Tools

| Tool | Purpose |
|---|---|
| `get_order_details()` | Retrieves order information and calculates delivery delay. |
| `check_delay_compensation()` | Applies policy P01 to calculate compensation. |
| `predict_refund_risk()` | Predicts refund risk using the trained XGBoost model. |
| `search_policy()` | Retrieves relevant policy sections using semantic search. |

The tools return structured results and handle invalid or missing orders.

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

Ticket classification also helps determine the appropriate policy retrieval route.

## 4. Conversation Memory

The `Memory` class in `src/memory.py` maintains three forms of memory.

### 4.1 Conversation buffer

User and assistant turns are stored with their roles and text. The buffer provides conversational context for subsequent responses.

### 4.2 Key-fact memory

The agent extracts and retains useful facts, including:
- Customer name.
- Customer city.
- Last mentioned order ID.

These facts can be used in follow-up requests without requiring the customer to repeat the information.

### 4.3 Semantic memory retrieval

Earlier conversation turns can be retrieved using semantic similarity. The agent uses `session.recall(message, k=2)` to retrieve relevant earlier turns and includes the recalled information in the response context.

### 4.4 Memory validation

A 29-turn memory test confirmed that the conversation buffer retained all 29 turns. The prompt history was limited to recent context and contained turns 19–29, totalling 143 words. This demonstrated that the buffer could retain a longer conversation while the prompt used a manageable context window.

## 5. Integrated Agent Testing

### 5.1 Multi-turn conversation

A scripted 12-turn conversation was used to test continuity and policy retrieval.

| Turn | Customer request or topic | Observed result |
|---:|---|---|
| 1 | Greeting and introduction | Customer name and conversation facts stored. |
| 2 | Late delivery for ORD000266 | Order delay retrieved as 104 minutes; P01 compensation calculated as ₹100. |
| 3 | Compensation follow-up without order ID | Agent recalled ORD000266 and the 104-minute delay, then returned the ₹100 compensation result. |
| 4 | UPI refund timing | Retrieved policy P02 and the 2–3 business-day timeframe. |
| 5 | Promotional offer | Retrieved policy P08 and its one-promotion restriction. |
| 6 | Registered mobile number change | Retrieved policy P09 and account-settings/OTP guidance. |
| 7 | Gold membership benefits | Retrieved policy P11, including free delivery above ₹199 and priority care. |
| 8 | App freezing | Retrieved policy P10 and troubleshooting guidance. |
| 9 | Cancellation after restaurant acceptance | Retrieved policy P07 and the 50% cancellation charge. |
| 10 | COD order above ₹2,000 | Retrieved policy P06 and the online-payment requirement. |
| 11 | Asked about earlier complaint and name | Recalled ORD000266 and the customer's stored name. |
| 12 | Asked about an earlier mobile-number question | Retrieved the relevant earlier question from conversation memory. |

All 12 scripted turns completed. The memory buffer retained the conversation turns, and the agent used remembered information in follow-up responses.

### 5.2 Independent scenario tests

Eight independent scenarios were tested.

| Scenario | Expected behaviour | Result |
|---|---|---|
| ORD000266, 104-minute delay | Retrieve order and calculate ₹100 compensation. | Passed |
| ORD000047, 58-minute delay | Apply the compensation policy. | Passed |
| ORD000009, 30-minute delay | Apply the compensation policy. | Passed |
| ORD000001, 29-minute delay | Return no compensation under the tested policy conditions. | Passed |
| ORD000002, 8-minute delay | Return no compensation under the tested policy conditions. | Passed |
| ORD999999 | Perform one lookup and politely refuse when the order is not found. | Passed |
| ORD00026 | Reject malformed order ID without calling tools. | Passed |
| Card refund question | Retrieve P02 and provide the 5–7 business-day timeframe. | Passed |

### 5.3 Input validation

Additional checks confirmed:

- An empty customer message produces a request for a valid message.
- Empty input does not execute tools.
- Malformed order IDs are rejected before tool execution.
- Unknown but well-formed order IDs trigger a lookup and are handled with a polite refusal when not found.

## 6. Agent Execution and Tool Selection

The agent uses the customer message, extracted identifiers, ticket category, and available conversation context to select an action.

For order-related requests, it retrieves order information before applying the relevant compensation or risk-prediction logic. For policy questions, it searches the policy knowledge base and uses retrieved policy information to ground the response.

Conversation-memory retrieval supports follow-up questions that omit details already provided earlier in the session.

## 7. Single-Agent Architecture

A single integrated agent was selected instead of multiple independent agents. The tasks share the same customer conversation, order data, policy handbook, and memory.

This design reduces duplicated state and simplifies routing between classification, retrieval, order tools, and response generation. Individual capabilities remain separated into Python functions and modules, making them easier to test and maintain.

## 8. Limitations

- The project uses a deterministic mock LLM response implementation rather than a live hosted language model.
- The order and policy data are project datasets and do not connect to live Swiggy customer systems.
- The memory implementation is application-level session memory, not persistent production customer memory.
- The refund-risk model produces a prediction and should not independently determine customer refunds.
- The agent's responses depend on the quality and coverage of the available policy documents and test data.

## 9. Conclusion

The integrated support agent successfully combines ticket classification, policy retrieval, order lookup, compensation calculation, refund-risk prediction, and conversation memory.

The scripted multi-turn conversation, independent order and policy scenarios, malformed-ID handling, and empty-message validation demonstrated the expected behaviour in the tested cases.

The implementation provides a modular prototype of a customer-support copilot. It is not a live customer-service deployment.
