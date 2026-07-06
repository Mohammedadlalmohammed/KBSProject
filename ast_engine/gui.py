import sys
import os
import ast
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QPushButton,
    QLabel,
    QFileDialog,
    QTabWidget,
    QScrollArea,
    QFrame,
    QProgressBar,
    QSplitter,
    QMessageBox
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon, QColor

# Add the current directory to python path to resolve local imports cleanly
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import CleanCodeEngine, VIOLATION_TO_REFACTOR_MAP
from transformers import CleanCodeTransformer
from experta import Fact


class ViolationCard(QFrame):
    """A customized card widget to display a single clean code violation."""
    def __init__(self, lineno, action, penalty, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.StyledPanel)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)
        
        # Line Number Badge
        line_badge = QLabel(f"Line {lineno if lineno > 0 else 'Global'}", self)
        line_badge.setObjectName("lineBadge")
        line_badge.setAlignment(Qt.AlignCenter)
        line_badge.setFixedWidth(80)
        line_badge.setStyleSheet("""
            QLabel#lineBadge {
                background-color: #313244;
                color: #cba6f7;
                font-weight: bold;
                border-radius: 4px;
                padding: 4px;
            }
        """)
        layout.addWidget(line_badge)
        
        # Violation Description
        desc_label = QLabel(self.format_action_name(action), self)
        desc_label.setObjectName("descLabel")
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet("""
            QLabel#descLabel {
                color: #cdd6f4;
                font-size: 13px;
            }
        """)
        layout.addWidget(desc_label, 1)
        
        # Penalty Point Badge
        penalty_badge = QLabel(f"-{penalty} pts", self)
        penalty_badge.setObjectName("penaltyBadge")
        penalty_badge.setAlignment(Qt.AlignCenter)
        penalty_badge.setFixedWidth(70)
        
        # Color based on penalty severity
        bg_color = "#f38ba8" if penalty >= 15 else ("#f9e2af" if penalty >= 10 else "#89b4fa")
        text_color = "#11111b" if penalty >= 10 else "#11111b"
        
        penalty_badge.setStyleSheet(f"""
            QLabel#penaltyBadge {{
                background-color: {bg_color};
                color: {text_color};
                font-weight: bold;
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        layout.addWidget(penalty_badge)
        
        self.setStyleSheet("""
            ViolationCard {
                background-color: #252538;
                border: 1px solid #313244;
                border-radius: 6px;
            }
            ViolationCard:hover {
                border: 1px solid #45475a;
                background-color: #2e2e42;
            }
        """)

    def format_action_name(self, action):
        """Formats internal camelCase action name to readable user-friendly string."""
        # Simple mapping for better readability
        readable_map = {
            "tooManyArgs": "Too many arguments in function definition",
            "mutableDefault": "Mutable default argument used",
            "EmptyFunctionDef": "Empty function definition (only pass or docstring)",
            "noDocStringForFunction": "Missing function docstring",
            "noDocStringForClass": "Missing class docstring",
            "nonSnakeCaseFunction": "Function name not in snake_case",
            "explicitComparison": "Explicit comparison with boolean/None (use truth value)",
            "nesting_depth": "Excessive nesting depth",
            "lengthExplicitComparison": "Explicit comparison with length check",
            "notInOperator": "Un-pythonic use of 'not in' operator",
            "bareExcept": "Bare except handler (catches all exceptions)",
            "exceptPass": "Silencing exceptions (except block only has 'pass')",
            "dictKeysAntipattern": "Iterating dictionary keys explicitly (use 'for key in dict')",
            "rangeLenAntipattern": "Iterating index with range(len(x)) (use 'enumerate')",
            "unnecessaryPass": "Unnecessary 'pass' statement",
            "assignedLambda": "Assigned lambda expression (use 'def')",
            "bad_annotations": "Function argument missing type annotations",
            "missingReturnHint": "Missing return type annotation",
            "nonCamelCaseClass": "Class name not in CamelCase",
            "godClass": "God Class (too many methods in class)",
            "dataOnlyClass": "Data-only class (lacks operational methods)",
            "noInit": "Class has no __init__ constructor",
            "initReturnValue": "__init__ constructor returns a value (should return None)",
            "printInProduction": "Use of print() in production code",
            "assertInProduction": "Use of assert in production code",
            "globalStatement": "Use of global keyword",
            "typeComparison": "Type comparison using type() (use isinstance())",
            "evalExecUsage": "Unsafe usage of eval() or exec()",
        }
        return readable_map.get(action, action)


class CleanCodeApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Clean Code Analyzer")
        self.resize(1100, 750)
        
        self.setup_ui()
        self.apply_theme()

    def setup_ui(self):
        # Main Widget & Layout
        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)
        
        # ─── HEADER BANNER ───────────────────────────────────────────
        header_widget = QWidget(self)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 8)
        
        title_layout = QVBoxLayout()
        title_layout.setSpacing(2)
        title_label = QLabel("Clean Code Analyzer", self)
        title_label.setObjectName("titleLabel")
        title_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #cba6f7;")
        subtitle_label = QLabel("Analyze python code quality and automatically refactor violations", self)
        subtitle_label.setObjectName("subtitleLabel")
        subtitle_label.setStyleSheet("font-size: 13px; color: #a6adc8;")
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        header_layout.addLayout(title_layout, 1)
        
        # Global Action Buttons
        self.btn_open = QPushButton("Open File", self)
        self.btn_open.setIcon(QIcon.fromTheme("document-open"))
        self.btn_open.clicked.connect(self.open_file)
        
        self.btn_scan = QPushButton("Scan Code", self)
        self.btn_scan.setObjectName("scanButton")
        self.btn_scan.clicked.connect(self.scan_code)
        
        header_layout.addWidget(self.btn_open)
        header_layout.addWidget(self.btn_scan)
        main_layout.addWidget(header_widget)
        
        # ─── SPLITTER (LEFT / RIGHT PANES) ──────────────────────────
        splitter = QSplitter(Qt.Horizontal, self)
        
        # Left Pane: Code Editor
        left_widget = QWidget(self)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(8)
        
        editor_title = QLabel("Source Code Editor", self)
        editor_title.setStyleSheet("font-weight: bold; font-size: 14px; color: #89b4fa;")
        left_layout.addWidget(editor_title)
        
        self.code_editor = QTextEdit(self)
        self.code_editor.setPlaceholderText("# Paste your python code here or load a file...")
        left_layout.addWidget(self.code_editor)
        
        splitter.addWidget(left_widget)
        
        # Right Pane: Results Tabs
        right_widget = QWidget(self)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(8)
        
        self.tabs = QTabWidget(self)
        
        # Tab 1: Dashboard
        self.tab_dashboard = QWidget(self)
        dash_layout = QVBoxLayout(self.tab_dashboard)
        dash_layout.setContentsMargins(12, 12, 12, 12)
        dash_layout.setSpacing(12)
        
        # Score Section
        score_container = QFrame(self.tab_dashboard)
        score_container.setObjectName("scoreContainer")
        score_container.setStyleSheet("""
            QFrame#scoreContainer {
                background-color: #181825;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 12px;
            }
        """)
        score_layout = QVBoxLayout(score_container)
        score_header = QHBoxLayout()
        score_title = QLabel("Clean Code Quality Score", self)
        score_title.setStyleSheet("font-weight: bold; font-size: 13px; color: #cdd6f4;")
        self.score_value_label = QLabel("100/100", self)
        self.score_value_label.setStyleSheet("font-weight: bold; font-size: 16px; color: #a6e3a1;")
        score_header.addWidget(score_title)
        score_header.addStretch()
        score_header.addWidget(self.score_value_label)
        score_layout.addLayout(score_header)
        
        # Score Progress Bar
        self.score_bar = QProgressBar(score_container)
        self.score_bar.setRange(0, 100)
        self.score_bar.setValue(100)
        self.score_bar.setTextVisible(False)
        self.score_bar.setFixedHeight(12)
        score_layout.addWidget(self.score_bar)
        dash_layout.addWidget(score_container)
        
        # Violations Scroll Area
        violation_header = QLabel("Violations Identified", self)
        violation_header.setStyleSheet("font-weight: bold; font-size: 13px; color: #f38ba8;")
        dash_layout.addWidget(violation_header)
        
        self.scroll_area = QScrollArea(self.tab_dashboard)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setStyleSheet("background-color: transparent;")
        
        self.scroll_content = QWidget()
        self.scroll_content.setStyleSheet("background-color: transparent;")
        self.violations_layout = QVBoxLayout(self.scroll_content)
        self.violations_layout.setContentsMargins(0, 0, 0, 0)
        self.violations_layout.setSpacing(8)
        self.violations_layout.addStretch() # Push widgets to the top
        
        self.scroll_area.setWidget(self.scroll_content)
        dash_layout.addWidget(self.scroll_area)
        
        self.tabs.addTab(self.tab_dashboard, "Dashboard")
        
        # Tab 2: Refactored Code
        self.tab_refactoring = QWidget(self)
        refact_layout = QVBoxLayout(self.tab_refactoring)
        refact_layout.setContentsMargins(12, 12, 12, 12)
        refact_layout.setSpacing(10)
        
        refact_header = QHBoxLayout()
        refact_title = QLabel("Auto-Refactored Implementation", self)
        refact_title.setStyleSheet("font-weight: bold; font-size: 13px; color: #a6e3a1;")
        
        self.btn_copy = QPushButton("Copy Code", self)
        self.btn_copy.clicked.connect(self.copy_code)
        self.btn_save = QPushButton("Save Code", self)
        self.btn_save.clicked.connect(self.save_refactored_code)
        
        refact_header.addWidget(refact_title)
        refact_header.addStretch()
        refact_header.addWidget(self.btn_copy)
        refact_header.addWidget(self.btn_save)
        refact_layout.addLayout(refact_header)
        
        self.refactored_editor = QTextEdit(self)
        self.refactored_editor.setReadOnly(True)
        refact_layout.addWidget(self.refactored_editor)
        
        self.tabs.addTab(self.tab_refactoring, "Refactored Code")
        
        right_layout.addWidget(self.tabs)
        splitter.addWidget(right_widget)
        
        # Set splitter panel proportions (50% left, 50% right)
        splitter.setSizes([550, 550])
        main_layout.addWidget(splitter)

    def apply_theme(self):
        """Applies the premium styling dark mode stylesheet."""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e2e;
            }
            QWidget {
                color: #cdd6f4;
                font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            }
            QTextEdit {
                background-color: #181825;
                border: 1px solid #313244;
                border-radius: 8px;
                padding: 10px;
                color: #cdd6f4;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 13px;
                line-height: 1.4;
            }
            QTextEdit:focus {
                border: 1px solid #89b4fa;
            }
            QPushButton {
                background-color: #313244;
                color: #cdd6f4;
                border: 1px solid #45475a;
                border-radius: 6px;
                padding: 6px 14px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45475a;
                border: 1px solid #585b70;
            }
            QPushButton:pressed {
                background-color: #585b70;
            }
            QPushButton#scanButton {
                background-color: #a6e3a1;
                color: #11111b;
                border: none;
                padding: 8px 18px;
            }
            QPushButton#scanButton:hover {
                background-color: #b4befe;
            }
            QTabWidget::pane {
                border: 1px solid #313244;
                background: #1e1e2e;
                border-radius: 8px;
            }
            QTabBar::tab {
                background: #181825;
                border: 1px solid #313244;
                border-bottom: none;
                padding: 8px 16px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                margin-right: 2px;
                color: #a6adc8;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: #252538;
                border: 1px solid #313244;
                border-bottom: 2px solid #cba6f7;
                color: #cba6f7;
            }
            QProgressBar {
                border: none;
                background-color: #313244;
                border-radius: 6px;
            }
            QProgressBar::chunk {
                background-color: #a6e3a1;
                border-radius: 6px;
            }
            QScrollBar:vertical {
                background-color: #181825;
                width: 12px;
                margin: 0px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background-color: #313244;
                min-height: 20px;
                border-radius: 6px;
                border: 2px solid #181825;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #45475a;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Python File", "", "Python Files (*.py)"
        )
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    self.code_editor.setText(f.read())
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to read file:\n{e}")

    def scan_code(self):
        source_code = self.code_editor.toPlainText().strip()
        if not source_code:
            QMessageBox.warning(self, "Warning", "Please input some python code first.")
            return

        # ─── Clear previous layout ───────────────────────────
        # Delete all child widgets in layout except the stretch
        while self.violations_layout.count() > 1:
            child = self.violations_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        # ─── Run Engine ──────────────────────────────────────
        try:
            tree = ast.parse(source_code)
            engine = CleanCodeEngine()
            engine.reset()
            engine.declare(Fact(sourceCode=source_code, tree=tree))
            engine.run()
        except SyntaxError as se:
            QMessageBox.critical(
                self, "Syntax Error", f"Failed to parse python code:\nLine {se.lineno}: {se.msg}"
            )
            return
        except Exception as e:
            QMessageBox.critical(self, "Execution Error", f"An error occurred during analysis:\n{e}")
            return

        # ─── Retrieve facts & score ──────────────────────────
        clean_code_score = 100
        violations = []
        for fact in engine.facts.values():
            if "clean_code_score" in fact:
                clean_code_score = fact["clean_code_score"]
            elif "action" in fact:
                violations.append(fact)

        # ─── Update Score Widget ─────────────────────────────
        self.score_bar.setValue(clean_code_score)
        self.score_value_label.setText(f"{clean_code_score}/100")
        
        # Dynamic color based on score
        if clean_code_score >= 90:
            score_color = "#a6e3a1" # Green
        elif clean_code_score >= 70:
            score_color = "#f9e2af" # Yellow
        else:
            score_color = "#f38ba8" # Red

        self.score_value_label.setStyleSheet(f"font-weight: bold; font-size: 16px; color: {score_color};")
        self.score_bar.setStyleSheet(f"""
            QProgressBar::chunk {{
                background-color: {score_color};
                border-radius: 6px;
            }}
        """)

        # ─── Render Violations ───────────────────────────────
        if not violations:
            no_violations_lbl = QLabel("🎉 No violations found! Your code is fully clean.", self)
            no_violations_lbl.setAlignment(Qt.AlignCenter)
            no_violations_lbl.setStyleSheet("color: #a6e3a1; font-weight: bold; font-size: 14px; margin-top: 20px;")
            self.violations_layout.insertWidget(0, no_violations_lbl)
        else:
            # Sort violations by line number
            violations.sort(key=lambda x: x.get("lineno", -1))
            for i, v in enumerate(violations):
                lineno = v.get("lineno", -1)
                action = v["action"]
                penalty = v.get("penalty", 5)
                
                card = ViolationCard(lineno, action, penalty)
                self.violations_layout.insertWidget(i, card)

        # ─── Generate Refactored Code ────────────────────────
        lineno_to_actions = {}
        for v in violations:
            action = v["action"]
            lineno = v.get("lineno", -1)
            if action in VIOLATION_TO_REFACTOR_MAP:
                refactor_action = VIOLATION_TO_REFACTOR_MAP[action]
                lineno_to_actions.setdefault(lineno, []).append(refactor_action)

        try:
            # Recreate clean AST and transform
            fresh_tree = ast.parse(source_code)
            transformer = CleanCodeTransformer(lineno_to_actions)
            refactored_tree = transformer.visit(fresh_tree)
            ast.fix_missing_locations(refactored_tree)
            refactored_code = ast.unparse(refactored_tree)
            self.refactored_editor.setText(refactored_code)
        except Exception as ref_err:
            self.refactored_editor.setText(f"# Failed to perform auto-refactoring:\n# {ref_err}")

        # Switch to dashboard tab to show results
        self.tabs.setCurrentIndex(0)

    def copy_code(self):
        code = self.refactored_editor.toPlainText().strip()
        if code:
            QApplication.clipboard().setText(code)
            QMessageBox.information(self, "Success", "Refactored code copied to clipboard!")

    def save_refactored_code(self):
        code = self.refactored_editor.toPlainText().strip()
        if not code:
            QMessageBox.warning(self, "Warning", "No refactored code to save.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Refactored Code", "", "Python Files (*.py)"
        )
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(code)
                QMessageBox.information(self, "Success", "Refactored code saved successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save file:\n{e}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Set dark palette fallback just in case
    # window will override mostly with stylesheet
    
    window = CleanCodeApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
