# AEGIS Sentinel — Unified Database Schema Documentation

This document describes the complete SQLite database schema for **AEGIS Sentinel** (v0.3.0).
The schema is managed by `database/migrations.py` and `database/phase2_migration.py` using automated schema version tracking (`schema_migrations`).

---

## 1. System & Security Tables

### `schema_migrations`
Tracks migration execution history.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `version` TEXT UNIQUE NOT NULL — Migration version tag (e.g. `v0.1.0_foundation`, `v0.2.0_authentication`, `v0.3.0_dataset_integration`)
- `description` TEXT NOT NULL — Migration summary
- `applied_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `roles`
System access roles.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `role_name` TEXT UNIQUE NOT NULL — `Administrator`, `Investigator`, `Analyst`, `Viewer`
- `description` TEXT NOT NULL

### `permissions`
Module access rights.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `permission_name` TEXT UNIQUE NOT NULL — e.g. `module:dashboard`, `module:dataset_manager`
- `description` TEXT NOT NULL

### `role_permissions`
Role-Permission junction table.
- `role_id` INTEGER NOT NULL (FK `roles.id`)
- `permission_id` INTEGER NOT NULL (FK `permissions.id`)

### `users`
Authenticated user platform accounts.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `username` TEXT UNIQUE NOT NULL
- `full_name` TEXT NOT NULL
- `email` TEXT UNIQUE NOT NULL
- `password_hash` TEXT NOT NULL (SHA-256 with salt)
- `salt` TEXT NOT NULL
- `role_id` INTEGER NOT NULL (FK `roles.id`)
- `status` TEXT DEFAULT `'ACTIVE'` (`ACTIVE`, `INACTIVE`, `LOCKED`)
- `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP
- `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `user_sessions`
Active session tokens.
- `session_id` TEXT PRIMARY KEY (UUID v4)
- `user_id` INTEGER NOT NULL (FK `users.id`)
- `login_time` DATETIME DEFAULT CURRENT_TIMESTAMP
- `logout_time` DATETIME
- `status` TEXT DEFAULT `'ACTIVE'`

### `login_history`
Login audit log.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `user_id` INTEGER NOT NULL
- `login_time` DATETIME DEFAULT CURRENT_TIMESTAMP
- `logout_time` DATETIME
- `ip_address` TEXT DEFAULT `'127.0.0.1'`
- `status` TEXT NOT NULL (`SUCCESS`, `FAILED_LOCKOUT`, `LOGOUT`)

---

## 2. Dataset Management & ETL Audit Tables

### `dataset_metadata`
Registry of imported datasets and record metrics.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT UNIQUE NOT NULL — Key matching dataset definition (e.g. `sms_spam`)
- `dataset_name` TEXT NOT NULL — Human-readable name
- `source` TEXT NOT NULL — Source URL / authority
- `license` TEXT NOT NULL — License
- `description` TEXT NOT NULL
- `file_path` TEXT — Source file path
- `file_size_bytes` INTEGER DEFAULT 0
- `total_records` INTEGER DEFAULT 0 — Total input rows
- `imported_records` INTEGER DEFAULT 0 — Successfully inserted rows
- `rejected_records` INTEGER DEFAULT 0 — Failed rows
- `duplicate_records` INTEGER DEFAULT 0 — Cleaned duplicates
- `status` TEXT DEFAULT `'PENDING'` (`COMPLETED`, `FAILED`, `DELETED`)
- `imported_at` DATETIME
- `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `dataset_import_logs`
Chronological execution event trail for dataset imports.
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `operation` TEXT NOT NULL — `IMPORT_START`, `IMPORT_COMPLETE`, `IMPORT_FAIL`
- `status` TEXT NOT NULL — `RUNNING`, `SUCCESS`, `FAILED`
- `message` TEXT NOT NULL
- `records_processed` INTEGER DEFAULT 0
- `records_rejected` INTEGER DEFAULT 0
- `duration_seconds` REAL DEFAULT 0.0
- `performed_by` TEXT DEFAULT `'system'`
- `timestamp` DATETIME DEFAULT CURRENT_TIMESTAMP

---

## 3. Normalized Intelligence Tables

### `messages`
SMS and instant messaging communications intelligence (from `sms_spam`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `label` TEXT — Original raw label (`spam`/`ham`)
- `label_normalized` TEXT — Normalized label (`SPAM`/`HAM`)
- `content` TEXT NOT NULL — Message text
- `content_length` INTEGER DEFAULT 0
- `source_type` TEXT DEFAULT `'SMS'`
- `language` TEXT DEFAULT `'en'`
- `channel` TEXT DEFAULT `'SMS'`
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `emails`
Phishing and email communications intelligence (from `nazario_phishing`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `label` TEXT
- `label_normalized` TEXT
- `subject` TEXT
- `sender` TEXT
- `recipient` TEXT
- `body` TEXT
- `is_phishing` INTEGER DEFAULT 0
- `has_attachments` INTEGER DEFAULT 0
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `urls`
Phishing URL and security features intelligence (from `phishing_websites`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `url` TEXT NOT NULL
- `label` TEXT
- `label_normalized` TEXT (`PHISHING`, `LEGITIMATE`, `SUSPICIOUS`)
- `is_phishing` INTEGER DEFAULT 0
- `domain` TEXT
- `url_length` INTEGER DEFAULT 0
- `has_ip` INTEGER DEFAULT 0
- `has_https` INTEGER DEFAULT 0
- `has_at_symbol` INTEGER DEFAULT 0
- `nb_subdomains` INTEGER DEFAULT 0
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `transactions`
Financial transaction records (from `ieee_fraud`, `creditcard_fraud`, `fraud_handbook`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `transaction_ref` TEXT
- `amount` REAL
- `currency` TEXT DEFAULT `'USD'`
- `transaction_type` TEXT
- `is_fraud` INTEGER DEFAULT 0
- `label_normalized` TEXT (`FRAUD`, `LEGITIMATE`)
- `sender_account` TEXT
- `receiver_account` TEXT
- `device_id` TEXT
- `ip_address` TEXT
- `timestamp_raw` TEXT
- `step_index` INTEGER
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `graph_entities`
Network nodes for blockchain & entity graphs (from `elliptic_bitcoin`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `entity_ref` TEXT NOT NULL — Bitcoin transaction or account ID
- `entity_type` TEXT DEFAULT `'NODE'`
- `label` TEXT — Raw class (`1`, `2`, `unknown`)
- `label_normalized` TEXT (`ILLICIT`, `LICIT`, `UNKNOWN`)
- `time_step` INTEGER
- `feature_count` INTEGER DEFAULT 0
- `metadata_json` TEXT
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `graph_relationships`
Network edges for transaction flows (from `elliptic_bitcoin` edge list).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `source_entity_ref` TEXT NOT NULL
- `target_entity_ref` TEXT NOT NULL
- `relationship_type` TEXT DEFAULT `'EDGE'`
- `weight` REAL DEFAULT 1.0
- `time_step` INTEGER
- `metadata_json` TEXT
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `network_traffic`
Intrusion detection network flow records (from `cicids2017`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `flow_id` TEXT
- `source_ip` TEXT
- `dest_ip` TEXT
- `source_port` INTEGER
- `dest_port` INTEGER
- `protocol` TEXT
- `label` TEXT
- `label_normalized` TEXT
- `flow_duration` REAL
- `total_fwd_packets` INTEGER DEFAULT 0
- `total_bwd_packets` INTEGER DEFAULT 0
- `flow_bytes_per_sec` REAL
- `attack_category` TEXT
- `timestamp_raw` TEXT
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `crime_locations`
District crime stats and coordinates (from `ncrb_crime`, `ogd_india`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `country` TEXT DEFAULT `'India'`
- `state` TEXT
- `district` TEXT
- `city` TEXT
- `crime_type` TEXT
- `crime_category` TEXT
- `year` INTEGER
- `total_cases` INTEGER DEFAULT 0
- `total_arrests` INTEGER DEFAULT 0
- `total_convictions` INTEGER DEFAULT 0
- `latitude` REAL
- `longitude` REAL
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP

### `currency_images`
Banknote image metadata (from `indian_currency`).
- `id` INTEGER PRIMARY KEY AUTOINCREMENT
- `dataset_key` TEXT NOT NULL
- `original_id` TEXT
- `file_path` TEXT NOT NULL
- `file_name` TEXT NOT NULL
- `denomination` TEXT — `100`, `500`, `2000`, etc.
- `currency` TEXT DEFAULT `'INR'`
- `label` TEXT
- `label_normalized` TEXT (`GENUINE`, `COUNTERFEIT`)
- `is_genuine` INTEGER DEFAULT 1
- `image_width` INTEGER DEFAULT 0
- `image_height` INTEGER DEFAULT 0
- `file_size_bytes` INTEGER DEFAULT 0
- `imported_at` DATETIME DEFAULT CURRENT_TIMESTAMP
