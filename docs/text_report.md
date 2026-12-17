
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
