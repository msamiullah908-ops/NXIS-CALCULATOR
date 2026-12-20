
import tkinter as tk
from tkinter import ttk, messagebox
import math
import ast
import operator
import statistics

# ================= NEXUS CONFIG =================

BG = "#0B1424"
PANEL = "#14243A"
CARD = "#1B304B"
BLUE = "#1599E8"
CYAN = "#35D5FF"
GREEN = "#25D6A0"
WHITE = "#F4F8FF"
MUTED = "#91A8C2"

root = tk.Tk()
root.title("NEXUS | Advanced Smart Calculator")
root.geometry("1150x760")
root.minsize(900, 650)
root.configure(bg=BG)

history = []

# ================= SAFE MATH ENGINE =================

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg
}

FUNCS = {
    "sqrt": math.sqrt,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "factorial": math.factorial,
    "exp": math.exp,
}

CONSTANTS = {"pi": math.pi, "e": math.e}


def evaluate(expression):
    expression = expression.replace("^", "**")
    tree = ast.parse(expression, mode="eval")

    def run(node):
        if isinstance(node, ast.Expression):
            return run(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError("Unknown constant")

        if isinstance(node, ast.BinOp):
            op = OPS.get(type(node.op))
            if op is None:
                raise ValueError("Invalid operator")
            return op(run(node.left), run(node.right))

        if isinstance(node, ast.UnaryOp):
            op = UNARY.get(type(node.op))
            if op is None:
                raise ValueError("Invalid operator")
            return op(run(node.operand))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            func = FUNCS.get(node.func.id)

            if func is None or node.keywords:
                raise ValueError("Unknown function")

            return func(*[run(a) for a in node.args])

        raise ValueError("Invalid expression")

    answer = run(tree)

    if isinstance(answer, (int, float)):
        if isinstance(answer, float) and not math.isfinite(answer):
            raise ValueError("Non-finite result")
        if isinstance(answer, int) and answer.bit_length() > 10000:
            raise ValueError("Result too large")

    return answer


# ================= UI HELPERS =================

def label(parent, text, size=12, color=WHITE, bold=False):
    return tk.Label(
        parent, text=text,
        bg=parent["bg"], fg=color,
        font=("Segoe UI", size,
              "bold" if bold else "normal")
    )


def make_button(parent, text, command, color=CARD):
    return tk.Button(
        parent, text=text,
        command=command,
        bg=color, fg=WHITE,
        activebackground=BLUE,
        activeforeground=WHITE,
        font=("Segoe UI", 12, "bold"),
        relief="flat", cursor="hand2",
        bd=0
    )


# ================= HEADER =================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=25, pady=20)

tk.Label(
    header, text="◈ NEXUS",
    bg=BG, fg=CYAN,
    font=("Segoe UI", 25, "bold")
).pack(side="left")

tk.Label(
    header,
    text="ADVANCED SMART CALCULATOR",
    bg=BG, fg=MUTED,
    font=("Segoe UI", 11, "bold")
).pack(side="left", padx=20)

tk.Label(
    header, text="● SYSTEM ONLINE",
    bg=BG, fg=GREEN,
    font=("Segoe UI", 10, "bold")
).pack(side="right")


# ================= TABS =================

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TNotebook",
    background=BG,
    borderwidth=0
)

style.configure(
    "TNotebook.Tab",
    background=PANEL,
    foreground=WHITE,
    padding=[18, 12],
    font=("Segoe UI", 10, "bold")
)

style.map(
    "TNotebook.Tab",
    background=[("selected", BLUE)],
    foreground=[("selected", WHITE)]
)

tabs = ttk.Notebook(root)
tabs.pack(fill="both", expand=True, padx=20, pady=10)


def new_tab(name):
    frame = tk.Frame(tabs, bg=BG)
    tabs.add(frame, text=name)
    return frame


# ================= CALCULATOR =================

calc = new_tab("Calculator")

label(
    calc, "SMART CALCULATION ENGINE",
    18, CYAN, True
).pack(pady=15)

display = tk.Entry(
    calc,
    bg=PANEL,
    fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 25),
    justify="right",
    relief="flat",
    bd=15
)
display.pack(fill="x", padx=30, pady=10, ipady=12)

result_label = tk.Label(
    calc, text="RESULT: 0",
    bg=BG, fg=GREEN,
    font=("Segoe UI", 20, "bold")
)
result_label.pack(pady=8)

history_list = None


def save_history(expression, answer):
    history.append(f"{expression} = {answer}")
    history_list.insert(tk.END, history[-1])


def calculate(event=None):
    expression = display.get().strip()

    if not expression:
        return "break"

    try:
        answer = evaluate(expression)
        result_label.config(text=f"RESULT: {answer}")
        save_history(expression, answer)

    except Exception:
        result_label.config(text="RESULT: ERROR")

    return "break"


def add_text(value):
    display.insert(tk.INSERT, value)
    display.focus_set()


def clear_display():
    display.delete(0, tk.END)
    result_label.config(text="RESULT: 0")


def delete_last():
    pos = display.index(tk.INSERT)
    if pos > 0:
        display.delete(pos - 1, pos)


keys = [
    ["7", "8", "9", "/", "C"],
    ["4", "5", "6", "*", "⌫"],
    ["1", "2", "3", "-", "("],
    ["0", ".", "=", "+", ")"],
    ["sin(", "cos(", "tan(", "sqrt(", "^"],
    ["log(", "ln(", "pi", "e", "factorial("],
]

key_frame = tk.Frame(calc, bg=BG)
key_frame.pack(fill="both", expand=True, padx=30, pady=10)

for r, row in enumerate(keys):
    for c, key in enumerate(row):

        if key == "C":
            command = clear_display
        elif key == "⌫":
            command = delete_last
        elif key == "=":
            command = calculate
        else:
            command = lambda v=key: add_text(v)

        color = BLUE if key == "=" else CARD
        if key == "C":
            color = "#B34452"

        btn = make_button(
            key_frame, key, command, color
        )

        btn.grid(
            row=r, column=c,
            sticky="nsew",
            padx=5, pady=5
        )

for c in range(5):
    key_frame.columnconfigure(c, weight=1)

for r in range(len(keys)):
    key_frame.rowconfigure(r, weight=1)

display.bind("<Return>", calculate)
display.bind("<KP_Enter>", calculate)
display.bind("<Escape>", lambda e: clear_display())


# ================= SCIENTIFIC =================

scientific = new_tab("Scientific")

label(
    scientific, "SCIENTIFIC FUNCTIONS",
    22, CYAN, True
).pack(pady=25)

scientific_buttons = [
    ("sin(x)", "sin("),
    ("cos(x)", "cos("),
    ("tan(x)", "tan("),
    ("√x", "sqrt("),
    ("LOG", "log("),
    ("LN", "ln("),
    ("π", "pi"),
    ("e", "e"),
    ("x²", "**2"),
    ("x³", "**3"),
    ("x!", "factorial("),
    ("EXP", "exp("),
]

sf = tk.Frame(scientific, bg=BG)
sf.pack(fill="both", expand=True, padx=40, pady=15)

for i, (title, value) in enumerate(scientific_buttons):
    make_button(
        sf, title,
        lambda v=value: (
            tabs.select(calc),
            add_text(v)
        ),
        CARD
    ).grid(
        row=i // 3,
        column=i % 3,
        sticky="nsew",
        padx=8, pady=8
    )

for i in range(3):
    sf.columnconfigure(i, weight=1)

for i in range(4):
    sf.rowconfigure(i, weight=1)


# ================= PROGRAMMER =================

programmer = new_tab("Programmer")

label(
    programmer, "NUMBER SYSTEM CONVERTER",
    20, CYAN, True
).pack(pady=25)

number_input = tk.Entry(
    programmer,
    bg=PANEL, fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 18),
    justify="center"
)
number_input.pack(fill="x", padx=60, pady=15, ipady=10)

base_choice = ttk.Combobox(
    programmer,
    values=["Decimal", "Binary", "Octal", "Hexadecimal"],
    state="readonly",
    font=("Segoe UI", 13)
)
base_choice.pack(pady=10)
base_choice.current(0)

program_output = tk.Label(
    programmer, text="Results will appear here",
    bg=BG, fg=WHITE,
    font=("Segoe UI", 14),
    justify="left"
)
program_output.pack(pady=25)


def convert_number():
    try:
        base = base_choice.get()

        bases = {
            "Decimal": 10,
            "Binary": 2,
            "Octal": 8,
            "Hexadecimal": 16
        }

        n = int(number_input.get().strip(), bases[base])

        program_output.config(
            text=(
                f"DECIMAL       : {n}\n\n"
                f"BINARY        : {bin(n)}\n\n"
                f"OCTAL         : {oct(n)}\n\n"
                f"HEXADECIMAL   : {hex(n)}"
            )
        )

    except ValueError:
        messagebox.showerror(
            "Input Error", "Enter a valid number for selected base."
        )


make_button(
    programmer, "CONVERT NUMBER",
    convert_number, BLUE
).pack(pady=10)


# ================= STATISTICS =================

stats = new_tab("Statistics")

label(
    stats, "STATISTICAL ANALYSIS",
    21, CYAN, True
).pack(pady=25)

stats_input = tk.Entry(
    stats, bg=PANEL, fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 17)
)
stats_input.pack(fill="x", padx=50, pady=15, ipady=10)

stats_output = tk.Label(
    stats, text="Enter numbers separated by commas",
    bg=BG, fg=WHITE,
    font=("Segoe UI", 14),
    justify="left"
)
stats_output.pack(pady=25)


def run_statistics():
    try:
        data = [
            float(x.strip())
            for x in stats_input.get().split(",")
        ]

        if not data:
            raise ValueError

        try:
            mode = statistics.multimode(data)
        except statistics.StatisticsError:
            mode = []

        output = (
            f"COUNT: {len(data)}\n\n"
            f"SUM: {sum(data)}\n\n"
            f"MEAN: {statistics.mean(data):.4f}\n\n"
            f"MEDIAN: {statistics.median(data)}\n\n"
            f"MODE: {mode if mode else 'No mode'}\n\n"
            f"MINIMUM: {min(data)}\n\n"
            f"MAXIMUM: {max(data)}"
        )

        if len(data) > 1:
            output += (
                f"\n\nSTANDARD DEVIATION: "
                f"{statistics.stdev(data):.4f}"
            )

        stats_output.config(text=output)

    except Exception:
        messagebox.showerror(
            "Error", "Enter valid comma-separated numbers"
        )


make_button(
    stats, "ANALYZE DATA",
    run_statistics, BLUE
).pack(pady=10)


# ================= UNIT CONVERTER =================

converter = new_tab("Converter")

label(
    converter, "SMART UNIT CONVERTER",
    21, CYAN, True
).pack(pady=25)

unit_input = tk.Entry(
    converter, bg=PANEL, fg=WHITE,
    insertbackground=WHITE,
    font=("Segoe UI", 18),
    justify="center"
)
unit_input.pack(fill="x", padx=60, pady=15, ipady=10)

unit_options = ttk.Combobox(
    converter,
    values=[
        "KM to Meter",
        "Meter to KM",
        "KG to Gram",
        "Gram to KG",
        "Celsius to Fahrenheit",
        "Fahrenheit to Celsius"
    ],
    state="readonly",
    font=("Segoe UI", 13)
)
unit_options.pack(pady=10)
unit_options.current(0)

unit_output = tk.Label(
    converter, text="Conversion result",
    bg=BG, fg=GREEN,
    font=("Segoe UI", 20, "bold")
)
unit_output.pack(pady=30)


def convert_unit():
    try:
        x = float(unit_input.get())
        choice = unit_options.get()

        formulas = {
            "KM to Meter": x * 1000,
            "Meter to KM": x / 1000,
            "KG to Gram": x * 1000,
            "Gram to KG": x / 1000,
            "Celsius to Fahrenheit": x * 9/5 + 32,
            "Fahrenheit to Celsius": (x - 32) * 5/9
        }

        unit_output.config(
            text=f"RESULT: {formulas[choice]:.4f}"
        )

    except Exception:
        messagebox.showerror(
            "Error", "Enter a valid value"
        )


make_button(
    converter, "CONVERT",
    convert_unit, BLUE
).pack(pady=10)


# ================= HISTORY =================

history_tab = new_tab("History")

label(
    history_tab, "CALCULATION HISTORY",
    21, CYAN, True
).pack(pady=20)

history_list = tk.Listbox(
    history_tab,
    bg=PANEL,
    fg=WHITE,
    font=("Consolas", 13),
    selectbackground=BLUE,
    relief="flat"
)
history_list.pack(
    fill="both", expand=True,
    padx=30, pady=15
)


def clear_history():
    history.clear()
    history_list.delete(0, tk.END)


make_button(
    history_tab, "CLEAR HISTORY",
    clear_history, "#B34452"
).pack(pady=15)


# ================= SETTINGS =================

settings = new_tab("Settings")

label(
    settings, "NEXUS SYSTEM SETTINGS",
    22, CYAN, True
).pack(pady=35)

label(
    settings,
    "NEXUS Advanced Smart Calculator\n\n"
    "Version: 1.0\n"
    "Engine: Python Math Engine\n"
    "Interface: Tkinter GUI\n"
    "Theme: Dark Neon\n\n"
    "Keyboard: Enter = Calculate\n"
    "Escape = Clear Display",
    15, WHITE
).pack(pady=30)


# ================= FOOTER =================

footer = tk.Label(
    root,
    text="NEXUS  |  SMART • SCIENTIFIC • ADVANCED",
    bg=BG, fg=MUTED,
    font=("Segoe UI", 9, "bold")
)
footer.pack(pady=8)

tabs.enable_traversal()

root.mainloop()
