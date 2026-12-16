# Swiggy Care Copilot

Swiggy Care Copilot is a Python project for exploring customer-care operations and building a support assistant around synthetic Swiggy-style order data. The repository currently includes data generation, audit and cleaning utilities, feature engineering, a care-policy handbook, and 900 labeled support tickets across six categories.

The project is designed for local, reproducible experimentation. It also identifies a few model and agent components that are scaffolded but not yet implemented.

## Project goals

- Audit and clean a synthetic order dataset.
- Engineer delivery, customer, and order features.
- Explore refund risk patterns.
- Classify customer-support tickets.
- Retrieve relevant care policies to ground support responses.
- Provide an agent workflow that combines data, text, retrieval, and policy context.

## Repository layout

```text
.
├── app.py                  # Application entry point (planned)
├── data/
│   ├── raw/
│   │   ├── orders.csv      # 4,080 raw order records
│   │   ├── tickets.csv     # 900 labeled support tickets
│   │   └── policies.md     # Care policy handbook
│   └── processed/
│       ├── orders_clean.csv
│       └── orders_features.csv
├── docs/
│   ├── data_audit.md       # Dataset audit and cleaning report
│   └── eda_findings.md     # Exploratory analysis findings
├── models/
│   └── model_registry.md   # Model registry (planned)
├── prompts/
│   └── system_prompt.md    # Copilot system prompt (planned)
└── src/
    ├── generate_data.py    # Generates the synthetic datasets
    ├── run_audit.py        # Audits and performs exploratory analysis
    ├── run_cleaning.py     # Produces the cleaned order dataset
    ├── run_features.py     # Builds the feature dataset
    ├── data.py             # Dataset loading and cleaning helpers
    ├── features.py         # Feature engineering helpers
    └── ...                 # Agent and modeling components under development
```

## Datasets

### Orders

`data/raw/orders.csv` contains 4,080 rows and 21 columns. It includes:

- Order and customer identifiers
- Order date, time, city, cuisine, payment, weather, and membership details
- Item count and order value
- Delivery distance and promised/actual delivery times
- Restaurant rating and customer tenure
- Refund-request outcome

The raw data contains 80 duplicate rows and missing values in `restaurant_rating` and `customer_age`. The cleaning pipeline removes duplicates and median-imputes missing numeric values.

### Support tickets

`data/raw/tickets.csv` contains 900 ticket records with:

| Column | Description |
|---|---|
| `ticket_id` | Unique ticket identifier |
| `order_id` | Associated order identifier |
| `ticket_text` | Customer message |
| `category` | One of six support categories |

The ticket categories are `late_delivery`, `wrong_or_missing_item`, `payment_failure`, `refund_status`, `food_quality`, and `app_or_account`.

### Care policies

`data/raw/policies.md` defines policy sections P01 through P12, covering delivery compensation, refund timelines, item issues, food quality, payments, cancellations, app support, membership benefits, and escalation.

## Setup

Run the project from the repository root.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

### Regenerate the synthetic data

```bash
python src/generate_data.py
```

This writes `data/raw/orders.csv`, `data/raw/tickets.csv`, and `data/raw/policies.md`. The generator uses a fixed random seed for reproducible output.

### Audit the order data

```bash
python src/run_audit.py
```

The audit reports dataset shape, types, missing values, duplicates, descriptive statistics, IQR outliers, refund correlations, and refund rates by relevant segments.

### Clean the order data

```bash
python src/run_cleaning.py
```

This writes `data/processed/orders_clean.csv`, with duplicate records removed and missing values median-imputed.

### Build features

```bash
python src/run_features.py
```

This writes `data/processed/orders_features.csv`. Feature engineering adds date components, delivery delay metrics, order value per item, distance bands, membership codes, and one-hot encoded categorical columns.

## Key findings

The current EDA report highlights several patterns:

- 421 order values and 108 actual delivery times are IQR outliers.
- Rainy-weather orders have a higher refund rate than clear-weather orders.
- Tier-2 city orders have a higher refund rate than Metro orders.
- Actual delivery delay has the strongest numeric correlation with `refund_requested` among the analyzed columns.

See [`docs/data_audit.md`](docs/data_audit.md) and [`docs/eda_findings.md`](docs/eda_findings.md) for the complete reports.

## Development status

The data preparation pipeline is implemented. The agent, retrieval, language-model, modeling, text classification, memory, and segment components are currently repository stubs or are under development.

Planned work includes:

- Ticket text preprocessing and classification
- Refund-risk modeling
- Policy document retrieval
- Tool and memory integration
- A conversational entry point in `app.py`
- Model and evaluation tracking
