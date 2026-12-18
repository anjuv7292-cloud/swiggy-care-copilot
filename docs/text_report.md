
# Ticket Text Classification Report

## 1. Text Cleaning and Preprocessing

### 1.1 Cleaning methodology

The `clean_text(s)` function performs the following operations in order:

1. Converts text to lowercase.
2. Removes web addresses using regular expressions.
3. Removes user mentions.
4. Removes order references such as `order #ORD000123`.
5. Removes hashtags.
6. Removes punctuation and digits.
7. Tokenises the text into individual words.

The `preprocess(s)` function applies additional processing:

- Removes English stop words using scikit-learn's built-in English stop-word list.
- Applies Porter stemming using NLTK.

### 1.2 Five examples of text cleaning

| Original ticket | Cleaned text |
|---|---|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT | got paneer instead of chicken wrong item delivered this is urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT | card was charged and the app says payment pending this is urgent |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474 | incomplete order delivered the raita is absent |
| order delayed by almost an hour, nobody is updating me, thanks | order delayed by almost an hour nobody is updating me thanks |

### 1.3 Stemming versus lemmatization

The selected technique is **Porter stemming**.

Three examples of differences between Porter stemming and verb lemmatization are:

| Original word | Porter stemming | Lemmatization |
|---|---|---|
| delivered | deliv | deliver |
| charged | charg | charge |
| updating | updat | update |

Lemmatization produces dictionary words, whereas stemming reduces words by removing common suffixes and may produce word fragments.

Porter stemming was selected because it is lightweight and helps group related word forms, allowing the ticket classifier to recognise similar complaint vocabulary without requiring a large language model during preprocessing.

### 1.4 Cleaning validation

The cleaning function was tested against the complete dataset.

| Validation | Result |
|---|---:|
| Total tickets | 900 |
| Successfully cleaned | 900 |
| Tickets with unwanted characters | 0 |
| Missing values | 0 |

All 900 tickets passed the cleaning validation.



## 2. Bag of Words and TF-IDF

### 2.1 Matrix construction

The 900 preprocessed tickets were converted into Bag of Words and TF-IDF representations using scikit-learn.

| Measurement | Bag of Words | TF-IDF |
|---|---:|---:|
| Vocabulary size | 170 | 170 |
| Matrix shape | (900, 170) | (900, 170) |
| Zero cells (%) | 96.1255 | 96.1255 |

Both matrices have identical sparsity because they represent the same document-term combinations. TF-IDF assigns different numerical weights to the nonzero terms based on their importance across the corpus.

### 2.2 Manual TF-IDF calculation

The following ticket was selected:

Original ticket:

"I was promised a refund but nothing has come back to my account, very disappointed!!!"

Preprocessed ticket:

`promis refund come account disappoint`

The selected term is `refund`.

- Total documents (N) = 900
- Documents containing refund (DF) = 129
- Occurrences of refund in the selected document = 1
- Total terms in the selected document = 5

Term Frequency:

TF = 1 / 5 = 0.2

Inverse Document Frequency:

IDF = log(900 / 129) = 1.942582

Manual TF-IDF:

TF-IDF = 0.2 × 1.942582 = 0.388516

### 2.3 Five highest-scoring terms

| Term | Manual TF-IDF score |
|---|---:|
| come | 0.716704 |
| promis | 0.562682 |
| account | 0.522548 |
| disappoint | 0.507943 |
| refund | 0.388516 |

The manual calculation follows the required term-frequency and inverse-document-frequency formulas implemented in `tfidf_manual()`.


## 3. Class Balance

The ticket dataset contains 900 records distributed equally across six categories.

| Category | Ticket count | Percentage |
|---|---:|---:|
| app_or_account | 150 | 16.67% |
| food_quality | 150 | 16.67% |
| late_delivery | 150 | 16.67% |
| payment_failure | 150 | 16.67% |
| refund_status | 150 | 16.67% |
| wrong_or_missing_item | 150 | 16.67% |
| **Total** | **900** | **100%** |

The dataset is perfectly balanced, with 150 tickets in each category. Therefore, macro-F1 is an appropriate evaluation metric because it gives equal importance to every category.

## 4. Sentence Embeddings and MLP Classification

### 4.1 Sentence Embeddings

- Pretrained model: all-MiniLM-L6-v2
- Total tickets: 900
- Embedding dimensions: 384
- Embedding shape: (900, 384)
- Original lightly cleaned ticket text was used instead of stemmed text.

### 4.2 MLP Architecture

The PyTorch MLP contains:
- Input layer: 384 features
- Hidden layer 1: 128 neurons with ReLU and Dropout (0.3)
- Hidden layer 2: 64 neurons with ReLU and Dropout (0.2)
- Output layer: 6 classes

Training configuration:
- Train-test split: 80:20
- Random state: 42
- Stratification: Yes
- Epochs: 150
- Loss function: CrossEntropyLoss
- Optimizer: AdamW
- Learning rate: 0.001
- Weight decay: 0.01

**Why these values:** the MLP has about 58,000 weights (384 x 128 + 128 x 64 + 64 x 6, plus biases) but only a few hundred training tickets, so it could easily memorise them. Dropout randomly switches off neurons during training, so the model cannot depend on any single embedding feature. The larger first layer gets the higher rate (0.3) and the smaller second layer a lower rate (0.2), so the second layer still keeps enough capacity. Weight decay 0.01 adds a small L2 penalty that keeps the weights small, which is a second guard against overfitting. These are standard starting values and were kept because the MLP gave the best test Macro-F1 with only 5 errors in 180 tickets.

### 4.3 MLP Evaluation Results

- Accuracy: 97.22%
- Macro-F1: 0.9722
- Correct predictions: 175/180
- Misclassifications: 5

### 4.4 Confusion Matrix

| Actual / Predicted | App | Food | Late | Payment | Refund | Wrong item |
|---|---:|---:|---:|---:|---:|---:|
| App | 29 | 0 | 0 | 1 | 0 | 0 |
| Food | 0 | 29 | 0 | 0 | 1 | 0 |
| Late | 1 | 0 | 29 | 0 | 0 | 0 |
| Payment | 0 | 0 | 0 | 30 | 0 | 0 |
| Refund | 1 | 0 | 0 | 0 | 28 | 1 |
| Wrong item | 0 | 0 | 0 | 0 | 0 | 30 |

### 4.5 MLP Per-Class Evaluation

The following classification report shows the performance of the sentence-embedding MLP across all six ticket categories.

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.94 | 0.97 | 0.95 | 30 |
| food_quality | 1.00 | 0.97 | 0.98 | 30 |
| late_delivery | 1.00 | 0.97 | 0.98 | 30 |
| payment_failure | 0.97 | 1.00 | 0.98 | 30 |
| refund_status | 0.97 | 0.93 | 0.95 | 30 |
| wrong_or_missing_item | 0.97 | 1.00 | 0.98 | 30 |
| **Macro average** | **0.97** | **0.97** | **0.97** | **180** |

### 4.6 MLP Training Loss Progression

The training loss decreased substantially over 150 epochs, indicating that the model learned useful patterns from the sentence embeddings.

| Epoch | Training loss |
|---:|---:|
| 10 | 1.7319 |
| 20 | 1.5797 |
| 30 | 1.2870 |
| 40 | 0.8880 |
| 50 | 0.5552 |
| 60 | 0.3491 |
| 70 | 0.2300 |
| 80 | 0.1602 |
| 90 | 0.1389 |
| 100 | 0.1207 |
| 110 | 0.0955 |
| 120 | 0.0829 |
| 130 | 0.0646 |
| 140 | 0.0516 |
| 150 | 0.0567 |

The final loss was 0.0567. The small increase between epochs 140 and 150 suggests minor training fluctuation.
### 4.7 TF-IDF Logistic Regression Per-Class Evaluation

The TF-IDF Logistic Regression model was evaluated on the same stratified test set of 180 tickets.

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.90 | 0.93 | 0.92 | 30 |
| food_quality | 1.00 | 0.93 | 0.97 | 30 |
| late_delivery | 0.94 | 0.97 | 0.95 | 30 |
| payment_failure | 0.94 | 1.00 | 0.97 | 30 |
| refund_status | 1.00 | 0.90 | 0.95 | 30 |
| wrong_or_missing_item | 0.94 | 0.97 | 0.95 | 30 |
| **Macro average** | **0.95** | **0.95** | **0.95** | **180** |

Overall accuracy was 95%, with a Macro-F1 score of 0.9500.

### 4.8 TF-IDF Confusion Matrix

| Actual / Predicted | App | Food | Late | Payment | Refund | Wrong item |
|---|---:|---:|---:|---:|---:|---:|
| App | 28 | 0 | 1 | 1 | 0 | 0 |
| Food | 1 | 28 | 0 | 0 | 0 | 1 |
| Late | 1 | 0 | 29 | 0 | 0 | 0 |
| Payment | 0 | 0 | 0 | 30 | 0 | 0 |
| Refund | 1 | 0 | 0 | 1 | 27 | 1 |
| Wrong item | 0 | 0 | 1 | 0 | 0 | 29 |


## 5. Model Comparison and Misclassification Analysis

### 5.1 Final Model Comparison

Both classifiers were evaluated on the same stratified test set of 180 tickets.

| Metric | TF-IDF + Logistic Regression | Sentence Embedding + MLP |
|---|---:|---:|
| Accuracy | 0.9500 | 0.9722 |
| Macro-F1 | 0.9500 | 0.9722 |
| Misclassified tickets | 9 | 5 |

The sentence-embedding MLP achieved a higher Macro-F1 score and fewer classification errors. Therefore, it was selected as the preferred classifier for subsequent care-routing tasks.

### 5.2 Misclassified Test Tickets

The following table contains ten distinct test tickets incorrectly classified by at least one model.

| Ticket ID | Ticket text | Actual category | TF-IDF prediction | MLP prediction | Possible cause |
|---|---|---|---|---|---|
| T0596 | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!! | refund_status | wrong_or_missing_item | wrong_or_missing_item | Multiple issues involving a refund and missing items. |
| T0547 | refund shows processed but I have not received it in my bank, also transaction declined error but balance reduced, thanks | refund_status | payment_failure | refund_status | Transaction-related words overlap with payment failure. |
| T0514 | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status | app_or_account | app_or_account | Refund and application crash appear together. |
| T0177 | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice | wrong_or_missing_item | late_delivery | wrong_or_missing_item | Missing coffee and delayed delivery appear together. |
| T0646 | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!! | food_quality | food_quality | refund_status | Refund-related words compete with food-quality details. |
| T0744 | FOUND A HAIR IN MY BUTTER NAAN, THIS IS UNHYGIENIC, ALSO THE APP CRASHES EVERY TIME I OPEN THE CART | food_quality | app_or_account | food_quality | Application crash appears alongside a food-quality complaint. |
| T0091 | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank | late_delivery | app_or_account | app_or_account | Delivery delay and application malfunction appear together. |
| T0836 | kyc verification is stuck and I cannot continue, also the delivery partner is taking forever and the tracker is stuck | app_or_account | late_delivery | app_or_account | KYC issue appears alongside delivery delay. |
| T0685 | the masala dosa was spilled everywhere and the packing was leaking, also the item I paid for is missing in the delivery order #ORD001101 | food_quality | wrong_or_missing_item | food_quality | Spillage, leaking packaging and missing-item language overlap. |
| T0756 | unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761 | app_or_account | payment_failure | payment_failure | Address update and wallet payment failure appear together. |

### 5.3 Error Analysis

The misclassified examples indicate that tickets containing multiple complaints are more difficult to classify into a single category.

Common sources of confusion include:
- Refund and payment-related vocabulary.
- Missing-item and delivery-delay complaints.
- Application problems combined with other service issues.
- Multiple complaints within one ticket.

These findings highlight the importance of handling multi-issue customer complaints carefully in automated support routing.

### 5.4 Final Classifier Selection

The Sentence Embedding + MLP model was selected for subsequent care-routing tasks because it achieved:

- Accuracy: 97.22%
- Macro-F1: 0.9722
- Only 5 misclassifications among 180 test tickets.

The selected model is saved as `models/ticket_mlp_v1.pt`.

### 5.5 Overfitting Check

| Model | Train Macro-F1 | Test Macro-F1 | Gap |
|---|---:|---:|---:|
| TF-IDF + Logistic Regression | 0.9680 | 0.9500 | 0.0180 |
| Sentence Embedding + MLP | 0.9986 | 0.9722 | 0.0264 |

Overfitting happens when a model memorises the training tickets instead of learning general patterns, so it scores much higher on the training data than on new, unseen tickets. The MLP training loss fell steadily to 0.0567 by epoch 150, and both models score only slightly lower on the test set than on the training set (gaps of 0.0180 and 0.0264), so the models fit the training data well with no strong sign of overfitting.

### 5.6 Model Selection on the Test Set

The final classifier was chosen by comparing both models on the same 180-ticket test set, without a separate validation set. This means the reported test score is slightly optimistic, because the test set was also used to make the selection decision.

### 5.7 Limitations

The synthetic tickets are generated from a small number of templates per category: only 673 of the 900 ticket texts are unique, and 105 of the 180 test tickets have an identical cleaned text in the training set. High test scores therefore partly reflect recognising repeated templates, and real customer tickets, which are more varied, would likely score lower.
