
# Ticket Text Classification Report

## 1.Text Cleaning and Preprocessing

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

## 5. Sentence Embeddings and MLP Classification

### 5.1 Sentence Embeddings

- Pretrained model: all-MiniLM-L6-v2
- Total tickets: 900
- Embedding dimensions: 384
- Embedding shape: (900, 384)
- Original lightly cleaned ticket text was used instead of stemmed text.

### 5.2 MLP Architecture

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

### 5.3 MLP Evaluation Results

- Training samples: 720
- Testing samples: 180
- Accuracy: 98.89%
- Macro-F1: 0.9889

### 5.4 Confusion Matrix

| Actual / Predicted | App | Food | Late | Payment | Refund | Wrong item |
|---|---:|---:|---:|---:|---:|---:|
| App | 29 | 0 | 0 | 1 | 0 | 0 |
| Food | 0 | 29 | 0 | 0 | 1 | 0 |
| Late | 0 | 0 | 30 | 0 | 0 | 0 |
| Payment | 0 | 0 | 0 | 30 | 0 | 0 |
| Refund | 0 | 0 | 0 | 0 | 30 | 0 |
| Wrong item | 0 | 0 | 0 | 0 | 0 | 30 |

### 5.5 Model Comparison

The TF-IDF Logistic Regression model achieved a Macro-F1 score of 0.95, while the sentence-embedding MLP achieved 0.9889.

The MLP performed better on the same stratified test split. It is the provisional preferred classifier for subsequent care-routing tasks.



## 6. Model Comparison and Misclassification Analysis

### 6.1 Final Model Comparison

Both classifiers were evaluated on the same stratified test set of 180 tickets.

| Metric | TF-IDF + Logistic Regression | Sentence Embedding + MLP |
|---|---:|---:|
| Accuracy | 0.9500 | 0.9722 |
| Macro-F1 | 0.9500 | 0.9722 |
| Misclassified tickets | 9 | 5 |

The sentence-embedding MLP achieved a higher Macro-F1 score and fewer classification errors. Therefore, it was selected as the preferred classifier for subsequent care-routing tasks.

### 6.2 Misclassified Test Tickets

The following table contains ten distinct test tickets incorrectly classified by at least one model.

| Ticket ID | Actual category | TF-IDF prediction | MLP prediction | Possible cause |
|---|---|---|---|---|
| T0596 | refund_status | wrong_or_missing_item | wrong_or_missing_item | Multiple issues involving a refund and missing items. |
| T0547 | refund_status | payment_failure | refund_status | Transaction-related words overlap with payment failure. |
| T0514 | refund_status | app_or_account | app_or_account | Refund and application crash appear together. |
| T0177 | wrong_or_missing_item | late_delivery | wrong_or_missing_item | Missing coffee and delayed delivery appear together. |
| T0646 | food_quality | food_quality | refund_status | Refund-related words compete with food-quality details. |
| T0744 | food_quality | app_or_account | food_quality | Application crash appears alongside a food-quality complaint. |
| T0091 | late_delivery | app_or_account | app_or_account | Delivery delay and application malfunction appear together. |
| T0836 | app_or_account | late_delivery | app_or_account | KYC issue appears alongside delivery delay. |
| T0685 | food_quality | wrong_or_missing_item | food_quality | Spillage, leaking packaging and missing-item language overlap. |
| T0756 | app_or_account | payment_failure | payment_failure | Address update and wallet payment failure appear together. |

### 6.3 Error Analysis

The misclassified examples indicate that tickets containing multiple complaints are more difficult to classify into a single category.

Common sources of confusion include:
- Refund and payment-related vocabulary.
- Missing-item and delivery-delay complaints.
- Application problems combined with other service issues.
- Multiple complaints within one ticket.

These findings highlight the importance of handling multi-issue customer complaints carefully in automated support routing.

### 6.4 Final Classifier Selection

The Sentence Embedding + MLP model was selected for subsequent care-routing tasks because it achieved:

- Accuracy: 97.22%
- Macro-F1: 0.9722
- Only 5 misclassifications among 180 test tickets.

The selected model is saved as `models/ticket_mlp_v1.pt`.

