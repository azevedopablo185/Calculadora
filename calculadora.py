import ast
import operator
import re
import tkinter as tk


OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculate(expression):
    """Evaluate an arithmetic expression without executing arbitrary Python."""
    expression = expression.replace("×", "*").replace("÷", "/")
    if not expression or len(expression) > 100:
        raise ValueError("Expressão inválida")

    tree = ast.parse(expression, mode="eval")
    if sum(1 for _ in ast.walk(tree)) > 50:
        raise ValueError("Expressão muito longa")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPERATIONS:
            return OPERATIONS[type(node.op)](
                evaluate(node.left), evaluate(node.right)
            )
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            value = evaluate(node.operand)
            return value if isinstance(node.op, ast.UAdd) else -value
        raise ValueError("Expressão inválida")

    return evaluate(tree)


class Calculator:
    BACKGROUND = "#111827"
    PANEL = "#1f2937"
    BUTTON = "#374151"
    TEXT = "#f9fafb"
    ACCENT = "#3b82f6"
    OPERATOR = "#4b5563"

    def __init__(self, root):
        self.root = root
        self.expression = ""
        self.just_calculated = False
        self.display_text = tk.StringVar(value="0")
        self.history_text = tk.StringVar(value="Calculadora")

        root.title("Calculadora")
        root.geometry("390x570")
        root.minsize(340, 500)
        root.configure(bg=self.BACKGROUND)

        container = tk.Frame(root, bg=self.BACKGROUND, padx=20, pady=20)
        container.pack(fill="both", expand=True)

        history = tk.Label(
            container,
            textvariable=self.history_text,
            bg=self.BACKGROUND,
            fg="#9ca3af",
            anchor="e",
            font=("Segoe UI", 11),
        )
        history.pack(fill="x", pady=(4, 8))

        display = tk.Entry(
            container,
            textvariable=self.display_text,
            state="readonly",
            readonlybackground=self.PANEL,
            fg=self.TEXT,
            insertbackground=self.TEXT,
            relief="flat",
            justify="right",
            font=("Segoe UI", 32, "bold"),
            highlightthickness=0,
        )
        display.pack(fill="x", ipady=18, pady=(0, 18))

        buttons = tk.Frame(container, bg=self.BACKGROUND)
        buttons.pack(fill="both", expand=True)
        for column in range(4):
            buttons.columnconfigure(column, weight=1, uniform="column")
        for row in range(5):
            buttons.rowconfigure(row, weight=1, uniform="row")

        layout = [
            [("AC", self.clear, self.OPERATOR), ("⌫", self.backspace, self.OPERATOR),
             ("(", lambda: self.append("("), self.OPERATOR),
             (")", lambda: self.append(")"), self.OPERATOR)],
            [("7", lambda: self.append("7"), self.BUTTON),
             ("8", lambda: self.append("8"), self.BUTTON),
             ("9", lambda: self.append("9"), self.BUTTON),
             ("÷", lambda: self.append("÷"), self.OPERATOR)],
            [("4", lambda: self.append("4"), self.BUTTON),
             ("5", lambda: self.append("5"), self.BUTTON),
             ("6", lambda: self.append("6"), self.BUTTON),
             ("×", lambda: self.append("×"), self.OPERATOR)],
            [("1", lambda: self.append("1"), self.BUTTON),
             ("2", lambda: self.append("2"), self.BUTTON),
             ("3", lambda: self.append("3"), self.BUTTON),
             ("−", lambda: self.append("-"), self.OPERATOR)],
            [("%", self.percent, self.OPERATOR),
             ("0", lambda: self.append("0"), self.BUTTON),
             (".", self.decimal, self.BUTTON),
             ("+", lambda: self.append("+"), self.OPERATOR)],
        ]

        for row, row_items in enumerate(layout):
            for column, (label, command, color) in enumerate(row_items):
                button = tk.Button(
                    buttons,
                    text=label,
                    command=command,
                    bg=color,
                    fg=self.TEXT,
                    activebackground=self.ACCENT,
                    activeforeground=self.TEXT,
                    relief="flat",
                    bd=0,
                    font=("Segoe UI", 17, "bold"),
                    cursor="hand2",
                )
                button.grid(
                    row=row, column=column, sticky="nsew", padx=4, pady=4
                )

        equals = tk.Button(
            container,
            text="=",
            command=self.equals,
            bg=self.ACCENT,
            fg=self.TEXT,
            activebackground="#2563eb",
            activeforeground=self.TEXT,
            relief="flat",
            bd=0,
            font=("Segoe UI", 18, "bold"),
            cursor="hand2",
        )
        equals.pack(fill="x", ipady=8, pady=(10, 0))

        root.bind("<Key>", self.handle_key)
        root.bind("<Return>", lambda _event: self.equals())
        root.bind("<Escape>", lambda _event: self.clear())
        root.bind("<BackSpace>", lambda _event: self.backspace())

    def refresh(self):
        self.display_text.set(self.expression or "0")

    def append(self, value):
        if self.just_calculated and (value.isdigit() or value == "("):
            self.expression = ""
        self.just_calculated = False
        if len(self.expression) < 100:
            self.expression += value
        self.refresh()

    def decimal(self):
        if self.just_calculated:
            self.expression = ""
        self.just_calculated = False
        current_number = re.search(r"\d*\.?\d*$", self.expression)
        if current_number and "." not in current_number.group():
            if not current_number.group():
                self.expression += "0"
            self.expression += "."
        self.refresh()

    def percent(self):
        match = re.search(r"(?:\d+(?:\.\d*)?|\.\d+)$", self.expression)
        if match:
            self.expression = (
                self.expression[:match.start()]
                + "(" + match.group() + "/100)"
            )
            self.just_calculated = False
            self.refresh()

    def backspace(self):
        self.expression = self.expression[:-1]
        self.just_calculated = False
        self.refresh()

    def clear(self):
        self.expression = ""
        self.just_calculated = False
        self.history_text.set("Calculadora")
        self.refresh()

    def equals(self):
        if not self.expression:
            return
        try:
            result = calculate(self.expression)
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            formatted = f"{result:,}".replace(",", " ")
        except (SyntaxError, ValueError, ZeroDivisionError, OverflowError) as error:
            self.history_text.set(f"Erro: {error}")
            self.expression = ""
            self.just_calculated = True
            self.refresh()
            return

        self.history_text.set(f"{self.expression} =")
        self.expression = str(result)
        self.display_text.set(formatted)
        self.just_calculated = True

    def handle_key(self, event):
        if event.char in "0123456789+-*/().":
            self.append({"*": "×", "/": "÷"}.get(event.char, event.char))
        elif event.char == "%":
            self.percent()


def main():
    root = tk.Tk()
    Calculator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
