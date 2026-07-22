# AEGIS Sentinel
### AI-Powered Fraud Network Intelligence & Public Safety Command Platform

[![Python Version](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://www.python.org/)
[![GUI Stack](https://img.shields.io/badge/GUI-PySide6%20Qt-007ACC.svg)](https://www.qt.io/)
[![Database](https://img.shields.io/badge/Database-SQLite3-003B57.svg)](https://www.sqlite.org/)
[![Security](https://img.shields.io/badge/Auth-Salted%20SHA--256-green.svg)]()
[![License](https://img.shields.io/badge/License-Proprietary-red.svg)]()

---

## 🛡️ Project Overview

**AEGIS Sentinel** is an enterprise-grade desktop cyber intelligence platform designed for public safety agencies, financial fraud investigators, and law enforcement command centers. It unifies financial transaction tracing, graph network analysis, document forgery detection, and AI threat synthesis into a high-security native desktop command interface.

---

## 🔐 Phase 1 Authentication & RBAC Architecture

AEGIS Sentinel implements a native, enterprise-grade authentication and user administration subsystem:

```
[ Application Bootstrapper ]
             │
             ▼
[ PySide6 Dark LoginWindow ] ──(Credentials Input)──► [ AuthService (Salted SHA-256) ]
             │                                                  │
       (Login Success)                                   (Audited Logins)
             │                                                  │
             ▼                                                  ▼
[ SessionService (UUID) ] ───────────► [ MainWindow & Profile Header Panel ]
                                                        │
                                                        ▼
                                       [ PermissionService (RBAC Filtering) ]
                                                        │
                              ┌─────────────────────────┴─────────────────────────┐
                              ▼                                                   ▼
                [ Allowed Navigation Views ]                         [ Restricted Views Hidden ]
                (e.g., Complaints, Investigations)                  (e.g., User Admin for Non-Admin)
```

### Authentication & Hashing Engine
- **Password Security**: Passwords are saved as SHA-256 hashes generated with a 16-byte random salt (`AuthService`). No plain text passwords are stored in the database.
- **Login Attempt Lockout**: Temporarily locks account authentication after 5 consecutive failed attempts.
- **Active Session Tracking**: UUID-based sessions stored in `user_sessions` with automatic logout handling.

### Role-Based Access Control (RBAC) Matrix
- 🛡️ **Administrator**: Access to all views including User Administration and System Audit.
- 🔍 **Investigator**: Access to Executive Dashboard, Complaints Registry, Investigations, Fraud Network, and Reports.
- 📊 **Analyst**: Access to Executive Dashboard, Fraud Network (Threat Analysis), and Reports.
- 👁️ **Viewer**: Read-only access to Executive Dashboard and Reports.

---

## 🗄️ Database Tables (`aegis_sentinel.db`)

- `application_info`: Core application metadata.
- `settings`: System configurations and preferences.
- `audit_system`: System audit logging for security compliance.
- `schema_migrations`: Versioned migration history (`v0.1.0_foundation`, `v0.2.0_authentication`, `v0.3.0_dataset_integration`).
- `roles`, `permissions`, `role_permissions`: System roles and RBAC mappings.
- `users`: User account directory, salted password hashes, role, and status.
- `user_sessions`, `login_history`: Session state and login audit records.
- `dataset_metadata`, `dataset_import_logs`: ETL dataset metadata registry and execution history.
- `messages`, `emails`, `urls`, `transactions`, `accounts`, `devices`, `ip_addresses`, `graph_entities`, `graph_relationships`, `crime_locations`, `currency_images`, `network_traffic`: Unified intelligence tables storing normalized public dataset records.

---

## ⚡ Phase 2 Dataset Integration & ETL Architecture

AEGIS Sentinel includes an enterprise dataset engineering engine (`etl/` package) supporting **11 real public intelligence datasets**:

```
[ Dataset Catalogue File Selection ] ──► [ FileLoader (Multi-format) ]
                                                   │
                                                   ▼
[ SchemaMapper (Batch Insertion) ] ◄── [ Normalizer ] ◄── [ Cleaner & Validator ]
               │
               ▼
[ SQLite Unified Intelligence DB ] ◄── [ ImportStatistics & Audit Logging ]
```

- **Supported Datasets**: `sms_spam`, `nazario_phishing`, `phishing_websites`, `ieee_fraud`, `creditcard_fraud`, `elliptic_bitcoin`, `cicids2017`, `indian_currency`, `ncrb_crime`, `ogd_india`, `fraud_handbook`.
- **Non-Blocking Background Imports**: Asynchronous QRunnable worker threads.
- **Detailed Documentation**: See [DATASETS.md](DATASETS.md) and [DATABASE_SCHEMA.md](DATABASE_SCHEMA.md).

---

## 📁 Directory Structure

```text
AEGIS-Sentinel/
├── main.py                   # Main Bootstrapper & AppController Flow
├── config/                   # Central Configuration & Styling
├── database/                 # SQLite Engine & Versioned Migrations (v0.1.0, v0.2.0, v0.3.0)
├── etl/                      # Dataset Integration & ETL Engine
│   ├── dataset_manager.py    # Registry for 11 Public Datasets & Auto-Detector
│   ├── csv_loader.py         # Universal File Loader (CSV, TSV, Excel, JSON, ARFF, Images)
│   ├── validator.py          # Structural Data Validation Engine
│   ├── cleaner.py            # Deduplication & Label Normalization Engine
│   ├── normalizer.py         # Unified Schema Mapper
│   ├── schema_mapper.py      # Parameterized Batch Database Inserter
│   ├── statistics.py         # Table Row Counts & Audit Logging
│   └── import_service.py     # Asynchronous Background Ingestion Service
├── sample_data/
│   └── datasets/             # Sample datasets for all 11 public dataset schemas
├── services/                 # Business Subsystems (Auth, Session, User, Permissions)
├── ui/                       # PySide6 Desktop Shell
│   ├── main_window.py        # Command Shell Main Window & Profile Toolbar Panel
│   ├── sidebar.py            # Navigation Sidebar with RBAC Filtering
│   └── pages/
│       ├── dataset_manager_page.py # Dataset Integration & ETL Management Console
│       └── ...
├── utils/
│   └── generate_sample_datasets.py # Sample Dataset Generator
├── tests/                    # PyTest Suite (`test_auth.py`, `test_database.py`, `test_etl.py`, `test_ui_headless.py`)
├── DATASETS.md               # 11 Public Datasets Specification
├── DATABASE_SCHEMA.md        # SQLite Database Schema Reference
├── PHASE_2_REPORT.md         # Phase 2 Completion Report
├── README.md                 # System Overview & Usage Guide
└── requirements.txt          # Locked Dependencies List
```

---

## 🚀 How to Run & Default Credentials

### Default Administrator Account
- **Username**: `admin`
- **Password**: `Admin@123`

### Launch Steps
1. Navigate to the project directory:
   ```bash
   cd AEGIS-Sentinel
   ```
2. Generate Sample Datasets (Optional):
   ```bash
   py -3 utils/generate_sample_datasets.py
   ```
3. Launch AEGIS Sentinel:
   ```bash
   py -3 main.py
   ```
4. Run Automated Unit Test Suite:
   ```bash
   py -3 -m pytest tests/ -v
   ```

---

## 🎥 Demonstration Flow

1. Launch application -> **Login Window** appears.
2. Login as `admin` / `Admin@123` -> **Executive Dashboard** loads.
3. Click **Dataset Integration & ETL** in the left navigation sidebar.
4. Select `SMS Spam Collection Dataset (UCI)` from the catalogue on the left.
5. Click **📂 Browse File** -> Select `sample_data/datasets/sms_spam.csv`.
6. Click **⚡ Import Dataset** -> Progress bar fills in real-time as background QThread worker cleans, normalises, and inserts records.
7. Switch to **📊 Database Statistics** tab -> Verify record counts stored in `messages` table.
8. Switch to **🕘 Import History** tab -> Review exact execution timestamps, duration, and row metrics.
