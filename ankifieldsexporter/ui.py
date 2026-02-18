"""Qt dialog and menu registration for the add-on."""

from __future__ import annotations

from aqt import mw
from aqt.qt import (
    QAction,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    Qt,
)

from .constants import DEFAULT_CHARS_PER_LINE, DEFAULT_TEMPLATE, STATE_LABELS
from .exporter import AnalyzerOptions, ExportService
from .template_engine import validate_template


class FieldAnalyzerDialog(QDialog):
    def __init__(self) -> None:
        super().__init__(mw)
        self.setWindowTitle("Anki Fields Exporter")
        self.resize(1000, 700)

        self.service = ExportService(mw)
        self.latest_rows: list[dict[str, str | int]] = []

        self.deck_combo = QComboBox()
        self.note_type_combo = QComboBox()
        self.word_field_combo = QComboBox()
        self.sentence_field_combo = QComboBox()
        self.meaning_field_combo = QComboBox()

        self.custom_query_edit = QLineEdit()
        self.custom_query_edit.setPlaceholderText("Optional custom Anki search query")

        self.chars_per_line_spin = QSpinBox()
        self.chars_per_line_spin.setRange(10, 300)
        self.chars_per_line_spin.setValue(DEFAULT_CHARS_PER_LINE)

        self.template_edit = QPlainTextEdit(DEFAULT_TEMPLATE)
        self.preview_edit = QPlainTextEdit()
        self.preview_edit.setReadOnly(True)
        self.validation_label = QLabel("Template is valid.")

        self.trim_empty_lines = QCheckBox("Trim empty lines")
        self.trim_empty_lines.setChecked(True)

        self.state_checks = {
            key: QCheckBox(label)
            for key, label in STATE_LABELS.items()
            if key != "all"
        }
        self.all_states_check = QCheckBox(STATE_LABELS["all"])
        self.all_states_check.setChecked(True)

        self.analyze_button = QPushButton("Analyze")
        self.export_button = QPushButton("Export Markdown")

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Word", "State", "Meanings", "Longest", "Lines"])

        self._build_layout()
        self._wire_events()
        self._load_decks()
        self._load_note_types()

    def _build_layout(self) -> None:
        root = QVBoxLayout(self)

        form = QFormLayout()
        form.addRow("Deck:", self.deck_combo)
        form.addRow("Note Type:", self.note_type_combo)
        form.addRow("Word Field:", self.word_field_combo)
        form.addRow("Sentence Field:", self.sentence_field_combo)
        form.addRow("Meaning Field:", self.meaning_field_combo)
        form.addRow("Chars/Line:", self.chars_per_line_spin)
        form.addRow("Custom Search:", self.custom_query_edit)
        root.addLayout(form)

        state_box = QHBoxLayout()
        state_box.addWidget(QLabel("Card States:"))
        state_box.addWidget(self.all_states_check)
        for check in self.state_checks.values():
            state_box.addWidget(check)
        state_box.addStretch(1)
        root.addLayout(state_box)

        template_layout = QGridLayout()
        template_layout.addWidget(QLabel("Template"), 0, 0)
        template_layout.addWidget(QLabel("Preview"), 0, 1)
        template_layout.addWidget(self.template_edit, 1, 0)
        template_layout.addWidget(self.preview_edit, 1, 1)
        root.addLayout(template_layout)
        root.addWidget(self.validation_label)
        root.addWidget(self.trim_empty_lines)

        button_bar = QHBoxLayout()
        button_bar.addWidget(self.analyze_button)
        button_bar.addWidget(self.export_button)
        button_bar.addStretch(1)
        root.addLayout(button_bar)

        root.addWidget(self.table)

    def _wire_events(self) -> None:
        self.note_type_combo.currentIndexChanged.connect(self._load_fields)
        self.template_edit.textChanged.connect(self.update_preview)
        self.trim_empty_lines.stateChanged.connect(self.update_preview)
        self.all_states_check.toggled.connect(self._on_all_state_toggled)
        for check in self.state_checks.values():
            check.toggled.connect(self._on_specific_state_toggled)

        self.analyze_button.clicked.connect(self.run_analysis)
        self.export_button.clicked.connect(self.export_markdown)

    def _load_decks(self) -> None:
        self.deck_combo.clear()
        self.deck_combo.addItem("(Any)", "")
        for deck_name in sorted(mw.col.decks.all_names()):
            self.deck_combo.addItem(deck_name, deck_name)

    def _load_note_types(self) -> None:
        self.note_type_combo.clear()
        self.note_type_combo.addItem("(Any)", "")
        for model in sorted(mw.col.models.all_names()):
            self.note_type_combo.addItem(model, model)
        self._load_fields()

    def _load_fields(self) -> None:
        current_note_type = self.note_type_combo.currentData()

        for combo in (self.word_field_combo, self.sentence_field_combo, self.meaning_field_combo):
            combo.clear()

        fields: list[str] = []
        if current_note_type:
            model = mw.col.models.by_name(current_note_type)
            if model:
                fields = [field["name"] for field in mw.col.models.field_map(model).values()]

        if not fields:
            fields = ["Word", "Sentence", "Meaning"]

        for name in fields:
            self.word_field_combo.addItem(name, name)
            self.sentence_field_combo.addItem(name, name)
            self.meaning_field_combo.addItem(name, name)

        self._set_combo_value(self.word_field_combo, "Word")
        self._set_combo_value(self.sentence_field_combo, "Sentence")
        self._set_combo_value(self.meaning_field_combo, "Meaning")

    @staticmethod
    def _set_combo_value(combo: QComboBox, value: str) -> None:
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    def _selected_states(self) -> list[str]:
        if self.all_states_check.isChecked():
            return []
        return [key for key, check in self.state_checks.items() if check.isChecked()]

    def _on_all_state_toggled(self, checked: bool) -> None:
        if checked:
            for check in self.state_checks.values():
                check.blockSignals(True)
                check.setChecked(False)
                check.blockSignals(False)

    def _on_specific_state_toggled(self, checked: bool) -> None:
        if checked and self.all_states_check.isChecked():
            self.all_states_check.blockSignals(True)
            self.all_states_check.setChecked(False)
            self.all_states_check.blockSignals(False)

        if any(check.isChecked() for check in self.state_checks.values()):
            return

        self.all_states_check.blockSignals(True)
        self.all_states_check.setChecked(True)
        self.all_states_check.blockSignals(False)

    def _build_options(self) -> AnalyzerOptions:
        return AnalyzerOptions(
            deck_name=self.deck_combo.currentData() or None,
            note_type=self.note_type_combo.currentData() or None,
            word_field=self.word_field_combo.currentData() or "Word",
            sentence_field=self.sentence_field_combo.currentData() or "Sentence",
            meaning_field=self.meaning_field_combo.currentData() or "Meaning",
            selected_states=self._selected_states(),
            custom_query=self.custom_query_edit.text(),
            chars_per_line=self.chars_per_line_spin.value(),
        )

    def run_analysis(self) -> None:
        options = self._build_options()
        self.latest_rows = self.service.rows_for_options(options)
        self.table.setRowCount(len(self.latest_rows))
        for row_idx, row in enumerate(self.latest_rows):
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row["Word"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row["State"])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row["Meanings"])))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row["Longest"])))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(row["Lines"])))

        self.update_preview()

    def _available_fields(self) -> set[str]:
        return {self.word_field_combo.itemData(i) for i in range(self.word_field_combo.count())}

    @staticmethod
    def _available_metrics() -> set[str]:
        return {
            "MeaningCount",
            "LongestSentenceChars",
            "LineEstimate",
            "CardState",
            "Deck",
            "NoteType",
        }

    def update_preview(self) -> None:
        template_text = self.template_edit.toPlainText()
        errors = validate_template(
            template_text=template_text,
            available_fields=self._available_fields().union({"Word", "Sentence", "Meaning"}),
            available_metrics=self._available_metrics(),
        )
        if errors:
            self.validation_label.setText("; ".join(errors))
            self.validation_label.setStyleSheet("color: #b00020;")
            self.preview_edit.setPlainText("")
            return

        self.validation_label.setText("Template is valid.")
        self.validation_label.setStyleSheet("color: #006400;")
        if not self.latest_rows:
            self.preview_edit.setPlainText("Run Analyze to preview rendered content.")
            return

        rendered = self.service.render_markdown(
            rows=[self.latest_rows[0]],
            template_text=template_text,
            trim_empty_lines=self.trim_empty_lines.isChecked(),
        )
        self.preview_edit.setPlainText(rendered)

    def export_markdown(self) -> None:
        if not self.latest_rows:
            self.run_analysis()
            if not self.latest_rows:
                QMessageBox.information(self, "No data", "No cards matched your current filters.")
                return

        template_text = self.template_edit.toPlainText()
        errors = validate_template(
            template_text=template_text,
            available_fields=self._available_fields().union({"Word", "Sentence", "Meaning"}),
            available_metrics=self._available_metrics(),
        )
        if errors:
            QMessageBox.warning(self, "Invalid template", "\n".join(errors))
            return

        rendered = self.service.render_markdown(
            rows=self.latest_rows,
            template_text=template_text,
            trim_empty_lines=self.trim_empty_lines.isChecked(),
        )
        path, _ = QFileDialog.getSaveFileName(self, "Save Markdown", "anki-fields-export.md", "Markdown (*.md)")
        if not path:
            return

        with open(path, "w", encoding="utf-8") as output_file:
            output_file.write(rendered)

        QMessageBox.information(self, "Export complete", f"Saved Markdown export to:\n{path}")


def show_dialog() -> None:
    dialog = FieldAnalyzerDialog()
    dialog.setWindowModality(Qt.WindowModality.WindowModal)
    dialog.exec()


def register_menu_action() -> None:
    action = QAction("Field Analyzer", mw)
    action.triggered.connect(show_dialog)
    mw.form.menuTools.addAction(action)
