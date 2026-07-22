# AEGIS Sentinel — Supported Public Datasets Catalogue

This document defines the 11 real public intelligence datasets integrated into **AEGIS Sentinel** during **Phase 2 (Dataset Integration & ETL System)**. Each dataset is mapped to a normalized SQLite table in the central intelligence database.

---

## Datasets Overview

| # | Dataset Key | Dataset Name | Source | Target Table | Primary Format |
|---|---|---|---|---|---|
| 1 | `sms_spam` | SMS Spam Collection Dataset | UCI Machine Learning Repository | `messages` | CSV / TSV / TXT |
| 2 | `nazario_phishing` | Nazario Phishing Email Corpus | Jose Nazario Corpus | `emails` | CSV / TSV / EML |
| 3 | `phishing_websites` | Phishing Websites Dataset | UCI Machine Learning Repository | `urls` | CSV / ARFF |
| 4 | `ieee_fraud` | IEEE-CIS Fraud Detection Dataset | Kaggle / IEEE Computational Intelligence | `transactions` | CSV |
| 5 | `creditcard_fraud` | Credit Card Fraud Detection | Kaggle / ULB Machine Learning Group | `transactions` | CSV |
| 6 | `elliptic_bitcoin` | Elliptic Bitcoin Dataset | Elliptic / Kaggle | `graph_entities`, `graph_relationships` | CSV |
| 7 | `cicids2017` | Network Intrusion Detection Dataset | Canadian Institute for Cybersecurity (UNB) | `network_traffic` | CSV |
| 8 | `indian_currency` | Indian Currency Note Images | Kaggle / Research Repository | `currency_images` | JPG / PNG / Directory Tree |
| 9 | `ncrb_crime` | Crime in India Statistics | National Crime Records Bureau (NCRB) | `crime_locations` | CSV / XLSX |
| 10 | `ogd_india` | Open Government Data India | Open Government Data Platform (data.gov.in) | `crime_locations` | CSV / JSON |
| 11 | `fraud_handbook` | Fraud Detection Handbook | Fraud Detection Handbook (MIT) | `transactions` | CSV / PKL |

---

## Detailed Dataset Specifications

### 1. SMS Spam Collection Dataset (`sms_spam`)
- **Source**: [UCI Machine Learning Repository](https://archive.ics.uci.edu/ml/datasets/SMS+Spam+Collection)
- **License**: Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Description**: 5,574 SMS tagged messages (4,827 legitimate ham and 747 spam).
- **Target Table**: `messages`
- **Required Columns**: `v1` (label), `v2` (content text)
- **Cleaning Transformations**:
  1. Strip leading/trailing whitespace from string fields.
  2. Normalize label to `SPAM` / `HAM` uppercase.
  3. Remove exact duplicate SMS messages.
  4. Compute `content_length` from character count.
- **Phase Usage**: Phase 3 AI NLP spam & phishing classifier training.

### 2. Nazario Phishing Corpus (`nazario_phishing`)
- **Source**: [Jose Nazario Phishing Corpus](https://monkey.org/~jose/phishing/)
- **License**: Public Research Use
- **Description**: Real-world phishing emails with headers, subjects, and HTML/text bodies.
- **Target Table**: `emails`
- **Required Columns**: `body`
- **Optional Columns**: `subject`, `sender`, `recipient`, `label`
- **Cleaning Transformations**:
  1. Strip HTML tags from body text.
  2. Set `is_phishing = 1` for all corpus records.
  3. Normalize subject line whitespace.
- **Phase Usage**: Phase 3 AI phishing email classifier & spear-phishing detector.

### 3. Phishing Websites Dataset (`phishing_websites`)
- **Source**: [UCI Machine Learning Repository](https://archive.ics.uci.edu/ml/datasets/Phishing+Websites)
- **License**: CC BY 4.0
- **Description**: 11,055 website instances evaluated on 30 features (IP address usage, URL length, HTTPS tokens, subdomains).
- **Target Table**: `urls`
- **Required Columns**: `Result` (`1` = phishing, `-1` = legitimate, `0` = suspicious)
- **Cleaning Transformations**:
  1. Map `Result` integer to normalized label (`PHISHING`, `LEGITIMATE`, `SUSPICIOUS`).
  2. Extract URL feature indicators (`has_ip`, `has_https`, `nb_subdomains`).
- **Phase Usage**: Phase 3 AI URL security scoring model.

### 4. IEEE-CIS Fraud Detection Dataset (`ieee_fraud`)
- **Source**: [Kaggle / IEEE CIS](https://www.kaggle.com/c/ieee-fraud-detection)
- **License**: Kaggle Competition License
- **Description**: 590,540 online transactions with identity attributes and V-code behavioral features.
- **Target Table**: `transactions`
- **Required Columns**: `TransactionID`, `isFraud`, `TransactionAmt`
- **Cleaning Transformations**:
  1. Validate `TransactionAmt >= 0`.
  2. Map `isFraud` (0/1) to `label_normalized` (`FRAUD` / `LEGITIMATE`).
- **Phase Usage**: Phase 5 financial fraud detection model training.

### 5. Credit Card Fraud Detection (`creditcard_fraud`)
- **Source**: [Kaggle / ULB](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
- **License**: Open Data Commons Database License (DbCL v1.0)
- **Description**: 284,807 credit card transactions made by European cardholders in September 2013 (492 frauds).
- **Target Table**: `transactions`
- **Required Columns**: `Time`, `Amount`, `Class`
- **Cleaning Transformations**:
  1. Map `Class` (0/1) to `is_fraud` integer and `label_normalized`.
  2. Deduplicate exact duplicate transactions.
- **Phase Usage**: Phase 5 credit card anomaly detection.

### 6. Elliptic Bitcoin Dataset (`elliptic_bitcoin`)
- **Source**: [Kaggle / Elliptic](https://www.kaggle.com/datasets/ellipticco/elliptic-data-set)
- **License**: CC BY 4.0
- **Description**: 203,769 Bitcoin transaction nodes and 234,355 directed payment edges labeled as licit, illicit, or unknown.
- **Target Tables**: `graph_entities` (nodes), `graph_relationships` (edges)
- **Required Columns**: `txId` (nodes), `txId1`, `txId2` (edges)
- **Cleaning Transformations**:
  1. Map `class` `1` → `ILLICIT`, `2` → `LICIT`, `unknown` → `UNKNOWN`.
  2. Map node feature count.
- **Phase Usage**: Phase 4 network graph intelligence & blockchain money laundering detection.

### 7. CICIDS2017 Intrusion Detection (`cicids2017`)
- **Source**: [Canadian Institute for Cybersecurity](https://www.unb.ca/cic/datasets/ids-2017.html)
- **License**: Public Academic Research Use
- **Description**: Network traffic flows capturing benign activity and 15 cyberattack vectors (DoL, Slowloris, Brute Force, Web Attacks).
- **Target Table**: `network_traffic`
- **Required Columns**: `Label`
- **Cleaning Transformations**:
  1. Strip whitespace from column headers (e.g. `Flow Bytes/s`).
  2. Map `BENIGN` vs. specific attack category uppercase strings.
- **Phase Usage**: Phase 4 network traffic anomaly detection.

### 8. Indian Currency Note Dataset (`indian_currency`)
- **Source**: [Kaggle / Vishesh1412](https://www.kaggle.com/datasets/vishesh1412/indian-currency-note-images)
- **License**: Public Research Use
- **Description**: Image dataset of ₹10, ₹20, ₹50, ₹100, ₹200, ₹500, ₹2000 genuine and counterfeit notes.
- **Target Table**: `currency_images`
- **Required Inputs**: Directory tree containing `.jpg`, `.png`, `.bmp` files.
- **Cleaning Transformations**:
  1. Recursively scan directory structure.
  2. Parse denomination and `GENUINE` / `COUNTERFEIT` label from path elements.
  3. Validate file accessibility and size.
- **Phase Usage**: Phase 6 OpenCV document & counterfeit currency forensics.

### 9. NCRB Crime Statistics India (`ncrb_crime`)
- **Source**: [National Crime Records Bureau](https://ncrb.gov.in/crime-in-india-statistics)
- **License**: Government Open Data License India v1.0
- **Description**: Official district-level annual cybercrime and financial crime statistics across Indian states.
- **Target Table**: `crime_locations`
- **Required Columns**: `State/UT`
- **Optional Columns**: `District`, `Year`, `Crime Head`, `Cases Registered`, `Persons Arrested`
- **Cleaning Transformations**:
  1. Normalize state/district strings to Title Case.
  2. Fill missing numeric counts with `0`.
- **Phase Usage**: Phase 7 GeoCrime spatial heatmap & territorial risk modeling.

### 10. Open Government Data India Coordinates (`ogd_india`)
- **Source**: [Open Government Data Platform](https://data.gov.in/)
- **License**: NDSAP (National Data Sharing and Accessibility Policy)
- **Description**: State and district centroid geospatial coordinates (Latitude, Longitude).
- **Target Table**: `crime_locations`
- **Required Columns**: `State`
- **Cleaning Transformations**:
  1. Normalize state names to Title Case.
  2. Validate latitude in `[-90, 90]` and longitude in `[-180, 180]`.
- **Phase Usage**: Phase 7 GeoCrime territorial coordinate mapping.

### 11. Fraud Detection Handbook Dataset (`fraud_handbook`)
- **Source**: [Fraud Detection Handbook (MIT)](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook)
- **License**: MIT License
- **Description**: Benchmark financial transaction dataset simulating credit card purchase activity.
- **Target Table**: `transactions`
- **Required Columns**: `TRANSACTION_ID`, `TX_FRAUD`, `TX_AMOUNT`
- **Cleaning Transformations**:
  1. Convert `TX_DATETIME` strings to ISO format.
  2. Map `CUSTOMER_ID` → `sender_account`, `TERMINAL_ID` → `receiver_account`.
- **Phase Usage**: Phase 5 financial fraud detection benchmark tests.
