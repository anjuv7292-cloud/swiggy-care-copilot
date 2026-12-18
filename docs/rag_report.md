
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
