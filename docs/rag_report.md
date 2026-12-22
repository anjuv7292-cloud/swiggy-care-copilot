
# RAG Policy Retrieval Report

## 1. Policy Chunking

Two chunking strategies were implemented using the policy handbook.

### Section-based chunking

The section chunker identifies policy headings from P01 to P12 and creates one complete chunk per policy section.

- Total policy sections: 12
- Total section chunks: 12
- Each chunk retains its original policy ID.

### Fixed-size chunking

The fixed-size chunker divides the complete handbook into consecutive chunks of 200 characters.

- Total fixed-size chunks: 15
- Chunk size: 200 characters
- Final chunk size: 176 characters.

### Problems with fixed-size chunking

Fixed-size chunking can split words and sentences at arbitrary boundaries. Three examples from the handbook are:

| Character boundary | Actual split | Effect on meaning |
|---|---|---|
| 400 | paym / ent | Splits the word payment, potentially weakening retrieval of payment-related information. |
| 1200 | am / ount | Splits the word amount, separating an important financial term. |
| 1800 | pic / ked | Splits the word picked, making the cancellation restriction harder to interpret. |


The three chunks in full (⏎ marks a line break; each starts with the second half of a cut word):

| Chunk | Text (200 characters) |
|---:|---|
| 3 | ent method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl |
| 7 | ount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. ⏎  ⏎ ## P06 - Cash on Delivery Rules ⏎ Cash  |
| 10 | ked up it cannot be cancelled. ⏎  ⏎ ## P08 - Promo Codes and Discounts ⏎ Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not co |

Chunk 3 starts with "ent method", so the reader cannot tell it means "original payment method", and it also ends mid-word. Chunks 7 and 10 start mid-sentence and also run into the next policy (P05 into P06, P07 into P08), so one chunk mixes two different rules and "ked up it cannot be cancelled" no longer says what cannot be cancelled.

These examples show that fixed-size chunking does not preserve complete words or policy context. It can reduce the quality of semantic retrieval because important information may be separated across chunks.

Section-based chunking preserves complete policy content and policy IDs, making it more suitable for policy retrieval.

## 2. Embedding and Similarity Validation

The all-MiniLM-L6-v2 sentence-transformer model was used to generate embeddings for both chunking strategies.

- Section-based embedding shape: 12 × 384
- Fixed-size embedding shape: 15 × 384
- Embedding dimension: 384
- Total cosine similarity pairs tested: 171
- Maximum absolute difference between manual cosine similarity and scikit-learn: 1.7881393 × 10⁻⁷

The difference was below the required tolerance of 1 × 10⁻⁶, confirming that the manual cosine similarity implementation is correct.

## 3. Retrieval Evaluation

### 3.1 Setup
The 12 evaluation questions are the brief's exact wording (one per policy, P01 to P12). Each method returns its top 3 chunks, and a hit means the gold policy is among them. Three methods are compared:
- Section store: 12 chunks, one per policy section, cosine similarity on MiniLM embeddings.
- Fixed store: 15 chunks of 200 characters, cosine similarity on the same embeddings.
- Keyword baseline: a chunk's score is the number of query words it contains, after lowercasing and removing stop words.

For fixed-size chunks, a chunk counts as correct if it overlaps the text of the correct policy section (its `policy_ids` include the gold policy).

### 3.2 Results

| Method | Hit@1 | Hit@3 |
|---|---|---|
| Section (semantic) | 10/12 (83.33%) | 11/12 (91.67%) |
| Fixed-size (semantic) | 10/12 (83.33%) | 11/12 (91.67%) |
| Keyword baseline | 6/12 (50.00%) | 10/12 (83.33%) |

### 3.3 Top-1 result for every question

| Q | Question (exact brief wording) | Gold | Section top-1 (cosine) | Fixed top-1 | Keyword top-1 |
|---|---|---|---|---|---|
| 1 | My food reached after an hour, do I get anything for the wait? | P01 | P04 (0.4460) miss | P03/P04 (0.4105) miss | P04 miss |
| 2 | How long until the money is back in my bank account after cancelling? | P02 | P02 (0.5340) | P02 | P02 |
| 3 | They forgot to include my raita | P03 | P03 (0.3080) | P03 | P01 (score 0) miss |
| 4 | The biryani was stone cold and soggy when it arrived | P04 | P04 (0.2763) | P04 | P04 |
| 5 | Amount debited from my UPI but the order did not go through | P05 | P05 (0.5190) | P05 | P02 miss |
| 6 | Can I pay by cash for a 3000 rupee order? | P06 | P06 (0.5507) | P06 | P01 miss |
| 7 | I changed my mind right after placing the order, any charge? | P07 | P07 (0.4088) | P07 | P07 |
| 8 | Can I use two coupons together? | P08 | P08 (0.4246) | P08 | P01 (no words matched) miss |
| 9 | I got a new SIM and need to update my registered number | P09 | P09 (0.4905) | P09 | P09 |
| 10 | The app freezes whenever I open the cart | P10 | P10 (0.5306) | P10 | P10 |
| 11 | Do Gold members pay delivery fee on small orders? | P11 | P11 (0.6623) | P06/P07 (0.4840) miss | P11 |
| 12 | Nobody solved my issue for three days, who do I talk to? | P12 | P03 (0.3322) miss | P12 | P02 miss |

Hit@3 misses: section store Q12 (top 3 were P03, P10, P05); keyword baseline Q6 and Q8.

### 3.4 Why the keyword baseline missed (vocabulary gap per question)
Keyword search only works when the customer uses the same words as the handbook. Each miss is a vocabulary gap:

| Q | Customer's words | Handbook's words | What went wrong |
|---|---|---|---|
| 1 | "reached after an hour", "anything for the wait" | "60 minutes after the promised ETA", "compensation" | P04 contains "within 1 hour of delivery", so "hour" pulled P04 to the top |
| 3 | "forgot to include", "raita" | "missing or incorrect item" | No shared words (score 0); "raita" is not in the handbook |
| 5 | "debited", "did not go through", "UPI" | "deducted", "not confirmed" | "UPI" also appears in the refund policy, so P02 won |
| 6 | "pay by cash" | "Cash on Delivery" | Only the common word "order" matched, which favours P01 |
| 8 | "coupons" | "promo code" | No words matched at all |
| 12 | "nobody solved", "who do I talk to" | "unresolved", "escalated", "senior care executive" | No key words shared; general words matched P02 |

### 3.5 Why semantic retrieval missed (reason for each failure)
Section store:
- Q1 (got P04, 0.4460; P01 was second). The question is about food that arrived, and the food-quality policy P04 also talks about food after delivery and "within 1 hour". The words "an hour" and "anything for the wait" are close in meaning to both policies, and the late-delivery policy is phrased as "60 minutes after the promised ETA", so the two scores are close and P04 edged ahead. P01 is still in the top 3.
- Q12 (got P03, 0.3322; P12 not in top 3). The question is very informal ("nobody solved my issue", "who do I talk to"). The escalation policy uses formal words like "unresolved", "escalate" and "senior care executive". The embedding matched the general complaint tone of the missing-item policy P03 instead of the escalation idea.

Fixed-size store:
- Q1 (got a chunk spanning P03/P04, 0.4105). A 200-character cut ignores section borders, so this chunk mixes the end of the missing-item policy with the start of the food-quality policy. Its mixed "delivered food" wording scored higher than the chunk holding the late-delivery rule.
- Q11 (got a chunk spanning P06/P07, 0.4840). This chunk mixes the order-value and payment text of P06 with P07. The Gold membership rule in P11 is split across two chunks, so neither half carries the full meaning "Gold members + delivery fee + small orders", and the mixed chunk won.

### 3.6 Choice
Section chunking is used in the final system. It ties fixed-size chunking on Hit@1 and Hit@3, but each chunk maps to exactly one policy ID, so citations are clean and no rule is cut in half.

## 4. Answer Evaluation and Grounding

### 4.1 Choosing MIN_SCORE (top-1 cosine, section store)
`answer()` retrieves with pure cosine similarity (`retrieve()`, k=3). If the top-1 cosine score is below MIN_SCORE, the prompt gets `[INSUFFICIENT_CONTEXT]` and the system refuses instead of guessing.

| Question type | Top-1 cosine scores |
|---|---|
| In-scope (12) | 0.4460, 0.5340, 0.3080, 0.2763, 0.5190, 0.5507, 0.4088, 0.4246, 0.4905, 0.5306, 0.6623, 0.3322 |
| Out-of-scope (3) | Australia 0.0207, laptop 0.1381, mutual funds 0.0462 |

The lowest in-scope score is 0.2763 (Q4) and the highest out-of-scope score is 0.1381 (laptop). MIN_SCORE = 0.20 sits between them, so every in-scope question gets an answer and every out-of-scope question is refused.

### 4.2 Results

Reproduce all 15 queries, their top-1 scores and these counts with `python scripts/run_hallucination_check.py`.

| Check | Result |
|---|---|
| In-scope answers citing the correct policy | 10/12 |
| In-scope answers citing a wrong policy | 2/12 (Q1 cited P04, Q12 cited P03) |
| In-scope questions wrongly refused | 0/12 |
| Out-of-scope questions refused | 3/3 |

The two wrong citations come from the retrieval misses in section 3.5, not from the answer step. The answer step only uses the retrieved chunks, so it stays grounded, but it cannot fix a wrong top-1 chunk.

## 5. Experiment Tried: Hybrid Retrieval (not adopted)
A hybrid score (70% cosine + 30% keyword) was tested to see if keywords could fix the two misses. It did not:
- Q1 still went to P04 (0.4322).
- Q12 still went to P03 (0.2326).
- It lowered some in-scope scores (raita 0.2156, escalation 0.2326) below a 0.25 cut-off, while the highest out-of-scope score was 0.0967.

So hybrid gave no accuracy gain and made the threshold margin smaller for weak questions. Pure cosine with MIN_SCORE 0.20 was kept.

### 5.1 Limitations
- Only 12 in-scope and 3 out-of-scope questions, so each question is about 8% of the score.
- The gap between the lowest in-scope (0.2763) and highest out-of-scope (0.1381) score is small. A new in-scope question phrased very differently could fall below 0.20 and be refused.
- Informal or indirect questions (Q1, Q12) are the weakest case. Possible fixes are adding customer-style example phrases to each policy section, or a re-ranking step.
- mock_llm is deterministic and copies the cited policy, so this measures retrieval and grounding, not the writing quality of a real LLM.

## 6. RAG vs Fine-Tuning and Why RAG Was Selected

### Direct Comparison

| Dimension | Retrieval-Augmented Generation (RAG) | Fine-Tuning |
|---|---|---|
| Knowledge updates | Update the handbook and rebuild its retrieval index. | Requires additional model training with updated examples. |
| Policy traceability | Retrieved policy sections can be cited by ID. | Learned information is not inherently linked to source documents. |
| Factual grounding | Supplies relevant policy text directly as answer context. | Relies on knowledge learned during training. |
| Update effort | Usually lower for frequently changing policies. | Usually higher when policy knowledge changes frequently. |
| Data requirements | Requires a searchable, maintained knowledge base. | Requires suitable training examples and a training process. |
| Best use case | Questions about current policies and procedures. | Adapting model behaviour, style, or task-specific language patterns. |
| Main limitation | Retrieval can select irrelevant or incomplete context. | May retain outdated facts and does not guarantee source-grounded answers. |


### Why RAG Was Selected

1. The Swiggy policy handbook can change frequently, so retraining a model after every update would be inefficient.
2. RAG allows updated policy sections to be re-embedded and stored without retraining the underlying language model.
3. Policy changes, such as the 30-minute and 60-minute late-delivery compensation thresholds, can be reflected by updating the handbook.
4. Retrieval provides the original policy text as context, making answers easier to verify.
5. Policy IDs allow responses to be traced back to their source.
6. A similarity threshold helps prevent answers when the handbook does not contain relevant information.
7. RAG reduces the risk of relying on outdated policy information stored in model parameters.

A trained model is more suitable for the Part C ticket classification task. It predicts predefined ticket categories from language patterns, whereas RAG retrieves explicit policy information. Classification is therefore better handled by a trained model, while changing policy questions are better handled through retrieval.
