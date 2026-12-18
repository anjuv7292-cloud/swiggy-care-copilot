### Customer Segmentation – Selection of Optimal K

K-Means clustering was evaluated for K values ranging from 2 to 6 using inertia and silhouette scores. K = 3 was selected because it achieved the highest silhouette score of 0.7000, indicating good separation and cohesion among the customer groups. A substantial reduction in inertia was also observed when increasing K from 2 to 3. Although inertia continued to decrease for higher K values, their silhouette scores were lower, making K = 3 the most suitable choice.

### Train/Test Split

The segmented dataset containing 4,000 orders was divided into training and testing datasets using an 80:20 split. The `train_test_split()` function was configured with `random_state=42` and `stratify=y` to ensure reproducibility and maintain the class distribution.

| Dataset | No Refund (0) | Refund (1) | Total |
|---|---:|---:|---:|
| Training | 2,858 | 342 | 3,200 |
| Testing | 715 | 85 | 800 |

The refund rate was 10.688% in the training dataset and 10.625% in the testing dataset, compared with the original rate of 10.675%. This demonstrates that stratification successfully maintained a similar target distribution in both datasets.

### Baseline Model and Logistic Regression

A Dummy Classifier using the most frequent class strategy was developed as the baseline model. It predicted no refund for every order and achieved an accuracy of 89.38%.

Logistic Regression was then trained using standardized features. StandardScaler was incorporated into a Pipeline to ensure that scaling was fitted exclusively on the training dataset.

**Model evaluation results**

| Metric | Dummy Classifier | Logistic Regression |
|---|---:|---:|
| Accuracy | 0.8938 | 0.9137 |
| Precision | 0.0000 | 0.9000 |
| Recall | 0.0000 | 0.2118 |
| F1-score | 0.0000 | 0.3429 |
| ROC AUC | N/A | 0.7901 |

**Logistic Regression confusion matrix**

| Actual / Predicted | No Refund | Refund |
|---|---:|---:|
| No Refund | 713 | 2 |
| Refund | 67 | 18 |

The Logistic Regression model achieved 91.37% accuracy, 90.00% precision, 21.18% recall, 34.29% F1-score and 0.7901 ROC AUC. Although precision was high, the low recall indicates that the model missed many actual refund cases at the default classification threshold.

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

**Five-fold stratified cross-validation**

Five-fold StratifiedKFold cross-validation was performed on the training dataset using ROC AUC as the scoring metric.

| Model | Training ROC AUC | Mean CV ROC AUC | CV Standard Deviation | Overfit Gap |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.7867 | 0.7636 | 0.0245 | 0.0230 |
| Random Forest | 1.0000 | 0.7393 | 0.0192 | 0.2607 |
| XGBoost | 0.9533 | 0.7396 | 0.0130 | 0.2137 |

Logistic Regression achieved the highest mean cross-validation ROC AUC of 0.7636 and the smallest overfitting gap of 0.0230. Random Forest showed a substantial overfitting gap of 0.2607, while XGBoost showed a gap of 0.2137. These results suggest that Logistic Regression generalizes more consistently than the two ensemble models in their current configurations.


### Hyperparameter Tuning

Random Forest was tuned using GridSearchCV with 27 hyperparameter combinations and 5-fold stratified cross-validation. The best parameters were `n_estimators=300`, `max_depth=10`, and `min_samples_split=10`. The best cross-validation ROC AUC was 0.7581.

XGBoost was tuned using RandomizedSearchCV with 20 randomly selected hyperparameter combinations and 5-fold stratified cross-validation. The best parameters were `n_estimators=400`, `max_depth=2`, `learning_rate=0.01`, `subsample=1.0`, `colsample_bytree=0.8`, `min_child_weight=3`, `reg_lambda=5`, and `scale_pos_weight=8`. The best cross-validation ROC AUC was 0.7725.

ROC AUC was selected as the tuning metric because it evaluates the model's ability to distinguish between refund and non-refund orders across classification thresholds and is suitable for this imbalanced dataset.

| Tuned Model | Best CV ROC AUC | Test ROC AUC | Test Precision | Test Recall | Test F1-score |
|---|---:|---:|---:|---:|---:|
| Random Forest | 0.7581 | 0.7724 | 0.4615 | 0.3529 | 0.4000 |
| XGBoost | 0.7725 | 0.7923 | 0.2442 | 0.6235 | 0.3510 |

**Champion candidate:** Tuned XGBoost was selected as the leading candidate because it achieved the highest cross-validation ROC AUC of 0.7725 among the evaluated models. Final champion selection is based on cross-validation performance rather than test-set performance.


### Regularization and Model Interpretation

L1 and L2 regularization were applied to Logistic Regression using the same training dataset and comparable regularization strength. L2 regularization produced zero exact-zero coefficients, whereas L1 regularization produced eight exact-zero coefficients, effectively removing eight features from the model: delivery distance, promised ETA, value per item, North Indian cuisine, Card payment, Wallet payment, and two customer segment indicators.

Random Forest feature importance identified delay ratio, delay duration and actual delivery time as the three most important predictors. The Random Forest achieved an out-of-bag score of 0.9041. These results suggest that delivery delays and delivery performance are important factors associated with refund requests.

Permutation importance was calculated on the test dataset using ROC AUC scoring for the same ten leading features. Delay ratio (0.041341) and delay duration (0.037968) showed the highest positive importance. Five features had negative permutation importance: average order value, promised ETA, delivery distance, value per item and order value. These features showed little independent predictive signal in this fitted model on the test dataset.


### Fairness Analysis: Metro vs Tier-2

Fairness analysis was performed using the tuned XGBoost champion model at a classification threshold of 0.4. The test dataset contained 634 Metro orders and 166 Tier-2 orders. The actual refund counts were 67 and 18, respectively.

The risky prediction share was 41.80% for Metro and 55.42% for Tier-2, resulting in an absolute gap of 13.62 percentage points. Recall was 80.60% for Metro and 83.33% for Tier-2, with a difference of 2.74 percentage points. Precision was 20.38% for Metro and 16.30% for Tier-2.

The model showed relatively similar recall across both groups, but a noticeable difference in risky prediction share. Therefore, fairness cannot be concluded based on recall alone. The Tier-2 group had only 18 actual refund cases, making its performance estimates less reliable. Further monitoring, collection of additional Tier-2 data and investigation of operational differences are recommended.

### Prediction Timing and Feature Availability

The refund-risk model includes observed delivery information such as actual_delivery_min, delay_min and delay_ratio. These features are only available once delivery progress or outcome information has been observed. Consequently, the current model should be interpreted as a post-delivery or outcome-informed refund-risk assessment, not as a prediction that can be made entirely at order placement. A future pre-delivery model would require restricting its features to information available before or during delivery and evaluating that model separately.
