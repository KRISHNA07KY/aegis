"""AEGIS Sentinel - Dataset Manager UI Page

Professional ETL command center for browsing, importing, validating, and monitoring
all supported public intelligence datasets. Includes dataset catalogue, file browser,
import progress tracking, statistics panels, and full import history log.
"""

from typing import Any, Dict, List, Optional
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from config.theme import ThemeColors
from etl.dataset_manager import DatasetManager, DATASET_REGISTRY, DatasetDefinition
from etl.import_service import ImportService, ImportSignals
from etl.statistics import ImportStatistics
from ui.pages.base_page import BasePage
from ui.widgets.status_badge import StatusBadge


class DatasetInfoPanel(QFrame):
    """Displays dataset metadata info card for selected dataset."""

    import_requested = Signal(str)   # dataset_key

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_key: Optional[str] = None
        self._setup_ui()

    def _setup_ui(self) -> None:
        self.setObjectName("DatasetInfoPanel")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QFrame#DatasetInfoPanel {{ background: {ThemeColors.BG_SURFACE}; "
            f"border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 10px; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        self.name_label = QLabel("Select a dataset from the catalogue")
        self.name_label.setStyleSheet(
            f"font-size: 15px; font-weight: 800; color: {ThemeColors.TEXT_CYAN}; border: none;"
        )
        self.name_label.setWordWrap(True)
        layout.addWidget(self.name_label)

        self.source_label = QLabel("")
        self.source_label.setStyleSheet(f"color: {ThemeColors.TEXT_SECONDARY}; font-size: 12px; border: none;")
        self.source_label.setWordWrap(True)
        layout.addWidget(self.source_label)

        self.desc_label = QLabel("")
        self.desc_label.setStyleSheet(f"color: {ThemeColors.TEXT_PRIMARY}; font-size: 12px; border: none;")
        self.desc_label.setWordWrap(True)
        layout.addWidget(self.desc_label)

        # Meta grid
        self.meta_grid = QGridLayout()
        self.meta_grid.setSpacing(8)
        layout.addLayout(self.meta_grid)

        # Cleaning steps
        self.steps_label = QLabel("Cleaning Steps:")
        self.steps_label.setStyleSheet(
            f"font-weight: 700; color: {ThemeColors.ACCENT_AMBER}; border: none; font-size: 12px;"
        )
        layout.addWidget(self.steps_label)

        self.steps_text = QTextEdit()
        self.steps_text.setReadOnly(True)
        self.steps_text.setMaximumHeight(100)
        self.steps_text.setStyleSheet(
            f"background: {ThemeColors.BG_DARK}; color: {ThemeColors.TEXT_PRIMARY}; "
            f"border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 4px; font-size: 11px;"
        )
        layout.addWidget(self.steps_text)

        # File browse + import row
        action_row = QHBoxLayout()
        self.file_path_label = QLabel("No file selected")
        self.file_path_label.setStyleSheet(
            f"color: {ThemeColors.TEXT_MUTED}; font-size: 11px; border: none;"
        )
        self.file_path_label.setWordWrap(True)

        self.browse_btn = QPushButton("📂 Browse File")
        self.browse_btn.setFixedHeight(32)
        self.browse_btn.setCursor(Qt.PointingHandCursor)
        self.browse_btn.clicked.connect(self._browse_file)
        self.browse_btn.setEnabled(False)

        self.import_btn = QPushButton("⚡ Import Dataset")
        self.import_btn.setProperty("primary", "true")
        self.import_btn.setFixedHeight(32)
        self.import_btn.setCursor(Qt.PointingHandCursor)
        self.import_btn.clicked.connect(self._trigger_import)
        self.import_btn.setEnabled(False)

        action_row.addWidget(self.browse_btn)
        action_row.addWidget(self.import_btn)
        layout.addLayout(action_row)
        layout.addWidget(self.file_path_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.status_msg_label = QLabel("")
        self.status_msg_label.setStyleSheet(
            f"color: {ThemeColors.ACCENT_CYAN}; font-size: 11px; border: none;"
        )
        self.status_msg_label.setVisible(False)
        layout.addWidget(self.status_msg_label)

        layout.addStretch()

        self._selected_file: Optional[str] = None

    def load_dataset(self, defn: DatasetDefinition, existing_stats: Optional[Dict] = None) -> None:
        """Populate the panel with dataset metadata."""
        self.current_key = defn.key
        self.name_label.setText(defn.name)
        self.source_label.setText(f"Source: {defn.source}  |  License: {defn.license}")
        self.desc_label.setText(defn.description)

        # Clear meta grid
        for i in reversed(range(self.meta_grid.count())):
            self.meta_grid.itemAt(i).widget().deleteLater()

        meta_items = [
            ("Target Table:", defn.target_table),
            ("Formats:", ", ".join(defn.supported_extensions)),
            ("Phase Usage:", defn.phase_usage),
            ("Normalization:", defn.normalization_strategy[:60] + "…"),
        ]
        for row, (k, v) in enumerate(meta_items):
            k_lbl = QLabel(k)
            k_lbl.setStyleSheet(f"font-weight: 700; color: {ThemeColors.TEXT_SECONDARY}; border: none; font-size: 11px;")
            v_lbl = QLabel(v)
            v_lbl.setStyleSheet(f"color: {ThemeColors.TEXT_PRIMARY}; border: none; font-size: 11px;")
            v_lbl.setWordWrap(True)
            self.meta_grid.addWidget(k_lbl, row, 0)
            self.meta_grid.addWidget(v_lbl, row, 1)

        self.steps_text.setPlainText("\n".join(f"• {s}" for s in defn.cleaning_steps))
        self.browse_btn.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.status_msg_label.setVisible(False)
        self._selected_file = None
        self.file_path_label.setText("No file selected")
        self.import_btn.setEnabled(False)

    def _browse_file(self) -> None:
        """Open file browser dialog."""
        if not self.current_key:
            return
        defn = DatasetManager.get_definition(self.current_key)
        if not defn:
            return

        is_image = self.current_key == "indian_currency"

        if is_image:
            path = QFileDialog.getExistingDirectory(self, "Select Image Dataset Directory")
        else:
            exts = " ".join(f"*{e}" for e in defn.supported_extensions)
            path, _ = QFileDialog.getOpenFileName(
                self, f"Select {defn.name} File",
                str(Path.home()),
                f"Dataset Files ({exts});;All Files (*.*)"
            )

        if path:
            self._selected_file = path
            self.file_path_label.setText(f"📄 {Path(path).name}")
            self.file_path_label.setStyleSheet(
                f"color: {ThemeColors.ACCENT_EMERALD}; font-size: 11px; border: none;"
            )
            self.import_btn.setEnabled(True)

    def _trigger_import(self) -> None:
        if not self._selected_file or not self.current_key:
            return
        self.import_requested.emit(self.current_key)

    def set_progress(self, pct: int, msg: str) -> None:
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(pct)
        self.status_msg_label.setVisible(True)
        self.status_msg_label.setText(msg)

    def get_selected_file(self) -> Optional[str]:
        return self._selected_file


class DatasetManagerPage(BasePage):
    """Dataset Integration & ETL Management View."""

    def __init__(self, nav_data: Dict[str, Any], parent=None):
        super().__init__(nav_data, parent)
        self._active_signals: Dict[str, ImportSignals] = {}
        self._build_etl_interface()

    def _build_etl_interface(self) -> None:
        """Build the full ETL dashboard interface."""
        # Outer container with tabs
        tabs = QTabWidget()
        tabs.setStyleSheet(
            f"QTabWidget::pane {{ background: {ThemeColors.BG_DARK}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 6px; }}"
        )

        # ── Tab 1: Dataset Catalogue ──
        tabs.addTab(self._build_catalogue_tab(), "📋  Dataset Catalogue")
        # ── Tab 2: Statistics Summary ──
        tabs.addTab(self._build_statistics_tab(), "📊  Database Statistics")
        # ── Tab 3: Import History ──
        tabs.addTab(self._build_history_tab(), "🕘  Import History")

        container = self.findChild(QFrame, "PageHeader").parentWidget().layout()
        container.insertWidget(2, tabs)

    # ─── Catalogue Tab ─────────────────────────────────────────────────────
    def _build_catalogue_tab(self) -> QWidget:
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # Left: dataset list
        left_panel = QFrame()
        left_panel.setMaximumWidth(280)
        left_panel.setStyleSheet(
            f"QFrame {{ background: {ThemeColors.BG_SURFACE}; border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 8px; }}"
        )
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(8)

        cat_hdr = QLabel("Available Datasets")
        cat_hdr.setStyleSheet(
            f"font-size: 13px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;"
        )
        left_layout.addWidget(cat_hdr)

        self.dataset_list = QListWidget()
        self.dataset_list.setStyleSheet(
            f"""
            QListWidget {{
                background: {ThemeColors.BG_DARK};
                border: 1px solid {ThemeColors.BORDER_DEFAULT};
                border-radius: 6px;
            }}
            QListWidget::item {{
                color: {ThemeColors.TEXT_PRIMARY};
                padding: 8px 10px;
                border-bottom: 1px solid {ThemeColors.BORDER_SUBTLE};
            }}
            QListWidget::item:selected {{
                background: rgba(6, 182, 212, 0.15);
                color: {ThemeColors.ACCENT_CYAN};
                border-left: 3px solid {ThemeColors.ACCENT_CYAN};
            }}
            """
        )

        for key, defn in DATASET_REGISTRY.items():
            item = QListWidgetItem(f"  {defn.name[:40]}")
            item.setData(Qt.UserRole, key)
            item.setToolTip(defn.description)
            self.dataset_list.addItem(item)

        self.dataset_list.currentItemChanged.connect(self._on_dataset_selected)
        left_layout.addWidget(self.dataset_list)
        layout.addWidget(left_panel)

        # Right: info panel
        self.info_panel = DatasetInfoPanel()
        self.info_panel.import_requested.connect(self._start_import)
        layout.addWidget(self.info_panel, stretch=1)

        return widget

    # ─── Statistics Tab ────────────────────────────────────────────────────
    def _build_statistics_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        # Control bar
        bar = QHBoxLayout()
        refresh_btn = QPushButton("🔄 Refresh Statistics")
        refresh_btn.setCursor(Qt.PointingHandCursor)
        refresh_btn.clicked.connect(self._refresh_statistics)

        self.delete_combo = QComboBox()
        self.delete_combo.addItem("Select dataset to delete…")
        for key in DATASET_REGISTRY:
            self.delete_combo.addItem(key)

        delete_btn = QPushButton("🗑️ Delete Dataset Records")
        delete_btn.setCursor(Qt.PointingHandCursor)
        delete_btn.clicked.connect(self._delete_dataset)

        bar.addWidget(refresh_btn)
        bar.addStretch()
        bar.addWidget(self.delete_combo)
        bar.addWidget(delete_btn)
        layout.addLayout(bar)

        # Table counts
        counts_hdr = QLabel("Intelligence Table Record Counts")
        counts_hdr.setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;"
        )
        layout.addWidget(counts_hdr)

        self.counts_table = QTableWidget()
        self.counts_table.setColumnCount(2)
        self.counts_table.setHorizontalHeaderLabels(["Intelligence Table", "Records Stored"])
        self.counts_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.counts_table.setMaximumHeight(280)
        self.counts_table.setStyleSheet(self._table_style())
        layout.addWidget(self.counts_table)

        # Import summary table
        import_hdr = QLabel("Dataset Import Summary")
        import_hdr.setStyleSheet(
            f"font-size: 14px; font-weight: 700; color: {ThemeColors.TEXT_CYAN}; border: none;"
        )
        layout.addWidget(import_hdr)

        self.import_summary_table = QTableWidget()
        self.import_summary_table.setColumnCount(7)
        self.import_summary_table.setHorizontalHeaderLabels([
            "Dataset", "Status", "Total Rows", "Imported", "Rejected", "Duplicates", "Last Imported"
        ])
        self.import_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.import_summary_table.setStyleSheet(self._table_style())
        layout.addWidget(self.import_summary_table, stretch=1)

        self._refresh_statistics()
        return widget

    # ─── History Tab ───────────────────────────────────────────────────────
    def _build_history_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        bar = QHBoxLayout()
        refresh_hist_btn = QPushButton("🔄 Refresh History")
        refresh_hist_btn.setCursor(Qt.PointingHandCursor)
        refresh_hist_btn.clicked.connect(self._refresh_history)

        self.hist_filter_combo = QComboBox()
        self.hist_filter_combo.addItem("All Datasets")
        for key in DATASET_REGISTRY:
            self.hist_filter_combo.addItem(key)
        self.hist_filter_combo.currentIndexChanged.connect(self._refresh_history)

        bar.addWidget(refresh_hist_btn)
        bar.addWidget(self.hist_filter_combo)
        bar.addStretch()
        layout.addLayout(bar)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "Dataset Key", "Operation", "Status", "Message", "Records", "Duration (s)", "Timestamp"
        ])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.setStyleSheet(self._table_style())
        layout.addWidget(self.history_table, stretch=1)

        self._refresh_history()
        return widget

    # ─── Event Handlers ────────────────────────────────────────────────────
    def _on_dataset_selected(self, current: Optional[QListWidgetItem], _) -> None:
        if not current:
            return
        key = current.data(Qt.UserRole)
        defn = DatasetManager.get_definition(key)
        if defn:
            stats = ImportStatistics.get_dataset_statistics(key)
            self.info_panel.load_dataset(defn, stats)

    def _start_import(self, dataset_key: str) -> None:
        """Initiate background import for selected dataset."""
        file_path = self.info_panel.get_selected_file()
        if not file_path:
            QMessageBox.warning(self, "No File", "Please browse and select a dataset file first.")
            return

        from services.session_service import session_service
        user = session_service.get_current_user()
        performed_by = user["username"] if user else "system"

        signals = ImportService.start_import(dataset_key, file_path, performed_by)
        if not signals:
            QMessageBox.critical(self, "Import Error", "Failed to initialise import worker.")
            return

        self._active_signals[dataset_key] = signals

        signals.progress.connect(lambda key, pct: self.info_panel.set_progress(pct, ""))
        signals.status_message.connect(
            lambda key, msg: self.info_panel.set_progress(self.info_panel.progress_bar.value(), msg)
        )
        signals.completed.connect(self._on_import_complete)
        signals.failed.connect(self._on_import_failed)

        self.info_panel.import_btn.setEnabled(False)
        self.info_panel.browse_btn.setEnabled(False)

    def _on_import_complete(self, key: str, result: dict) -> None:
        ins = result.get("inserted", 0)
        dur = result.get("duration_seconds", 0)
        QMessageBox.information(
            self, "Import Complete",
            f"Dataset '{key}' imported successfully!\n\n"
            f"Records inserted: {ins:,}\n"
            f"Duration: {dur:.1f}s"
        )
        self.info_panel.browse_btn.setEnabled(True)
        self._refresh_statistics()
        self._refresh_history()

    def _on_import_failed(self, key: str, error: str) -> None:
        QMessageBox.critical(self, "Import Failed", f"Dataset '{key}' import failed:\n\n{error}")
        self.info_panel.browse_btn.setEnabled(True)
        self.info_panel.import_btn.setEnabled(True)

    def _refresh_statistics(self) -> None:
        """Reload table record counts and import summary."""
        counts = ImportStatistics.get_table_row_counts()
        self.counts_table.setRowCount(len(counts))
        for row, (tbl, cnt) in enumerate(sorted(counts.items())):
            self.counts_table.setItem(row, 0, QTableWidgetItem(tbl))
            cnt_item = QTableWidgetItem(f"{cnt:,}")
            cnt_item.setForeground(
                __import__("PySide6.QtGui", fromlist=["QColor"]).QColor(
                    ThemeColors.ACCENT_EMERALD if cnt > 0 else ThemeColors.TEXT_MUTED
                )
            )
            self.counts_table.setItem(row, 1, cnt_item)

        all_stats = ImportStatistics.get_all_statistics()
        self.import_summary_table.setRowCount(len(all_stats))
        for row, stat in enumerate(all_stats):
            vals = [
                stat.get("dataset_key", ""),
                stat.get("status", ""),
                f"{stat.get('total_records', 0):,}",
                f"{stat.get('imported_records', 0):,}",
                f"{stat.get('rejected_records', 0):,}",
                f"{stat.get('duplicate_records', 0):,}",
                str(stat.get("imported_at", "")),
            ]
            for col, v in enumerate(vals):
                self.import_summary_table.setItem(row, col, QTableWidgetItem(v))

        # Refresh delete combo
        self.delete_combo.clear()
        self.delete_combo.addItem("Select dataset to delete…")
        for s in all_stats:
            if s.get("status") not in ("DELETED", "FAILED"):
                self.delete_combo.addItem(s["dataset_key"])

    def _refresh_history(self) -> None:
        """Reload import history table."""
        sel = self.hist_filter_combo.currentText()
        key = sel if sel != "All Datasets" else None
        rows = ImportStatistics.get_import_history(dataset_key=key, limit=200)
        self.history_table.setRowCount(len(rows))
        for ridx, r in enumerate(rows):
            vals = [
                r.get("dataset_key", ""), r.get("operation", ""),
                r.get("status", ""), r.get("message", "")[:80],
                str(r.get("records_processed", 0)),
                str(r.get("duration_seconds", "")),
                str(r.get("timestamp", "")),
            ]
            for cidx, v in enumerate(vals):
                self.history_table.setItem(ridx, cidx, QTableWidgetItem(v))

    def _delete_dataset(self) -> None:
        key = self.delete_combo.currentText()
        if not key or key.startswith("Select"):
            return
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete all imported records for dataset '{key}'?\nThis cannot be undone.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            deleted = ImportStatistics.delete_dataset_records(key)
            QMessageBox.information(self, "Deleted", f"Removed {deleted:,} records for '{key}'.")
            self._refresh_statistics()

    @staticmethod
    def _table_style() -> str:
        return (
            f"QTableWidget {{ background: {ThemeColors.BG_DARK}; "
            f"gridline-color: {ThemeColors.BORDER_DEFAULT}; "
            f"color: {ThemeColors.TEXT_PRIMARY}; "
            f"border: 1px solid {ThemeColors.BORDER_DEFAULT}; border-radius: 6px; }}"
            f"QHeaderView::section {{ background: {ThemeColors.BG_SURFACE_HOVER}; "
            f"color: {ThemeColors.TEXT_CYAN}; font-weight: bold; padding: 6px; border: none; }}"
        )
