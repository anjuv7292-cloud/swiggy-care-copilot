# Data Audit Report

## 1. Dataset Overview

| Item | Value |
|---|---|
| Rows | 4080 |
| Columns | 21 |
| Source | `data/raw/orders.csv` (raw file, before cleaning) |

## 2. Column Data Types

| column | dtype | non_null |
|---|---|---|
| order_id | object | 4080 |
| customer_id | object | 4080 |
| order_date | object | 4080 |
| order_hour | int64 | 4080 |
| city | object | 4080 |
| city_tier | object | 4080 |
| cuisine_category | object | 4080 |
| membership_level | object | 4080 |
| payment_mode | object | 4080 |
| weather | object | 4080 |
| items_count | int64 | 4080 |
| order_value_inr | int64 | 4080 |
| delivery_distance_km | float64 | 4080 |
| promised_eta_min | int64 | 4080 |
| actual_delivery_min | int64 | 4080 |
| restaurant_rating | float64 | 3911 |
| customer_age | float64 | 3885 |
| customer_tenure_days | int64 | 4080 |
| orders_last_90d | int64 | 4080 |
| avg_order_value_inr | int64 | 4080 |
| refund_requested | int64 | 4080 |

## 3. Missing Values

| column | missing | missing_% |
|---|---|---|
| order_id | 0 | 0 |
| customer_id | 0 | 0 |
| order_date | 0 | 0 |
| order_hour | 0 | 0 |
| city | 0 | 0 |
| city_tier | 0 | 0 |
| cuisine_category | 0 | 0 |
| membership_level | 0 | 0 |
| payment_mode | 0 | 0 |
| weather | 0 | 0 |
| items_count | 0 | 0 |
| order_value_inr | 0 | 0 |
| delivery_distance_km | 0 | 0 |
| promised_eta_min | 0 | 0 |
| actual_delivery_min | 0 | 0 |
| restaurant_rating | 169 | 4.14 |
| customer_age | 195 | 4.78 |
| customer_tenure_days | 0 | 0 |
| orders_last_90d | 0 | 0 |
| avg_order_value_inr | 0 | 0 |
| refund_requested | 0 | 0 |

Only restaurant_rating and customer_age have missing values. Both are filled with the median (section 6.2).

## 4. Duplicate Records

| Check | Value |
|---|---|
| Fully duplicated rows | 80 |
| Rows after removing duplicates | 4000 |

## 5. Descriptive Statistics

All 12 numeric columns of the raw file (no columns hidden).

| column | count | mean | std | min | 25% | 50% | 75% | max |
|---|---|---|---|---|---|---|---|---|
| order_hour | 4080 | 17.28 | 3.78 | 10 | 14 | 18 | 20 | 23 |
| items_count | 4080 | 3.59 | 1.58 | 1 | 2 | 3 | 5 | 9 |
| order_value_inr | 4080 | 397.34 | 370.40 | 95 | 244.75 | 312 | 430 | 8874 |
| delivery_distance_km | 4080 | 4.13 | 2.37 | 0.40 | 2.40 | 3.70 | 5.40 | 14 |
| promised_eta_min | 4080 | 36.51 | 9.92 | 15 | 29 | 35 | 42 | 80 |
| actual_delivery_min | 4080 | 50.96 | 18.84 | 13 | 39 | 49 | 59 | 290 |
| restaurant_rating | 3911 | 4.08 | 0.49 | 2.50 | 3.70 | 4.10 | 4.40 | 5 |
| customer_age | 3885 | 40.80 | 13.89 | 18 | 28 | 41 | 53 | 65 |
| customer_tenure_days | 4080 | 557.57 | 293.42 | 3 | 417.75 | 588 | 755 | 1309 |
| orders_last_90d | 4080 | 10.91 | 5.78 | 1 | 5 | 13 | 15 | 22 |
| avg_order_value_inr | 4080 | 370.72 | 184.17 | 156 | 262 | 298.50 | 355 | 963 |
| refund_requested | 4080 | 0.11 | 0.31 | 0 | 0 | 0 | 0 | 1 |

## 6. Data Cleaning Decisions

### 6.1 Duplicate Removal

The raw dataset contained 4,080 rows, including 80 exact duplicate records.

The `drop_duplicates()` function was used to remove duplicate rows while retaining the first occurrence.

- Original records: 4,080
- Duplicate records removed: 80
- Records after duplicate removal: 4,000

### 6.2 Missing Value Treatment – Median Imputation

Missing values were identified in two columns:

| Column | Missing values |
|---|---:|
| restaurant_rating | 169 |
| customer_age | 195 |
| **Total** | **364** |

Median imputation was selected to handle these missing values.

The median was preferred over the mean because it is less affected by extreme values and skewed distributions. This method also helps preserve the available records instead of deleting rows containing missing values.

The median of each respective column was used to replace its missing values.

### 6.3 Date Conversion

The `order_date` column was initially stored as a string (`str`).

It was converted into datetime format using the specified format `%d-%m-%Y` to support date-based calculations and feature extraction.

### 6.4 Outlier Handling

Outliers in `order_value_inr` were identified using the Interquartile Range (IQR) method.

IQR = Q3 − Q1

- Lower boundary = Q1 − 1.5 × IQR
- Upper boundary = Q3 + 1.5 × IQR

The dataset contains 8 injected high-value order records in the range of ₹4,500–₹9,000.

These unusual values were retained rather than removed because they may represent genuine high-value customer transactions. Removing them could result in the loss of useful business information.

A boolean feature named `is_high_value_order` was created to flag outlier orders.

### 6.5 Final Dataset Validation

After cleaning, the dataset contains (verified in section 7 below):

- 4,000 records.
- 21 original columns plus the newly created `is_high_value_order` column.
- No remaining missing values.
- No remaining exact duplicate rows.
- 4,000 unique order IDs.

The cleaned dataset was saved as `data/processed/orders_clean.csv`.

## 6.6 Why these imputation statistics were chosen

- restaurant_rating: median = 4.1. Ratings are bounded between 2.5 and 5.0, so the median is a realistic rating value and is not pulled by the few very low scores.
- customer_age: median = 41. Ages are whole numbers spread across 18 to 65, so the median is a typical real age and is not distorted by either end.
- Both medians were calculated after duplicates were removed, on all rows. Calculating them on all rows (before any train/test split) is a known simplification.

## 6.7 Outlier flagging (order_value_inr)

| Item | Value |
|---|---:|
| Q1 | 245 |
| Q3 | 429 |
| IQR | 184 |
| Lower fence (Q1 - 1.5 x IQR) | -31 |
| Upper fence (Q3 + 1.5 x IQR) | 705 |
| Orders flagged in the clean data | 410 (10.25%) |

On the raw file, which still contained the 80 duplicate rows, the IQR rule flags 421 orders. eda_findings.md uses the 4,000 cleaned rows, where 410 orders are flagged. This is far more than the 8 injected extreme values (INR 4,500 to 9,000) because order values are strongly right-skewed (skewness 12.59 on the 4,000 cleaned rows), so many ordinary larger orders also pass the upper fence. Deleting them would be wrong: they are real orders from real customers, and removing about 10% of the data would also remove genuine refund cases. They are flagged in is_high_value_order and kept.

The data does not always follow the policy handbook. For example, 1 Cash on Delivery order is above the INR 2,000 cap in policy P06.

# 7. Feature Engineering Decisions

## 7.1 Distance bands

Manual bin edges are [0, 2, 5, 8, 11, infinity] with the first bin including its lowest value. The data runs from 0.4 to 14.0 km, so every row falls in a band (missing values: 0).

| Band | Range | Orders |
|---|---|---:|
| Very Short | 0 to 2 km | 758 |
| Short | above 2 to 5 km | 2065 |
| Medium | above 5 to 8 km | 898 |
| Long | above 8 to 11 km | 227 |
| Very Long | above 11 km (max 14.0) | 52 |

## 7.2 Membership encoding

membership_level_code uses the explicit mapping Basic = 0, Silver = 1, Gold = 2. An alphabetical integer encoding would give Basic = 0, Gold = 1, Silver = 2, which makes Gold look lower than Silver. Because membership has a natural order (Basic < Silver < Gold), the code must keep that order.

## 7.3 One-hot encoding

city_tier, cuisine_category, payment_mode and weather are nominal (no order), so each category becomes its own 0/1 column.

## 7.4 Why no scaling in build_features

Scaling uses the mean and standard deviation of the data. If it were done here, before the train/test split, information from the test rows would influence the training data. Scaling is therefore done later inside the Part B modelling pipeline, fitted on the training part only, which keeps the test set honest. Known simplification: the cleaning statistics (medians, IQR fences) and the customer segmentation in Part B are calculated on all rows.

# 8. Final Validation Results

| Check | Result |
|---|---:|
| Raw shape | 4080 x 21 |
| Exact duplicate rows removed | 80 |
| Clean rows | 4000 |
| Clean columns | 22 |
| Missing values after cleaning | 0 |
| Unique order_id values | 4000 |
| High-value orders flagged | 410 |
