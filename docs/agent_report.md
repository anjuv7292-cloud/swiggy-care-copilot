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
| `search_policy()` | Retrieves relevant policy sections using semantic (cosine similarity) retrieval through `retrieve()` from Part D; the agent applies MIN_POLICY_SCORE = 0.20 to that cosine score. |

The tools return structured results and handle invalid or missing orders.

## 3. Agent Routing Rules

The rules are checked in this order; the first rule that applies decides the action. The code is in `src/agent.py`.

| Rule | Condition | Tools called | First context chunk given to mock_llm |
|---|---|---|---|
| R1 | Empty or whitespace-only message, or an order ID that is not ORD followed by exactly six digits | None | No prompt: polite refusal |
| R2 | Memory question with no order ID in the message ("remind me", "what is my name", "which order", "what is my order", "what did I ask earlier"); a message with its own order ID always goes to R3 | None (memory only) | `[MEMORY]`: key facts for the order or name, otherwise the most similar recalled earlier turn |
| R3 | A well-formed order ID is in the message, whatever the ticket category | `get_order_details`; if the order is not found, stop and refuse politely. Otherwise `check_delay_compensation`; plus `predict_refund_risk` if the customer asks about refund risk; plus `search_policy` if the message is not about lateness, compensation or risk | The P01 compensation result, or the retrieved policy when the message is about another issue and its score is at least 0.20 |
| R4 | No order ID, but the message mentions compensation or lateness and an order ID is remembered | Same as R3, using the remembered order ID | The P01 compensation result |
| R5 | Greeting without a question | None | `[MEMORY]`: greeting using the key facts |
| R6 | Any other message (a policy question) | `search_policy` | The top policy if its score is at least MIN_POLICY_SCORE = 0.20; otherwise the context is marked insufficient and the answer is exactly "No policy found for this question." |

Every answer except the R1 and not-found refusals is produced by `mock_llm` through `build_prompt`. The Context section always contains the tool results, and the prompt also contains the key facts, the buffer view and the two most similar earlier turns (tagged `[MEMORY]`). The ticket category from `classify_ticket` only chooses between the late-delivery and policy paths; it never blocks an order lookup.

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

### 4.4 Context-window guard

`MAX_CONTEXT_TOKENS = 150`, with tokens approximated as whitespace-separated words (including the `user:` or `AI:` label). `history_for_prompt()` walks back from the newest turn and stops at the first turn that does not fit, so the buffer view is always the most recent continuous turns. Older turns are dropped only from the buffer view; the full buffer, the key facts and the vector memory keep every turn. Names are stored only when the word after "I am" or "My name is" starts with a capital letter, so "I am very upset" does not store a name, and every key-fact read uses `.get()` with a default.

### Where [MEMORY] goes in the prompt
For a memory question (R2) the [MEMORY] chunk is placed first, so the answer cites the remembered fact. For every other question the conversation history is added last, after the policy chunks. This is on purpose: if history came first, mock_llm would cite [MEMORY] instead of the policy, and an earlier turn could hijack a policy answer.

## 5. Integrated Agent Testing

### 5.1 Scripted 12-turn session

Generated by `python scripts/run_agent_session.py` (one session for all 12 turns). "Buffer view (tokens)" is the size of the buffer view placed in the prompt; "Older turns dropped" shows how many earlier buffer entries (user and AI) were left out of that view.

| Turn | User | Answer | Tools called | Buffer view (tokens) | Older turns dropped | Recalled turns |
|---:|---|---|---|---:|---|---|
| 1 | Hi, I am Aarav from Pune. | Answer: Hello Aarav! Welcome to Swiggy Care. I have noted that you are from Pune. How can I help you today?  Source: [MEMORY] | none | 7 | no | none |
| 2 | My order ORD000266 was very late. | Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.  Source: [P01] | get_order_details, check_delay_compensation | 38 | no | turn 1 (0.1524) |
| 3 | Will I get any compensation for it? | Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.  Source: [P01] | get_order_details, check_delay_compensation | 67 | no | turn 2 (0.1132); turn 1 (0.0451) |
| 4 | Also what is the refund timeline for UPI? | Answer: ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.  Source: [P02] | search_policy | 97 | no | turn 2 (0.2707); turn 3 (0.2178) |
| 5 | Can I use two promo codes next time? | Answer: ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.  Source: [P08] | search_policy | 128 | yes (2 turns) | turn 2 (0.2399); turn 3 (0.1533) |
| 6 | How do I change my registered mobile number? | Answer: ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification.  Source: [P09] | search_policy | 146 | yes (4 turns) | turn 5 (0.2203); turn 2 (0.1347) |
| 7 | Do Gold members get free delivery? | Answer: ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days.  Source: [P11] | search_policy | 107 | yes (8 turns) | turn 2 (0.1921); turn 3 (0.1879) |
| 8 | The app freezes on the cart page. | Answer: ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number.  Source: [P10] | search_policy | 147 | yes (9 turns) | turn 2 (0.1882); turn 7 (0.1296) |
| 9 | What is the cancellation fee after the restaurant accepts? | Answer: ## P07 - Order Cancellation An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.  Source: [P07] | search_policy | 108 | yes (12 turns) | turn 4 (0.3241); turn 7 (0.3065) |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order? | Answer: ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.  Source: [P06] | search_policy | 122 | yes (14 turns) | turn 7 (0.4200); turn 9 (0.2303) |
| 11 | Remind me which order I complained about and what is my name? | Answer: From the key facts, you complained about order ORD000266 and your name is Aarav.  Source: [MEMORY] | none | 126 | yes (16 turns) | turn 2 (0.4922); turn 3 (0.1880) |
| 12 | What did I ask earlier about changing my number? | Answer: In turn 6 you asked: "How do I change my registered mobile number?" (recalled from vector memory, similarity 0.5552).  Source: [MEMORY] | none | 144 | yes (17 turns) | turn 6 (0.5552); turn 11 (0.3059) |

The largest buffer view was 147 tokens (turn 8), so the 150-token limit was never exceeded. Older turns started to be dropped at turn 5.

| Turn | What it tests | Memory component that supplied the answer |
|---|---|---|
| 3 | No order ID in the message | Key facts (`last_order_id` = ORD000266), then `get_order_details` and `check_delay_compensation`: 104 minutes, INR 100 |
| 11 | Older turns already dropped from the buffer view (16 entries dropped) | Key facts (`last_order_id` = ORD000266, `customer_name` = Aarav) |
| 12 | Question about an earlier turn | Vector memory: `recall()` returned turn 6 as the most similar earlier turn (cosine similarity 0.5552) |

### 5.2 Scenario evaluation

Generated by `python scripts/run_agent_scenarios.py` (a fresh session for each scenario), using the exact messages from the brief.

| # | Message | Tools called | Delay (min) | Compensation (INR) | Answer | Expected | Match |
|---:|---|---|---:|---:|---|---|---|
| 1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation | 104 | 100 | Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.  Source: [P01] | 104 min, INR 100 | Yes |
| 2 | Order ORD000047 arrived late | get_order_details, check_delay_compensation | 58 | 50 | Answer: Order ORD000047 was delayed by 58 minutes. Under policy P01 you qualify for INR 50 wallet credit.  Source: [P01] | 58 min, INR 50 | Yes |
| 3 | ORD000009 reached after a long wait | get_order_details, check_delay_compensation | 30 | 50 | Answer: Order ORD000009 was delayed by 30 minutes. Under policy P01 you qualify for INR 50 wallet credit.  Source: [P01] | 30 min, INR 50 | Yes |
| 4 | ORD000001 was a bit late | get_order_details, check_delay_compensation | 29 | 0 | Answer: Order ORD000001 was delayed by 29 minutes, which is below the 30-minute limit in policy P01, so no late-delivery compensation applies (INR 0).  Source: [P01] | 29 min, INR 0 | Yes |
| 5 | ORD000002 was fine, just checking the status | get_order_details, check_delay_compensation | 8 | 0 | Answer: Order ORD000002 was delayed by 8 minutes, which is below the 30-minute limit in policy P01, so no late-delivery compensation applies (INR 0).  Source: [P01] | 8 min, INR 0 | Yes |
| 6 | ORD999999 never reached me | get_order_details | - | - | I'm sorry, I couldn't find order ORD999999. Please check the order ID and try again. | only get_order_details, polite refusal | Yes |
| 7 | Where is ORD00026? | none | - | - | I'm sorry, I couldn't recognise that order ID. Please share it as ORD followed by six digits, for example ORD000266. | no tool, polite refusal | Yes |
| 8 | How long does a card refund take? | search_policy | - | - | Answer: ## P02 - Refund Timelines Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.  Source: [P02] | no order ID, search_policy, cites P02 | Yes |

All eight scenarios match the expected values, including the 30-minute and 29-minute boundary cases.

### 5.3 Input validation

| Case | Message | Trace actions | Answer |
|---|---|---|---|
| Malformed order ID | `Where is ORD00026?` | none | I'm sorry, I couldn't recognise that order ID. Please share it as ORD followed by six digits, for example ORD000266. |
| Empty message | `   ` | none | Please type your question or describe the problem so I can help you. |
| Unknown order ID | `My order ORD999999 is late` | get_order_details | I'm sorry, I couldn't find order ORD999999. Please check the order ID and try again. |

The malformed ID and the empty message are refused with no tool call. The unknown ID calls `get_order_details` exactly once, which returns the not-found error, and no other tool is called before the polite refusal.

## 6. Agent Execution and Trace

Trace for scenario 1. Every entry has the keys thought, action, action_input and observation (long values are shortened here).

| Step | Thought | Action | Action input | Observation |
|---:|---|---|---|---|
| 1 | R3: the message contains the well-formed order ID ORD000266, so look it up and check P01 compensation, whateve... | `get_order_details` | {"order_id": "ORD000266"} | {"order_id": "ORD000266", "city": "Bengaluru", "payment_mode": "UPI", "promised_delivery_min": 30, "actual_del... |
| 2 | Apply policy P01 to the order's delay. | `check_delay_compensation` | {"order_id": "ORD000266"} | {"order_id": "ORD000266", "delay_min": 104, "compensation_inr": 100, "policy_id": "P01"} |
| 3 | Add the key facts, the buffer view and the two most similar earlier turns to the prompt. | `memory_recall` | {"query": "My order ORD000266 was late. Will I get compensation?", "k": 2} | [] |
| 4 | Answer from the first context chunk (the tool result or the policy). | `mock_llm` | {"context_tags": ["P01", "TOOL get_order_details"]} | Answer: Order ORD000266 was delayed by 104 minutes. Under policy P01 you qualify for INR 100 wallet credit.  S... |

`memory_recall` and `mock_llm` are not tools. They show the Observe stage: the key facts, buffer view and recalled turns are added to the prompt, and `mock_llm` writes the answer from the first context chunk.

## 7. Single Agent or Several

A single agent was built because every task shares one conversation, one memory and a small set of four tools, and each message needs only a few tool calls chosen by a simple rule table.
One agent keeps all memory in one place, so a follow-up such as turn 3 can reuse the order remembered from turn 2 without passing state between agents.
It is also easier to test and debug, because every decision appears in one trace.
I would split it into several agents if the number of tools grew a lot (for example live order, payment and restaurant systems), if different teams owned different parts, or if some tasks needed different permissions or response times.
A split could use four agents. A Triage agent classifies the message, validates the order ID and updates the key facts, then hands over the category, the validated order ID and the key facts.
An Order agent calls `get_order_details`, `check_delay_compensation` and `predict_refund_risk` and hands back the tool results.
A Policy agent runs `search_policy` and hands back the top policy chunk and its score.
A Response agent owns the memory, builds the prompt from the handed-over results, the key facts, the buffer view and the recalled turns, and calls the LLM.
At this project's size, the extra hand-offs and duplicated context would add complexity without improving the answers.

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
