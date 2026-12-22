### Customer Segmentation – Selection of Optimal K

K-Means clustering was evaluated for K values ranging from 2 to 6 using inertia and silhouette scores. K = 3 was selected because it achieved the highest silhouette score of 0.7000, indicating good separation and cohesion among the customer groups. A substantial reduction in inertia was also observed when increasing K from 2 to 3. Although inertia continued to decrease for higher K values, their silhouette scores were lower, making K = 3 the most suitable choice.

**K selection table** (customer features scaled with StandardScaler, `random_state=42`, `n_init=10`)

| K | Inertia | Silhouette |
|---:|---:|---:|
| 2 | 1473.63 | 0.5337 |
| 3 | 465.91 | 0.7000 |
| 4 | 362.45 | 0.5825 |
| 5 | 305.23 | 0.5777 |
| 6 | 260.35 | 0.4919 |

### Customer Segment Profiles

| Segment | Business name | Customers | Avg orders (90 days) | Avg order value (₹) | Avg tenure (days) | Refund rate |
|---:|---|---:|---:|---:|---:|---:|
| 0 | New Occasional Customers | 366 | 2.2 | 325.9 | 61.0 | 11.41% |
| 1 | Loyal Regulars | 412 | 14.0 | 278.6 | 704.6 | 9.90% |
| 2 | Premium Big Spenders | 270 | 5.1 | 740.0 | 511.0 | 12.78% |

- **New Occasional Customers:** joined recently (about 2 months ago) and order rarely.
- **Loyal Regulars:** the largest group. They order about 14 times in 90 days, have been customers for about 2 years, and have the lowest refund rate.
- **Premium Big Spenders:** the highest average order value (about ₹740) and the highest refund rate.

Known simplification: the scaler and K-Means were fitted on all customers before the train/test split.

### Train/Test Split

The segmented dataset containing 4,000 orders was divided into training and testing datasets using an 80:20 split. The `train_test_split()` function was configured with `random_state=42` and `stratify=y` to ensure reproducibility and maintain the class distribution.

| Dataset | No Refund (0) | Refund (1) | Total |
|---|---:|---:|---:|
| Training | 2,858 | 342 | 3,200 |
| Testing | 715 | 85 | 800 |

The refund rate was 10.688% in the training dataset and 10.625% in the testing dataset, compared with the original rate of 10.675%. This demonstrates that stratification successfully maintained a similar target distribution in both datasets.

### Baseline Model and Logistic Regression

A Dummy Classifier using the most frequent class strategy was developed as the baseline model. It predicted no refund for every order and achieved an accuracy of 89.38%.

Logistic Regression was then trained using standardized features (default `lbfgs` solver, `max_iter=1000`, `random_state=42`). StandardScaler was incorporated into a Pipeline to ensure that scaling was fitted exclusively on the training dataset.

**Model evaluation results**

| Metric | Dummy Classifier | Logistic Regression |
|---|---:|---:|
| Accuracy | 0.8938 | 0.9138 |
| Precision | 0.0000 | 0.9000 |
| Recall | 0.0000 | 0.2118 |
| F1-score | 0.0000 | 0.3429 |
| ROC AUC | N/A | 0.7901 |

**Logistic Regression confusion matrix**

| Actual / Predicted | No Refund | Refund |
|---|---:|---:|
| No Refund | 713 | 2 |
| Refund | 67 | 18 |

The Logistic Regression model achieved 91.38% accuracy, 90.00% precision, 21.18% recall, 34.29% F1-score and 0.7901 ROC AUC. Although precision was high, the low recall indicates that the model missed many actual refund cases at the default classification threshold.

**Why accuracy is insufficient**

The dataset is imbalanced, with only 10.675% of orders belonging to the refund class. A classifier can achieve high accuracy by predominantly predicting the majority class while failing to identify refund cases. Therefore, precision, recall, F1-score and ROC AUC provide additional information about model performance.


### Ensemble Models and Cross-Validation

Random Forest and XGBoost classifiers were trained and compared with the Logistic Regression baseline using the same stratified training and testing datasets.

**Test-set performance**

| Model | Accuracy | Precision | Recall | F1-score | ROC AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.9138 | 0.9000 | 0.2118 | 0.3429 | 0.7901 |
| Random Forest | 0.9125 | 0.9412 | 0.1882 | 0.3137 | 0.7415 |
| XGBoost | 0.9075 | 0.7200 | 0.2118 | 0.3273 | 0.7329 |

The Random Forest model achieved an out-of-bag (OOB) accuracy score of 0.9041.

**Confusion matrices at the default threshold of 0.5 (test set, 800 orders)**

| Model | True negatives | False positives | False negatives | True positives |
|---|---:|---:|---:|---:|
| Logistic Regression | 713 | 2 | 67 | 18 |
| Random Forest | 714 | 1 | 69 | 16 |
| XGBoost | 708 | 7 | 67 | 18 |

All three untuned models miss most refund cases (67 to 69 of 85) at the default threshold.

**Five-fold stratified cross-validation**

Five-fold StratifiedKFold cross-validation was performed on the training dataset using ROC AUC as the scoring metric.

| Model | Training ROC AUC | Mean CV ROC AUC | CV Standard Deviation | Overfit Gap |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.7866 | 0.7637 | 0.0244 | 0.0229 |
| Random Forest | 1.0000 | 0.7393 | 0.0192 | 0.2607 |
| XGBoost | 0.9533 | 0.7396 | 0.0130 | 0.2137 |

Logistic Regression achieved the highest mean cross-validation ROC AUC of 0.7637 and the smallest overfitting gap of 0.0229. Random Forest showed a substantial overfitting gap of 0.2607, while XGBoost showed a gap of 0.2137. These results suggest that Logistic Regression generalizes more consistently than the two ensemble models in their current configurations.


### Hyperparameter Tuning

Random Forest was tuned using GridSearchCV with 27 hyperparameter combinations and 5-fold stratified cross-validation. The best parameters were `n_estimators=300`, `max_depth=10`, and `min_samples_split=10`. The best cross-validation ROC AUC was 0.7581.

XGBoost was tuned using RandomizedSearchCV with 20 randomly selected hyperparameter combinations and 5-fold stratified cross-validation. The best parameters were `n_estimators=400`, `max_depth=2`, `learning_rate=0.01`, `subsample=1.0`, `colsample_bytree=0.8`, `min_child_weight=3`, `reg_lambda=5`, and `scale_pos_weight=8`. The best cross-validation ROC AUC was 0.7725.

ROC AUC was selected as the tuning metric because it evaluates the model's ability to distinguish between refund and non-refund orders across classification thresholds and is suitable for this imbalanced dataset.

| Tuned Model | Best CV ROC AUC | Test ROC AUC | Test Precision | Test Recall | Test F1-score |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.7581 | 0.7724 | 0.4615 | 0.3529 | 0.4000 |
| XGBoost | 0.7725 | 0.7923 | 0.2442 | 0.6235 | 0.3510 |

**Champion candidate:** Tuned XGBoost was selected as the leading candidate because it achieved the highest cross-validation ROC AUC of 0.7725 among the evaluated models. Final champion selection is based on cross-validation performance rather than test-set performance.


**Confusion matrices of the tuned models at threshold 0.5**

| Model | True negatives | False positives | False negatives | True positives |
|---|---:|---:|---:|---:|
| Tuned Random Forest | 680 | 35 | 55 | 30 |
| Tuned XGBoost | 551 | 164 | 32 | 53 |

### Decision Threshold and Business Cost

The tuned XGBoost champion gives each order a risk score. Orders with a score at or above the threshold are flagged as risky. Each false positive (a flagged order that did not request a refund) costs ₹15 and each false negative (a missed refund) costs ₹120.

| Threshold | Flagged orders | True positives | False positives | False negatives | Precision | Recall | F1-score | FP cost | FN cost | Total cost |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | 706 | 84 | 622 | 1 | 11.9% | 98.8% | 21.2% | ₹9,330 | ₹120 | ₹9,450 |
| 0.3 | 493 | 76 | 417 | 9 | 15.4% | 89.4% | 26.3% | ₹6,255 | ₹1,080 | ₹7,335 |
| 0.4 | 357 | 69 | 288 | 16 | 19.3% | 81.2% | 31.2% | ₹4,320 | ₹1,920 | ₹6,240 |
| 0.5 | 217 | 53 | 164 | 32 | 24.4% | 62.4% | 35.1% | ₹2,460 | ₹3,840 | ₹6,300 |

Threshold 0.4 gives the lowest total cost (₹6,240). At 0.4 the model flags 357 of 800 orders (44.6%) and catches 69 of 85 refunds (recall 81.2%), but only 19.3% of flagged orders actually request a refund. This trade-off is acceptable because a missed refund costs eight times more than an unnecessary check. F1 is highest at 0.5 (35.1%), but F1 treats both errors as equally bad; the business cost does not, so the cost-based threshold 0.4 is chosen over the F1-best one.

**Limitation:** the threshold was chosen on the test set, so the ₹6,240 cost is optimistic. A fairer approach would choose the threshold on a separate validation set or on cross-validated predictions from the training data. Also, because `scale_pos_weight=8` was used, the scores are not calibrated probabilities, so 0.4 is a risk-score cut-off, not a 40% chance of a refund.

### Regularization and Model Interpretation

L1 and L2 regularization were applied to Logistic Regression using the same training dataset and comparable regularization strength. Both models used `solver='liblinear'`, because it supports both the L1 and L2 penalties, and the same regularization strength `C=1.0` (C is the inverse of strength, so a smaller C means stronger regularization). L2 regularization produced zero exact-zero coefficients, whereas L1 regularization produced eight exact-zero coefficients, effectively removing eight features from the model: delivery distance, promised ETA, value per item, North Indian cuisine, Card payment, Wallet payment, and two customer-segment indicators (`segment_1` and `segment_2`).

Random Forest feature importance identified delay ratio, delay duration and actual delivery time as the three most important predictors. The Random Forest achieved an out-of-bag score of 0.9041. These results suggest that delivery delays and delivery performance are important factors associated with refund requests.

**Top 10 Random Forest impurity importances** (`n_estimators=300`, `random_state=42`, fitted on the training set)

| Rank | Feature | Impurity importance |
|---:|---|---:|
| 1 | `delay_ratio` | 0.1075 |
| 2 | `delay_min` | 0.1033 |
| 3 | `actual_delivery_min` | 0.0908 |
| 4 | `value_per_item` | 0.0562 |
| 5 | `delivery_distance_km` | 0.0559 |
| 6 | `order_value_inr` | 0.0551 |
| 7 | `customer_tenure_days` | 0.0543 |
| 8 | `avg_order_value_inr` | 0.0539 |
| 9 | `restaurant_rating` | 0.0529 |
| 10 | `promised_eta_min` | 0.0473 |

Permutation importance was calculated on the test dataset using ROC AUC scoring for the same ten leading features. Delay ratio (0.041341) and delay duration (0.037968) showed the highest positive importance. Five features had negative permutation importance: average order value, promised ETA, delivery distance, value per item and order value. These features showed little independent predictive signal in this fitted model on the test dataset.

**Permutation importance for the same 10 features** (test set, ROC AUC scoring, `n_repeats=10`, `random_state=42`)

| Rank | Feature | Mean drop in ROC AUC |
|---:|---|---:|
| 1 | `delay_ratio` | 0.041341 |
| 2 | `delay_min` | 0.037968 |
| 3 | `restaurant_rating` | 0.021815 |
| 4 | `actual_delivery_min` | 0.012499 |
| 5 | `customer_tenure_days` | 0.001402 |
| 6 | `avg_order_value_inr` | -0.004014 |
| 7 | `promised_eta_min` | -0.004155 |
| 8 | `delivery_distance_km` | -0.004503 |
| 9 | `value_per_item` | -0.006346 |
| 10 | `order_value_inr` | -0.007448 |

A negative value means that shuffling the feature slightly improved the test ROC AUC, so the model does not really rely on it. Impurity importance can overrate continuous features with many split points, which is why permutation importance was used as a check.


### Fairness Analysis: Metro vs Tier-2

Fairness analysis was performed using the tuned XGBoost champion model at a classification threshold of 0.4. The test dataset contained 634 Metro orders and 166 Tier-2 orders. The actual refund counts were 67 and 18, respectively.

The risky prediction share was 41.80% for Metro and 55.42% for Tier-2, resulting in an absolute gap of 13.62 percentage points. Recall was 80.60% for Metro and 83.33% for Tier-2, with a difference of 2.74 percentage points. Precision was 20.38% for Metro and 16.30% for Tier-2.

| Group | Test orders | Actual refunds | Flagged risky | Flagged share | True positives | False positives | False negatives | Recall | Precision | False positive rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Metro | 634 | 67 | 265 | 41.80% | 54 | 211 | 13 | 80.60% | 20.38% | 37.21% |
| Tier-2 | 166 | 18 | 92 | 55.42% | 15 | 77 | 3 | 83.33% | 16.30% | 52.03% |
| Gap | | | | 13.62 pts | | | | 2.74 pts | 4.08 pts | 14.81 pts |

The model showed relatively similar recall across both groups, but a noticeable difference in risky prediction share. Therefore, fairness cannot be concluded based on recall alone. The Tier-2 group had only 18 actual refund cases, making its performance estimates less reliable. Further monitoring, collection of additional Tier-2 data and investigation of operational differences are recommended.

**Is the gap acceptable?** Tier-2 customers who do not request a refund are flagged more often than Metro customers (false positive rate 52.03% vs 37.21%). In this project a flag only triggers a low-cost proactive check (₹15), not a refusal of a refund, so the gap is acceptable for now. It would not be acceptable if flags were used to deny refunds or delay service.

**Mitigation:** choose a separate threshold for each city tier (or recalibrate the scores per tier) so that the false positive rates are closer, and re-check the gap once more Tier-2 orders are available.

### Prediction Timing and Feature Availability

The refund-risk model includes observed delivery information such as actual_delivery_min, delay_min and delay_ratio. These features are only available once delivery progress or outcome information has been observed. Consequently, the current model should be interpreted as a post-delivery or outcome-informed refund-risk assessment, not as a prediction that can be made entirely at order placement. A future pre-delivery model would require restricting its features to information available before or during delivery and evaluating that model separately.
