# Swiggy Care Copilot

## Overview

An integrated, AI-powered customer support assistant for Swiggy-style food delivery operations. The project combines customer segmentation, refund-risk prediction, ticket classification, policy retrieval (RAG), conversation memory, and a FastAPI service.

Built using synthetic order and support-ticket datasets, the system demonstrates how machine learning and retrieval-based AI can support customer-care teams with faster, more consistent and policy-grounded responses.

## Project objectives

- Prepare and analyze synthetic order and customer data.
- Segment customers using K-Means clustering.
- Predict refund risk using machine learning.
- Classify customer-support tickets using NLP.
- Retrieve relevant customer-care policies using semantic (cosine similarity) search.
- Build an integrated agent with tools, reasoning traces and conversation memory.
- Expose the system through a REST API using FastAPI.
- Evaluate model performance, fairness considerations and responsible AI requirements.

## System architecture

```text
                    Customer / API Request
                             |
                             v
                      FastAPI (app.py)
                             |
             +---------------+---------------+
             |               |               |
             v               v               v
        Refund Risk       Ticket Triage    Customer Ask
        Prediction        Classification       |
             |               |                v
             v               v          Integrated Agent
        XGBoost Model     Sentence             |
                          Embeddings      +----+----+
                                          |         |
                                          v         v
                                      Agent Tools  Memory
                                          |         |
                              +-----------+         |
                              |                     |
                         Order Lookup          Key Facts
                         Compensation          Buffer
                         Risk Prediction       Vector Recall
                         Policy Search
                              |
                              v
                       Cosine Policy RAG
                              |
                              v
                     Grounded Response
```

## Repository layout

```text
swiggy-care-copilot/
├── app.py
├── data/
│   ├── raw/
│   │   ├── orders.csv
│   │   ├── tickets.csv
│   │   └── policies.md
│   └── processed/
│       ├── orders_clean.csv
│       ├── orders_features.csv
│       ├── orders_model.csv
│       ├── customer_segments.csv
│       ├── ticket_embeddings.npy
│       ├── ticket_labels.csv
│       ├── ticket_misclassifications.csv
│       ├── predictions.csv
│       ├── policy_section_embeddings.npy
│       ├── policy_fixed_embeddings.npy
│       ├── policy_section_store.json
│       └── policy_fixed_store.json
├── docs/
│   ├── agent_report.md
│   ├── api_log.md
│   ├── data_audit.md
│   ├── eda_findings.md
│   ├── modelling_report.md
│   ├── rag_report.md
│   └── text_report.md
├── models/
│   ├── model_registry.md
│   ├── model_v1.pkl
│   ├── model_v2.pkl
│   ├── segmenter.pkl
│   ├── ticket_mlp_v1.pt
│   └── ticket_tfidf_v1.pkl
├── prompts/
│   └── system_prompt.md
├── scripts/
│   ├── generate_api_log.py
│   ├── make_eda_tables.py
│   ├── run_agent_scenarios.py
│   ├── run_agent_session.py
│   └── run_hallucination_check.py
├── src/
│   ├── agent.py
│   ├── analyze_text.py
│   ├── compare_ticket_models.py
│   ├── data.py
│   ├── features.py
│   ├── generate_data.py
│   ├── llm.py
│   ├── memory.py
│   ├── predict.py
│   ├── rag.py
│   ├── refund_model_worker.py
│   ├── run_audit.py
│   ├── run_cleaning.py
│   ├── run_features.py
│   ├── segments.py
│   ├── test_text.py
│   ├── text.py
│   ├── ticket_embeddings.py
│   ├── ticket_mlp.py
│   ├── ticket_model.py
│   ├── train.py
│   └── tools.py
├── requirements.txt
└── README.md
```

## Dataset description

### Orders

The raw order dataset contains 4,080 records. After removing 80 duplicate records, the cleaned dataset contains 4,000 orders.

Features include:

- Order and customer identifiers.
- Order date, hour, city and city tier.
- Cuisine, payment mode, weather and membership.
- Order value, item count and delivery distance.
- Promised and actual delivery times.
- Restaurant rating and customer information.
- Refund-request outcome.

Missing numeric values are handled during cleaning, including median imputation for relevant fields.

### Customer support tickets

The ticket dataset contains 900 labeled support tickets across six categories:

1. `late_delivery`
2. `wrong_or_missing_item`
3. `payment_failure`
4. `refund_status`
5. `food_quality`
6. `app_or_account`

### Policy handbook

The policy handbook contains 12 sections, P01–P12, covering delivery compensation, refunds, missing items, food quality, payments, cancellations, promotions, membership benefits and escalation.

All datasets are synthetic and intended for experimentation, not real customer decisions.

## Setup

Python 3.12 is recommended for the tested environment.

```bash
git clone https://github.com/anjuv7292-cloud/swiggy-care-copilot.git
cd swiggy-care-copilot

python3.12 -m venv .venv312
source .venv312/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## How to reproduce

Use the Python 3.12 environment and run commands from the project root in this order:

```bash
python src/generate_data.py
python src/run_audit.py
python src/run_cleaning.py
python scripts/make_eda_tables.py
python src/run_features.py
python src/segments.py
python src/train.py
python -m src.ticket_model
python -m src.ticket_embeddings
python src/ticket_mlp.py
python -m src.compare_ticket_models
python src/rag.py
python scripts/run_hallucination_check.py
python scripts/run_agent_session.py
python scripts/run_agent_scenarios.py
```

To regenerate the API log, start the server in one terminal with `uvicorn app:app --reload`, then run `python scripts/generate_api_log.py` in another terminal. The API must be running for the log-generation script.

## Running the API

Start the server from the project root:

```bash
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

API documentation is available at:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API health and model version |
| POST | `/predict-risk` | Predict refund risk for an order |
| POST | `/triage` | Classify a customer support ticket |
| POST | `/ask` | Run the integrated customer-care agent |

The `/ask` endpoint accepts a message and session ID. A separate conversation memory is maintained for each session during the running application process.

Invalid request payloads are rejected using HTTP 422 validation responses.

## Results summary

The following table summarizes the evaluated models and retrieval results.

| Component | Model / Method | Evaluation result |
|---|---|---:|
| Customer segmentation | K-Means, K=3 | Silhouette 0.7000 |
| Refund risk | Tuned XGBoost | Test ROC AUC 0.7923 |
| Refund risk | Tuned XGBoost | Test recall 0.6235 at threshold 0.5; 0.812 at the deployed 0.40 |
| Refund risk | Tuned XGBoost | Test F1 0.3510 at threshold 0.5; 0.312 at the deployed 0.40 |
| Ticket classification | TF-IDF + Logistic Regression | Macro-F1 0.9500 |
| Ticket classification | Sentence embeddings + MLP | Macro-F1 0.9722 |
| Policy retrieval | Section semantic retrieval | Hit@1 83.33% (10/12) |
| Policy retrieval | Section semantic retrieval | Hit@3 91.67% (11/12) |
| Policy RAG (section chunks, cosine) | Citation evaluation, exact brief questions | 10/12 correct, 3/3 out-of-scope refused |

### Refund-risk model comparison

The tuned XGBoost model was selected as the champion candidate based on cross-validation ROC AUC.

| Metric | Tuned XGBoost |
|---|---:|
| Best cross-validation ROC AUC | 0.7725 |
| Test ROC AUC | 0.7923 |
| Test precision at threshold 0.5 | 0.2442 |
| Test recall at threshold 0.5 | 0.6235 |
| Test F1-score at threshold 0.5 | 0.3510 |
| Deployed decision threshold (lowest business cost) | 0.40 |
| Test precision at 0.40 | 0.193 |
| Test recall at 0.40 | 0.812 |
| Test F1-score at 0.40 | 0.312 |

The model prioritizes recall to help identify potentially high-risk orders. Its relatively low precision means that many flagged orders will not ultimately require a refund.

Detailed evaluation results are available in `docs/modelling_report.md`.

### Batch and real-time prediction

The prediction implementation supports both single-order and batch inference.

| Measurement | Result |
|---|---:|
| 100 individual predictions | 0.4663 seconds |
| Average individual prediction | 4.663 ms |
| Batch prediction of 4,000 orders | 0.0244 seconds |
| Average batch processing time per order | 0.0061 ms |
| Maximum difference across 20 parity checks | 0 |

The first 20 batch predictions matched their corresponding individual predictions within a tolerance of 1e-9.

Real-time inference is appropriate for an individual customer-care interaction. Batch inference is useful for periodic monitoring and large-scale operational analysis.

## Model card

### Model purpose

The refund-risk model estimates the probability that an order will result in a refund request.

Its intended uses include:

- Prioritizing orders for customer-care review.
- Identifying potentially high-risk delivery experiences.
- Supporting operational analysis of refund patterns.
- Helping human agents investigate customer issues.

### Intended users

Customer-care teams, operations analysts and project evaluators.

### Training data

- 4,000 cleaned synthetic orders.
- Features include delivery delays, order characteristics, customer activity and categorical order information.
- Target: `refund_requested`.

The dataset does not represent actual Swiggy customer transactions.

### Performance

The selected tuned XGBoost candidate achieved:

- Test ROC AUC: 0.7923.
- Test recall: 0.6235 at the default 0.5 threshold, 0.812 at the deployed 0.40 threshold.
- Test precision: 0.2442 at 0.5, 0.193 at 0.40.
- Test F1-score: 0.3510 at 0.5, 0.312 at 0.40.

A decision threshold of 0.40 is used for the high-risk flag.

### Explainability

Feature-importance and permutation-importance analysis identified delivery delay ratio and delay duration among the strongest predictors.

The model's predictions should be interpreted as risk estimates, not explanations of individual customer behavior.

### Fairness findings

A Metro versus Tier-2 comparison was conducted at the 0.40 threshold.

| Measure | Metro | Tier-2 |
|---|---:|---:|
| Risky prediction share | 41.80% | 55.42% |
| Recall | 80.60% | 83.33% |
| Precision | 20.38% | 16.30% |

The difference in risky prediction share is 13.62 percentage points.

The Tier-2 subgroup has only 18 actual refund cases in the test set, so these estimates have limited statistical reliability.

Fairness across all customer groups has not been established. Further evaluation using representative real-world data and additional subgroup analysis would be required before deployment.

### Limitations

- Training and evaluation data are synthetic.
- The model may not generalize to actual delivery operations.
- Low precision can generate unnecessary reviews.
- Subgroup fairness estimates are limited by small sample sizes.
- Data and policy changes can cause model drift.
- Model probabilities should not be treated as guaranteed outcomes.

### Human oversight

**High-risk predictions must be reviewed by a human customer-care agent.**

The model must not automatically deny refunds, restrict customers or make final compensation decisions. Refund eligibility must be determined using the applicable policy and verified order information.

## Monitoring and retraining

The following are proposed operational monitoring triggers, not currently active production alerts.

| Monitoring signal | Proposed trigger | Recommended action |
|---|---|---|
| Refund rate | More than 15%, or deviation of 3 percentage points from the 10.675% baseline | Retrain the refund-risk model on the latest labelled orders and re-check the 0.40 threshold |
| Delivery delays | 95th percentile delay above 90 minutes or a 20% week-over-week increase | Retrain the refund-risk model, because delay ratio and delay minutes are the strongest predictors in the Part B importance analysis |
| Ticket category mix | Any category changes by more than 10 percentage points | Retrain the ticket classifier on newly labelled tickets |
| High-risk prediction share | Changes by more than 10 percentage points | Check feature drift, then retrain the refund-risk model |
| Model performance | ROC AUC falls below 0.75 on a newly labeled evaluation set | Retrain and compare against the champion before replacing it |

Recommended monitoring frequency:

- Weekly: delivery delays, refund rates and ticket category distribution.
- Monthly: prediction distributions, subgroup fairness and model performance.
- After major policy or feature changes: evaluate the affected retrieval and prediction components.

Retraining should use updated, quality-checked and appropriately representative labeled data. Every new model should be evaluated against the existing champion before replacement.

## Versioning

### Current Git strategy

Git currently tracks:

- Source code and API implementation.
- Requirements and project configuration.
- Evaluation reports and documentation.
- Synthetic raw and processed datasets.
- Trained model files and embedding artifacts.

This makes the current project reproducible from its Git repository, although large data and binary artifacts increase repository size.

### Why the data version is needed (not reproducible from code alone)

The same code does not always give the same results. Results also depend on the exact data files and library versions. For example, with scikit-learn 1.10 instead of the pinned 1.6.1, `src/train.py` stops at the L1/L2 step because `LogisticRegression(penalty=...)` was removed, and a newer pandas prints different dtype names in the audit. The cleaned data, K-Means segments, embeddings and trained models are saved files, not just code outputs. So the data, model files and `requirements.txt` are versioned together with the code, and `models/model_registry.md` records which data, features and threshold each model version used.

### DVC strategy

DVC has not yet been configured in this repository.

For future development, DVC is recommended for larger datasets, frequently updated training data, model artifacts and generated embeddings.

A future DVC setup should version:

- Raw and processed datasets.
- Feature datasets.
- Trained model versions.
- Embedding stores and other large generated artifacts.

Git should continue tracking source code, configuration, documentation and DVC metadata files.

### Why versioning matters

Reproducing a prediction requires knowing which dataset, feature schema, model version and decision threshold were used.

Versioning these artifacts helps:

- Compare model performance across releases.
- Reproduce training and evaluation results.
- Investigate prediction changes.
- Roll back to a previous model when necessary.
- Maintain an auditable model-development history.

## Responsible AI checklist

| Requirement | Status | Evidence / explanation |
|---|---|---|
| 1. Data representativeness | Not met | Synthetic data provides controlled experimentation but does not represent the full real-world customer population. |
| 2. Missing values and outliers | Met | Data audit, duplicate removal, missing-value handling and outlier analysis are documented in `docs/data_audit.md`. |
| 3. Bias across groups | Not met | Metro versus Tier-2 fairness analysis is documented in `docs/modelling_report.md`; further subgroup evaluation is needed. |
| 4. Model stability | Met | Stratified split and 5-fold cross-validation in `docs/modelling_report.md`. |
| 5. Explainability | Met | Feature importance and permutation importance in `docs/modelling_report.md`. |
| 6. Privacy | Met | The project uses synthetic customer and order data, not actual customer records. |
| 7. Human oversight | Met | README, Model card, Human oversight: high-risk cases require human review; automated refund denial is not permitted. |
| 8. Continuous monitoring | Not met | Monitoring signals and retraining triggers are documented, but live production monitoring is not deployed. |

## Project reports

Detailed methodology and evaluation results are documented in:

- `docs/data_audit.md` — dataset quality and cleaning.
- `docs/eda_findings.md` — exploratory data analysis.
- `docs/modelling_report.md` — customer segmentation and refund-risk modelling.
- `docs/text_report.md` — ticket classification.
- `docs/rag_report.md` — policy retrieval evaluation.
- `docs/agent_report.md` — agent workflow, tool execution and conversation memory.
- `docs/api_log.md` — real API request/response logs and performance benchmarks.

## Versions used

The exact dependency versions are pinned in `requirements.txt`. Tested with Python 3.12.16.

| Package | Version |
|---|---:|
| pandas | 2.2.3 |
| numpy | 2.2.2 |
| scipy | 1.15.2 |
| scikit-learn | 1.6.1 |
| matplotlib | 3.10.1 |
| seaborn | 0.13.2 |
| fastapi | 0.168.3 |
| uvicorn | 0.58.0 |
| pydantic | 2.14.4 |
| joblib | 1.6.0 |
| nltk | 3.10.4 |
| sentence-transformers | 6.3.0 |
| torch | 2.16.0 |
| xgboost | 3.4.1 |

## Technology stack

- Python 3.12
- Pandas and NumPy
- Scikit-learn
- XGBoost
- PyTorch
- Sentence Transformers
- NLTK
- FastAPI
- Uvicorn
- Joblib
- Git

## Scope and disclaimer

Swiggy Care Copilot is an educational capstone project demonstrating data science, machine learning, NLP, retrieval-augmented generation, agent design and API integration.

It is not an official Swiggy product and is not approved for real customer-care decisions. All order records, tickets and policies are synthetic or created for this project.

Any real-world deployment would require representative data, security and privacy reviews, operational integration, model validation and human oversight.
