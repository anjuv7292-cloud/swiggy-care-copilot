# Exploratory Data Analysis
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

## 1. Five-Number Summary

     order_value_inr  delivery_distance_km  actual_delivery_min  restaurant_rating
min            95.00                   0.4                 13.0                2.5
25%           244.75                   2.4                 39.0                3.7
50%           312.00                   3.7                 49.0                4.1
75%           430.00                   5.4                 59.0                4.4
max          8874.00                  14.0                290.0                5.0
## 2. Outlier Detection Using IQR
order_value_inr 421
delivery_distance_km 106
actual_delivery_min 108
restaurant_rating 13

## 3. Correlation Analysis
actual_delivery_min     0.334324
restaurant_rating      -0.120365
order_hour              0.076916
items_count             0.051157
orders_last_90d        -0.033670
avg_order_value_inr     0.033371
delivery_distance_km    0.019707
promised_eta_min        0.017014
customer_tenure_days   -0.015389
customer_age           -0.006183
order_value_inr         0.000405
Name: refund_requested, dtype: float64

## 4. Refund Rate by City Tier
city_tier
Metro     10.055521
Tier-2    13.126492
Name: refund_requested, dtype: float64

## 5. Refund Rate by Payment Mode
payment_mode
Card                10.949868
Cash on Delivery    12.068966
UPI                 10.009058
Wallet              11.483254
Name: refund_requested, dtype: float64

## 6. Refund Rate by Weather
weather
Clear     9.790846
Rain     14.468630
Name: refund_requested, dtype: float64

## 7. Skewness Analysis
order_value_inr         12.342010
delivery_distance_km     1.059347
actual_delivery_min      2.629385
restaurant_rating       -0.138545
dtype: float64





