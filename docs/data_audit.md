# Data Audit Report

## 1. Dataset Overview
Dataset shape:
 (4080, 21)

## 2. Column Data types
Column data types:
order_id                    str
customer_id                 str
order_date                  str
order_hour                int64
city                        str
city_tier                   str
cuisine_category            str
membership_level            str
payment_mode                str
weather                     str
items_count               int64
order_value_inr           int64
delivery_distance_km    float64
promised_eta_min          int64
actual_delivery_min       int64
restaurant_rating       float64
customer_age            float64
customer_tenure_days      int64
orders_last_90d           int64
avg_order_value_inr       int64
refund_requested          int64
dtype: object

## 3. Missing Values
Missing values:
order_id                  0
customer_id               0
order_date                0
order_hour                0
city                      0
city_tier                 0
cuisine_category          0
membership_level          0
payment_mode              0
weather                   0
items_count               0
order_value_inr           0
delivery_distance_km      0
promised_eta_min          0
actual_delivery_min       0
restaurant_rating       169
customer_age            195
customer_tenure_days      0
orders_last_90d           0
avg_order_value_inr       0
refund_requested          0
dtype: int64

## 4. Duplicate Records
Duplicate rows:
80

## 5. Descriptive Statistics
Descriptive statistics:
        order_hour  items_count  order_value_inr  ...  orders_last_90d  avg_order_value_inr  refund_requested
count  4080.000000  4080.000000      4080.000000  ...      4080.000000          4080.000000       4080.000000
mean     17.283333     3.589216       397.343873  ...        10.912990           370.720343          0.106863
std       3.780392     1.583620       370.399715  ...         5.775062           184.174252          0.308977
min      10.000000     1.000000        95.000000  ...         1.000000           156.000000          0.000000
25%      14.000000     2.000000       244.750000  ...         5.000000           262.000000          0.000000
50%      18.000000     3.000000       312.000000  ...        13.000000           298.500000          0.000000
75%      20.000000     5.000000       430.000000  ...        15.000000           355.000000          0.000000
max      23.000000     9.000000      8874.000000  ...        22.000000           963.000000          1.000000

[8 rows x 12 columns]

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

The 421 outliers in eda_findings.md were counted on the raw file, which still contained the 80 duplicate rows. After duplicates are removed, 410 orders are flagged. This is far more than the 8 injected extreme values (INR 4,500 to 9,000) because order values are strongly right-skewed (skewness 12.34), so many ordinary larger orders also pass the upper fence. Deleting them would be wrong: they are real orders from real customers, and removing about 10% of the data would also remove genuine refund cases. They are flagged in is_high_value_order and kept.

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
