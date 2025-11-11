# calculator.py
# Requires: pip install PyQt5
import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QGridLayout, QPushButton, QVBoxLayout, QLineEdit
)
from PyQt5.QtCore import Qt

class Calculator(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Kalkulator")
        self.setFixedSize(360, 520)
        self._create_ui()
        self.current_expr = ""

    def _create_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)

        # Display
        self.display = QLineEdit("0")
        self.display.setReadOnly(True)
        self.display.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.display.setFixedHeight(90)
        self.display.setStyleSheet("""
            QLineEdit {
                background: #111;
                color: white;
                font-size: 34px;
                border-radius: 8px;
                padding-right: 14px;
            }
        """)
        main_layout.addWidget(self.display)

        # Button grid
        grid = QGridLayout()
        grid.setSpacing(8)

        # Button definitions: text, row, col, rowspan, colspan, styleClass
        buttons = [
            ("AC", 0, 0, 1, 1, "light"), ("⌫", 0, 1, 1, 1, "light"), ("%", 0, 2, 1, 1, "light"), ("÷", 0, 3, 1, 1, "op"),
            ("7", 1, 0, 1, 1, "num"), ("8", 1, 1, 1, 1, "num"), ("9", 1, 2, 1, 1, "num"), ("×", 1, 3, 1, 1, "op"),
            ("4", 2, 0, 1, 1, "num"), ("5", 2, 1, 1, 1, "num"), ("6", 2, 2, 1, 1, "num"), ("−", 2, 3, 1, 1, "op"),
            ("1", 3, 0, 1, 1, "num"), ("2", 3, 1, 1, 1, "num"), ("3", 3, 2, 1, 1, "num"), ("+", 3, 3, 1, 1, "op"),
            ("0", 4, 0, 1, 2, "num"), (".", 4, 2, 1, 1, "num"), ("√", 4, 3, 1, 1, "op"), ("=", 5, 0, 1, 4, "eq")
        ]

        # Create and add buttons
        for text, r, c, rs, cs, cls in buttons:
            btn = QPushButton(text)
            btn.setFixedHeight(64 if text != "=" else 68)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda ch, t=text: self.on_button_click(t))
            # Styles per class
            if cls == "num":
                btn.setStyleSheet("""
                    QPushButton {
                        background: #6d6d6d;
                        color: white;
                        font-size: 20px;
                        border-radius: 6px;
                    }
                    QPushButton:pressed { background: #5e5e5e; }
                """)
            elif cls == "light":
                btn.setStyleSheet("""
                    QPushButton {
                        background: #d6d6d6;
                        color: black;
                        font-size: 18px;
                        border-radius: 6px;
                    }
                    QPushButton:pressed { background: #c7c7c7; }
                """)
            elif cls == "op":
                btn.setStyleSheet("""
                    QPushButton {
                        background: #ff9a2e;
                        color: white;
                        font-weight: bold;
                        font-size: 22px;
                        border-radius: 6px;
                    }
                    QPushButton:pressed { background: #e2821d; }
                """)
            elif cls == "eq":
                btn.setStyleSheet("""
                    QPushButton {
                        background: #ff9a2e;
                        color: white;
                        font-weight: bold;
                        font-size: 22px;
                        border-radius: 6px;
                    }
                    QPushButton:pressed { background: #e2821d; }
                """)

            grid.addWidget(btn, r, c, rs, cs)

        # Adjust row height for the equal button row
        main_layout.addLayout(grid)
        self.setLayout(main_layout)

    def on_button_click(self, label):
        if label == "AC":
            self.current_expr = ""
            self.display.setText("0")
            return
        if label == "⌫":
            self.current_expr = self.current_expr[:-1]
            self.display.setText(self.current_expr or "0")
            return
        if label == "√":
            # apply square root to last number or whole expression
            try:
                import math, re
                if self.current_expr == "":
                    return
                # find last number
                m = re.search(r"(\d+(\.\d+)?|\.\d+)$", self.current_expr)
                if m:
                    num = float(m.group(0))
                    result = math.sqrt(num)
                    self.current_expr = self.current_expr[:m.start()] + str(self._clean_number(result))
                else:
                    # fallback: try whole expression
                    val = self._safe_eval(self.current_expr)
                    result = math.sqrt(val)
                    self.current_expr = str(self._clean_number(result))
                self.display.setText(self.current_expr)
            except Exception:
                self.display.setText("Error")
            return
        if label == "%":
            # percent: convert last number to percentage of 1 (i.e., divide by 100)
            import re
            m = re.search(r"(\d+(\.\d+)?|\.\d+)$", self.current_expr)
            if m:
                num = float(m.group(0))
                pct = num / 100.0
                self.current_expr = self.current_expr[:m.start()] + str(self._clean_number(pct))
                self.display.setText(self.current_expr)
            return
        if label == "=":
            try:
                val = self._safe_eval(self.current_expr)
                self.current_expr = str(self._clean_number(val))
                self.display.setText(self.current_expr)
            except Exception:
                self.display.setText("Error")
                self.current_expr = ""
            return

        # For operators, map display symbols to python symbols
        mapping = {"×": "*", "÷": "/", "−": "-"}
        if label in mapping:
            self.current_expr += mapping[label]
        else:
            self.current_expr += label
        # Avoid leading zeros display weirdness
        self.display.setText(self.current_expr)

    def _clean_number(self, n):
        # Format numbers: if integer-like show without decimal point
        if abs(n - int(n)) < 1e-12:
            return int(n)
        # limit float precision
        return round(n, 12)

    def _safe_eval(self, expr):
        # Basic safety: allow only digits, operators, decimal point, parentheses
        import re
        allowed = re.fullmatch(r"[0-9+\-*/(). ]*", expr)
        if not allowed:
            raise ValueError("Invalid expression")
        # Evaluate
        return eval(expr, {"__builtins__": None}, {})

if __name__ == "__main__":
    app = QApplication(sys.argv)
    calc = Calculator()
    calc.show()
    sys.exit(app.exec_())
