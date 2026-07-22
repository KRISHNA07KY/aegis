"""AEGIS Sentinel - Phase 2 Database Migration

Extends the SQLite schema with normalized ETL intelligence tables for
messages, emails, URLs, transactions, accounts, devices, crime locations,
currency images, graph entities/relationships, and full dataset metadata tracking.
"""

PHASE_2_MIGRATION_SQL = """
-- ─────────────────────────────────────────────────────────────
-- DATASET REGISTRY TABLES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS dataset_metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT UNIQUE NOT NULL,
    dataset_name TEXT NOT NULL,
    source TEXT NOT NULL,
    license TEXT NOT NULL,
    description TEXT NOT NULL,
    file_path TEXT,
    file_size_bytes INTEGER DEFAULT 0,
    total_records INTEGER DEFAULT 0,
    imported_records INTEGER DEFAULT 0,
    rejected_records INTEGER DEFAULT 0,
    duplicate_records INTEGER DEFAULT 0,
    status TEXT DEFAULT 'PENDING',
    imported_at DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS dataset_import_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    operation TEXT NOT NULL,
    status TEXT NOT NULL,
    message TEXT NOT NULL,
    records_processed INTEGER DEFAULT 0,
    records_rejected INTEGER DEFAULT 0,
    duration_seconds REAL DEFAULT 0.0,
    performed_by TEXT DEFAULT 'system',
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- COMMUNICATIONS INTELLIGENCE TABLES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    label TEXT,
    label_normalized TEXT,
    content TEXT NOT NULL,
    content_length INTEGER DEFAULT 0,
    source_type TEXT DEFAULT 'SMS',
    language TEXT DEFAULT 'en',
    channel TEXT DEFAULT 'SMS',
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    label TEXT,
    label_normalized TEXT,
    subject TEXT,
    sender TEXT,
    recipient TEXT,
    body TEXT,
    is_phishing INTEGER DEFAULT 0,
    has_attachments INTEGER DEFAULT 0,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS urls (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    url TEXT NOT NULL,
    label TEXT,
    label_normalized TEXT,
    is_phishing INTEGER DEFAULT 0,
    domain TEXT,
    url_length INTEGER DEFAULT 0,
    has_ip INTEGER DEFAULT 0,
    has_https INTEGER DEFAULT 0,
    has_at_symbol INTEGER DEFAULT 0,
    nb_dots INTEGER DEFAULT 0,
    nb_subdomains INTEGER DEFAULT 0,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- FINANCIAL INTELLIGENCE TABLES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    transaction_ref TEXT,
    amount REAL,
    currency TEXT DEFAULT 'USD',
    transaction_type TEXT,
    is_fraud INTEGER DEFAULT 0,
    label_normalized TEXT,
    sender_account TEXT,
    receiver_account TEXT,
    device_id TEXT,
    ip_address TEXT,
    timestamp_raw TEXT,
    transaction_date TEXT,
    transaction_time TEXT,
    step_index INTEGER,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    account_ref TEXT,
    account_type TEXT,
    account_name TEXT,
    old_balance REAL,
    new_balance REAL,
    is_flagged INTEGER DEFAULT 0,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS devices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    device_ref TEXT,
    device_type TEXT,
    browser TEXT,
    operating_system TEXT,
    resolution TEXT,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS ip_addresses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    ip_address TEXT NOT NULL,
    country TEXT,
    city TEXT,
    is_proxy INTEGER DEFAULT 0,
    is_vpn INTEGER DEFAULT 0,
    risk_score REAL DEFAULT 0.0,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- BLOCKCHAIN GRAPH INTELLIGENCE TABLES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS graph_entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    entity_ref TEXT NOT NULL,
    entity_type TEXT DEFAULT 'NODE',
    label TEXT,
    label_normalized TEXT,
    time_step INTEGER,
    feature_count INTEGER DEFAULT 0,
    metadata_json TEXT,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS graph_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    source_entity_ref TEXT NOT NULL,
    target_entity_ref TEXT NOT NULL,
    relationship_type TEXT DEFAULT 'EDGE',
    weight REAL DEFAULT 1.0,
    time_step INTEGER,
    metadata_json TEXT,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- CRIME & GEOSPATIAL INTELLIGENCE TABLES
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS crime_locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    country TEXT DEFAULT 'India',
    state TEXT,
    district TEXT,
    city TEXT,
    crime_type TEXT,
    crime_category TEXT,
    year INTEGER,
    total_cases INTEGER DEFAULT 0,
    total_arrests INTEGER DEFAULT 0,
    total_convictions INTEGER DEFAULT 0,
    latitude REAL,
    longitude REAL,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- CURRENCY IMAGE INTELLIGENCE TABLE
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS currency_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    file_path TEXT NOT NULL,
    file_name TEXT NOT NULL,
    denomination TEXT,
    currency TEXT DEFAULT 'INR',
    label TEXT,
    label_normalized TEXT,
    is_genuine INTEGER DEFAULT 1,
    image_width INTEGER DEFAULT 0,
    image_height INTEGER DEFAULT 0,
    file_size_bytes INTEGER DEFAULT 0,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ─────────────────────────────────────────────────────────────
-- NETWORK TRAFFIC INTELLIGENCE TABLE
-- ─────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS network_traffic (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dataset_key TEXT NOT NULL,
    original_id TEXT,
    flow_id TEXT,
    source_ip TEXT,
    dest_ip TEXT,
    source_port INTEGER,
    dest_port INTEGER,
    protocol TEXT,
    label TEXT,
    label_normalized TEXT,
    flow_duration REAL,
    total_fwd_packets INTEGER DEFAULT 0,
    total_bwd_packets INTEGER DEFAULT 0,
    flow_bytes_per_sec REAL,
    attack_category TEXT,
    timestamp_raw TEXT,
    imported_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
"""

PHASE_2_MIGRATION = (
    "v0.3.0_dataset_integration",
    "Phase 2 Dataset Integration ETL Schema: messages, emails, urls, transactions, accounts, "
    "devices, ip_addresses, graph_entities, graph_relationships, crime_locations, "
    "currency_images, network_traffic, dataset_metadata, dataset_import_logs",
    PHASE_2_MIGRATION_SQL
)
