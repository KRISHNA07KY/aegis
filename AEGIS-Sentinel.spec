# -*- mode: python ; coding: utf-8 -*-
"""AEGIS Sentinel - PyInstaller Specification File

Bundles AEGIS Sentinel desktop application into a standalone Windows executable.
"""

import sys
from pathlib import Path

block_cipher = None

SPECPATH = Path('.').resolve()

datas = [
    ('assets', 'assets'),
    ('config', 'config'),
    ('sample_data', 'sample_data'),
    ('DATASETS.md', '.'),
    ('DATABASE_SCHEMA.md', '.'),
    ('README.md', '.'),
]

hiddenimports = [
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
    'sqlite3',
    'pandas',
    'openpyxl',
    'json',
    'hashlib',
    'uuid',
    'logging',
    'dataclasses',
    'pathlib',
    'etl',
    'etl.dataset_manager',
    'etl.csv_loader',
    'etl.cleaner',
    'etl.validator',
    'etl.normalizer',
    'etl.schema_mapper',
    'etl.statistics',
    'etl.import_service',
    'ui',
    'ui.main_window',
    'ui.login_window',
    'ui.sidebar',
    'ui.splash',
    'ui.pages',
    'ui.pages.base_page',
    'ui.pages.dashboard_page',
    'ui.pages.dataset_manager_page',
    'ui.pages.user_management_page',
    'ui.pages.audit_logs_page',
    'ui.pages.settings_page',
    'ui.pages.investigations_page',
    'ui.pages.complaints_page',
    'ui.pages.fraud_network_page',
    'ui.pages.money_mule_page',
    'ui.pages.counterfeit_page',
    'ui.pages.geocrime_page',
    'ui.pages.reports_page',
    'services',
    'services.auth_service',
    'services.session_service',
    'services.user_service',
    'services.permission_service',
    'database',
    'database.database',
    'database.migrations',
    'database.phase2_migration',
    'database.schema',
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'unittest'],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AEGIS-Sentinel',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,  # Windowed desktop application (no cmd window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AEGIS-Sentinel',
)
