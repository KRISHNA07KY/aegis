"""AEGIS Sentinel - Application Constants

Central definition of system constants, navigation metadata, module definitions,
default roles, RBAC permissions, and phase indicators across the AEGIS Sentinel command platform.
"""

from typing import Dict, List, TypedDict

APP_NAME: str = "AEGIS Sentinel"
APP_SUBTITLE: str = "AI-Powered Fraud Network Intelligence & Public Safety Command Platform"
APP_VERSION: str = "0.4.0"
APP_ORGANIZATION: str = "Public Safety Command"
APP_COPYRIGHT: str = "© 2026 AEGIS Intelligence Labs. All Rights Reserved."

CURRENT_PHASE: str = "Phase 3 - Operational Intelligence Workflows"


class NavigationItem(TypedDict):
    """Metadata schema for sidebar navigation entries."""

    id: str
    title: str
    icon_name: str
    phase: str
    status: str
    description: str
    upcoming_features: List[str]


NAVIGATION_ITEMS: List[NavigationItem] = [
    {
        "id": "dashboard",
        "title": "Executive Dashboard",
        "icon_name": "dashboard",
        "phase": "Phase 1 & Phase 7",
        "status": "Operational View",
        "description": "High-level command overview displaying real-time threat alerts, complaint velocity, active investigations, and key performance indicators.",
        "upcoming_features": [
            "Live Threat Feed",
            "Complaint Velocity Matrix",
            "Active Investigation Cards",
            "Emergency Escalation Widgets",
        ],
    },
    {
        "id": "investigations",
        "title": "Investigations",
        "icon_name": "investigation",
        "phase": "Phase 2",
        "status": "Foundation Ready",
        "description": "Comprehensive case management workflow for cybercrime investigators, evidence tracking, suspect linking, and activity timelines.",
        "upcoming_features": [
            "Case Lifecycle Tracking",
            "Digital Evidence Vault",
            "Suspect Profile Builder",
            "Timeline Reconstruction",
        ],
    },
    {
        "id": "complaints",
        "title": "Complaint Registry",
        "icon_name": "complaint",
        "phase": "Phase 2",
        "status": "Foundation Ready",
        "description": "Intake portal for processing public safety complaints, fraud reports, victim disclosures, and standardized entity extraction.",
        "upcoming_features": [
            "Intake Form Processing",
            "Automated Categorization",
            "Victim Communication Portal",
            "CSV/JSON Batch Import",
        ],
    },
    {
        "id": "fraud_network",
        "title": "Fraud Network Intelligence",
        "icon_name": "network",
        "phase": "Phase 4",
        "status": "Foundation Ready",
        "description": "Interactive graph visualization of complex fraud syndicates, mule account clusters, shell entities, and cross-complaint connections.",
        "upcoming_features": [
            "NetworkX Graph Engine",
            "Syndicate Clustering",
            "Centrality Analytics",
            "Interactive Graph Canvas",
        ],
    },
    {
        "id": "money_mule",
        "title": "Money Mule Detection",
        "icon_name": "mule",
        "phase": "Phase 5",
        "status": "Foundation Ready",
        "description": "Financial transaction analytics platform designed to identify illicit money routing, mule account funnels, and structured layering operations.",
        "upcoming_features": [
            "Transaction Flow Tracer",
            "Account Risk Scoring",
            "Rapid Shell Identification",
            "Bank Alert Dispatch",
        ],
    },
    {
        "id": "counterfeit",
        "title": "Counterfeit & OCR Vision",
        "icon_name": "vision",
        "phase": "Phase 6",
        "status": "Foundation Ready",
        "description": "Computer vision document forensics system for detecting counterfeit ID cards, fake invoices, tampered stamps, and extracted text analysis.",
        "upcoming_features": [
            "OpenCV Tampering Analysis",
            "Document OCR Extraction",
            "Signature Verification",
            "Image Hash Matching",
        ],
    },
    {
        "id": "geocrime",
        "title": "GeoCrime Spatial Map",
        "icon_name": "map",
        "phase": "Phase 7",
        "status": "Foundation Ready",
        "description": "Geospatial heatmaps and territorial risk modeling mapping cyber-enabled financial crime hotspots and operational jurisdictions.",
        "upcoming_features": [
            "Hotspot Clustering",
            "Territorial Risk Overlay",
            "Jurisdiction Boundary Filter",
            "Temporal Crime Motion",
        ],
    },
    {
        "id": "reports",
        "title": "Reports & Briefings",
        "icon_name": "report",
        "phase": "Phase 8",
        "status": "Foundation Ready",
        "description": "Automated court-ready intelligence briefings, executive PDF export engine, and evidentiary summary generation.",
        "upcoming_features": [
            "ReportLab PDF Compiler",
            "Standard Case Summaries",
            "Custom Executive Export",
            "Encrypted Report Vault",
        ],
    },
    {
        "id": "dataset_manager",
        "title": "Dataset Integration & ETL",
        "icon_name": "database",
        "phase": "Phase 2",
        "status": "Active System",
        "description": "Enterprise dataset manager and ETL engine for ingesting, validating, cleaning, normalizing, and storing real public intelligence datasets.",
        "upcoming_features": [
            "11 Public Datasets Ingestion",
            "Multi-format File Loader",
            "Automated Cleaning & Validation",
            "Database Row Count Statistics",
        ],
    },
    {
        "id": "user_management",
        "title": "User Administration",
        "icon_name": "audit",
        "phase": "Phase 1",
        "status": "Active System",
        "description": "Enterprise user management console for provisioning platform accounts, assigning roles, resetting passwords, and deactivating access.",
        "upcoming_features": [
            "User Account Creation",
            "Role Assignment",
            "Password Reset",
            "Account Deactivation",
        ],
    },
    {
        "id": "audit_logs",
        "title": "System Audit & Logs",
        "icon_name": "audit",
        "phase": "Phase 1",
        "status": "Active System",
        "description": "Security compliance audit trail recording all user interactions, query executions, database alterations, and application events.",
        "upcoming_features": [
            "Forensic Event Filtering",
            "Log Export to CSV/JSON",
            "Tamper-Evident Hashing",
            "Real-Time Stream Monitor",
        ],
    },
    {
        "id": "settings",
        "title": "Platform Settings",
        "icon_name": "settings",
        "phase": "Phase 1",
        "status": "Active System",
        "description": "Central administration console for system configurations, database connections, API credentials, and user interface preferences.",
        "upcoming_features": [
            "Database Maintenance",
            "API Key Vault",
            "Theme Customization",
            "System Diagnostic Check",
        ],
    },
]

# Role-Based Access Control (RBAC) Module Visibility Mappings
DEFAULT_ROLES: List[str] = ["Administrator", "Investigator", "Analyst", "Viewer"]

ROLE_PERMISSIONS_MAP: Dict[str, List[str]] = {
    "Administrator": [
        "dashboard",
        "dataset_manager",
        "investigations",
        "complaints",
        "fraud_network",
        "money_mule",
        "counterfeit",
        "geocrime",
        "reports",
        "user_management",
        "audit_logs",
        "settings",
    ],
    "Investigator": [
        "dashboard",
        "dataset_manager",
        "complaints",
        "investigations",
        "fraud_network",
        "reports",
    ],
    "Analyst": [
        "dashboard",
        "dataset_manager",
        "fraud_network",
        "reports",
    ],
    "Viewer": [
        "dashboard",
        "reports",
    ],
}
