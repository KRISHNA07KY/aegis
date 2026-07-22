# Changelog - AEGIS Sentinel

All notable changes to the AEGIS Sentinel platform architecture will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.3.0] - 2026-07-22

### Added
- **Dataset Integration & ETL Engine**: Created modular `etl/` package (`DatasetManager`, `FileLoader`, `DataCleaner`, `DataValidator`, `DataNormalizer`, `SchemaMapper`, `ImportService`, `ImportStatistics`).
- **Support for 11 Real Public Intelligence Datasets**:
  - `sms_spam` (UCI SMS Spam Collection) → `messages`
  - `nazario_phishing` (Nazario Phishing Corpus) → `emails`
  - `phishing_websites` (UCI Phishing Websites) → `urls`
  - `ieee_fraud` (IEEE-CIS Fraud Detection) → `transactions`
  - `creditcard_fraud` (ULB Credit Card Fraud) → `transactions`
  - `elliptic_bitcoin` (Elliptic Bitcoin Nodes & Edges) → `graph_entities`, `graph_relationships`
  - `cicids2017` (UNB CICIDS2017 Network Intrusion) → `network_traffic`
  - `indian_currency` (Indian Currency Note Images) → `currency_images`
  - `ncrb_crime` (NCRB India Crime Statistics) → `crime_locations`
  - `ogd_india` (Open Government Data Coordinates) → `crime_locations`
  - `fraud_handbook` (Fraud Detection Handbook) → `transactions`
- **Multi-Format File Loader**: Support for CSV, TSV, Excel (`.xlsx`), JSON, ARFF, TXT, and recursive image directory structures.
- **Database Schema Migration `v0.3.0_dataset_integration`**: Added normalized intelligence tables (`messages`, `emails`, `urls`, `transactions`, `accounts`, `devices`, `ip_addresses`, `graph_entities`, `graph_relationships`, `crime_locations`, `currency_images`, `network_traffic`, `dataset_metadata`, `dataset_import_logs`).
- **Asynchronous Background Processing**: Ingestion pipeline powered by PySide6 `QRunnable` and `QThreadPool` to prevent UI blocking.
- **Dataset Manager UI**: Created `DatasetManagerPage` with dataset catalogue, file browser, live database table record counts, and import history audit tab.
- **Sample Dataset Generator**: Created `utils/generate_sample_datasets.py` populating `sample_data/datasets/` with 11 realistic sample dataset files.
- **ETL Test Suite**: Added 14 new tests in `tests/test_etl.py` (29 total passing tests across full suite).
- **Documentation**: Created `DATASETS.md`, `DATABASE_SCHEMA.md`, and `PHASE_2_REPORT.md`.

---

## [0.2.0] - 2026-07-22

### Added
- **Enterprise Authentication System**: Implemented `AuthService` using SHA-256 with 16-byte salt, failed attempt memory lockout (5 attempts), login history logging, and audit trail integration.
- **Session Management Subsystem**: Created `SessionService` providing UUID active session tracking, login/logout timestamps, and singleton session state.
- **Role-Based Access Control (RBAC)**: Implemented `PermissionService` supporting 4 standard roles (`Administrator`, `Investigator`, `Analyst`, `Viewer`) with dynamic navigation filtering in `Sidebar`.
- **User Administration Console**: Added `UserManagementPage` accessible exclusively to Administrators with account filtering, user creation (`UserDialog`), account editing, status deactivation, and password resets (`ResetPasswordDialog`).
- **PySide6 Dark Login Window**: Built `LoginWindow` featuring brand assets, password visibility toggle (`👁️`), error feedback labels, and session initiation.
- **Top-Right Profile Panel**: Added profile widget in `MainWindow` toolbar displaying logged-in user details, role pill badge, login timestamp, and `Logout` action.
- **Database Migration `v0.2.0_authentication`**: Expanded SQLite schema with `roles`, `permissions`, `role_permissions`, `users`, `user_sessions`, and `login_history` tables. Seeded default roles and default `admin` account (`admin` / `Admin@123`).
- **Automated Test Suite**: Added `tests/test_auth.py` covering password hashing, credential verification, session creation, user CRUD, and RBAC permission matrices (15 tests total).

---

## [0.1.0] - 2026-07-22

### Added
- **Initial Core Architecture**: Established Pure Native Python 3.12+ and PySide6 foundation shell.
- **Project Structure**: Initialized complete enterprise folder hierarchy.
- **Dark SOC Theme System**: Implemented `ThemeColors` and custom QSS stylesheet.
- **SQLite Database Engine**: Thread-safe connection pool with WAL mode and initial schema.
- **Enterprise Logging Infrastructure**: Multi-handler setup supporting stdout console logging and daily rotating file logs.
