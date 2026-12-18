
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

Twelve in-scope questions were evaluated using three retrieval methods.

| Retrieval method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section semantic retrieval | 11/12 (91.67%) | 12/12 (100%) |
| Fixed-size semantic retrieval | 8/12 (66.67%) | 10/12 (83.33%) |
| Keyword baseline | 9/12 (75.00%) | 11/12 (91.67%) |

### Top-1 Retrieval Results

| Question | Expected | Section | Fixed-size | Keyword |
|---|---|---|---|---|
| Late delivery compensation | P01 | P04 | P03/P04 | P01 |
| Refund after cancellation | P02 | P02 | P02 | P02 |
| Missing raita | P03 | P03 | P02/P03 | P01 |
| Cold and soggy biryani | P04 | P04 | P02 | P04 |
| UPI deducted, no order | P05 | P05 | P06/P07 | P02 |
| COD for ₹3,000 | P06 | P06 | P06/P07 | P06 |
| Immediate cancellation | P07 | P07 | P07 | P07 |
| Combining promo codes | P08 | P08 | P07/P08 | P08 |
| Updating mobile number | P09 | P09 | P08/P09 | P09 |
| App freezes in cart | P10 | P10 | P10/P11 | P10 |
| Gold delivery fees | P11 | P11 | P06/P07 | P11 |
| Escalating unresolved complaint | P12 | P12 | P12 | P02 |

### Keyword Retrieval Failure Analysis

Questions where the keyword baseline failed at top-1 but section semantic retrieval succeeded, with the vocabulary gap that caused each failure:

| Question (brief wording) | Keyword top-1 | Vocabulary gap |
|---|---|---|
| They forgot to include my raita | P01 | "forgot to include" vs the policy's "missing or incorrect item"; "raita" never appears in the handbook |
| Amount debited from my UPI but the order did not go through | P02 | "debited" vs "deducted" and "did not go through" vs "not confirmed"; the shared word "UPI" pulled it to the refund-timeline policy |
| Nobody solved my issue for three days, who do I talk to? | P02 | "nobody solved" and "talk to" vs "unresolved", "escalated" and "senior care executive"; only "days" matched |

The escalation question was the only keyword miss that stayed outside the top three.

### Semantic Retrieval Failure Analysis

**Section chunks:** one top-1 miss and no top-three misses.

- "My food reached after an hour, do I get anything for the wait?" (expected P01, top-1 P04). Likely reason: the question never says "late", "ETA" or "credit", while P04 contains "within 1 hour of delivery" and talks about food, so "food" and "an hour" pulled it to the food-quality policy. P01 was still in the top three.

**Fixed-size chunks (200 characters):** a chunk counts as correct when it overlaps the correct policy. Four questions missed at top-1:

| Question | Expected | Top-1 chunk | Likely reason |
|---|---|---|---|
| My food reached after an hour, do I get anything for the wait? | P01 | P03/P04 | The chunk mixes the end of P03 with P04's "within 1 hour of delivery", which matches "an hour" more strongly than P01's wording |
| The biryani was stone cold and soggy when it arrived | P04 | P02 | P04 is cut across two chunks, so "cold, stale, spilled" is separated from its context; the half about refunds resembles the refund-timeline chunk |
| Amount debited from my UPI but the order did not go through | P05 | P06/P07 | P05 is cut mid-sentence; a chunk about orders and online payment (P06/P07) shares more words with "order did not go through" |
| Do Gold members pay delivery fee on small orders? | P11 | P06/P07 | "pay ... orders ... INR" matches the Cash on Delivery chunk ("orders up to 2000 INR must be paid online"), and P11's "free delivery on orders above 199 INR" is split from "Gold members" |

These misses show the main weakness of fixed-size chunking: cutting a policy in the middle separates its key words from each other.

### Conclusion

Section-based semantic retrieval achieved the strongest overall performance. It achieved 100% Hit@3 and preserved complete policy sections, making it more suitable than fixed-size chunks for retrieving customer-care policies.


## 4. Semantic-Only Grounded Answer Generation and Threshold Evaluation

A deterministic mock LLM was implemented to generate answers using retrieved policy context. Each answer includes its source policy ID.

The similarity threshold was calibrated using 12 in-scope questions and 3 out-of-scope questions.

**Selected MIN_SCORE: 0.35**

Threshold selection evidence:

- Lowest in-scope similarity score: 0.4077.
- Highest out-of-scope similarity score: 0.1443.
- The threshold separates all 12 in-scope questions from all 3 out-of-scope questions.

### Answer Evaluation Results

| Evaluation | Result |
|---|---:|
| In-scope questions answered | 12/12 |
| Correct policy citations | 11/12 |
| Out-of-scope questions refused | 3/3 |
| False refusals | 0 |
| Incorrect policy citation | 1 |

The late-delivery question retrieved P04 as the top result, although the correct policy P01 was ranked second with a similarity score of 0.4752.

All three out-of-scope questions returned the exact refusal:

`No policy found for this question.`

The results demonstrate that the confidence threshold successfully prevents unsupported answers for the tested out-of-scope questions. However, a high similarity score alone does not guarantee that the top-ranked policy is correct. Retrieval ranking requires further evaluation and improvement.

## 5. Final Hybrid Retrieval and Grounded Answer Evaluation

Hybrid retrieval combines semantic similarity (70%) with keyword matching (30%). This improves retrieval when important policy terms appear directly in the customer query.

The final answer-generation threshold was set to MIN_SCORE = 0.25.

Threshold selection evidence:
- Lowest in-scope hybrid top-1 score: 0.3370 (P12).
- Highest out-of-scope hybrid top-1 score: 0.1266 (laptop question).
- The threshold of 0.25 separates all 12 in-scope questions from all 3 out-of-scope questions in this evaluation set.

### Hybrid Top-1 Retrieval Results

| Question | Expected | Retrieved | Top-1 Score |
|---|---|---|---:|
| Late delivery compensation | P01 | P01 | 0.5126 |
| Refund after cancellation | P02 | P02 | 0.5484 |
| Missing raita | P03 | P03 | 0.3454 |
| Cold and soggy food | P04 | P04 | 0.4187 |
| UPI deducted, no order | P05 | P05 | 0.5375 |
| COD for 3000 INR | P06 | P06 | 0.5580 |
| Immediate cancellation | P07 | P07 | 0.5948 |
| Combine promo codes | P08 | P08 | 0.6792 |
| Update mobile number | P09 | P09 | 0.5972 |
| App freezes | P10 | P10 | 0.4909 |
| Gold delivery fees | P11 | P11 | 0.6989 |
| Unresolved complaint | P12 | P12 | 0.3370 |
| Capital of Australia | Out of scope | Refused | 0.0145 |
| Laptop under 60000 INR | Out of scope | Refused | 0.1266 |
| Mutual fund advice | Out of scope | Refused | 0.0433 |

### Final Answer Evaluation

- Correct policy citations: 12/12 (100%).
- Correct out-of-scope refusals: 3/3 (100%).
- False refusals: 0.
- Incorrect policy citations: 0.

All 12 in-scope questions received answers grounded in the correct policy section. All 3 out-of-scope questions returned exactly: `No policy found for this question.`

Hybrid retrieval corrected the late-delivery issue observed with semantic-only retrieval by combining semantic relevance with direct keyword evidence.

### Limitations of the Final Settings

The 70/30 hybrid weighting and MIN_SCORE = 0.25 were chosen after seeing the results on the same 15 questions that are used to evaluate them, so the 12/12 and 3/3 results are optimistic. Only three out-of-scope questions were tested. MIN_SCORE sits in a wide gap between the highest out-of-scope score (0.1266) and the lowest in-scope score (0.3370), but new questions could fall inside that gap. Because the final score combines cosine similarity with keyword matching, MIN_SCORE is applied to the hybrid top-1 score rather than to a pure cosine score. A larger, separate set of test questions would give a fairer estimate.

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
