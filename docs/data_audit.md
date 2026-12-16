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

After cleaning, the dataset was expected to contain:

- 4,000 records.
- 21 original columns plus the newly created `is_high_value_order` column.
- No remaining missing values.
- No remaining exact duplicate rows.
- 4,000 unique order IDs.

The cleaned dataset was saved as `data/processed/orders_clean.csv`.

# Feature Engineering
## Distance band Bin edge
______________________________
|Distance	Distance band |
|_____________________________|
1 km	    |      Very Short
4 km	    |       Short
7 km	    |       Medium
10 km	    |       Long
13 km	    |      Very Long

