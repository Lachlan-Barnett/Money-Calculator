import tkinter as tk
import re

# ── Colours & fonts ───────────────────────────────────────────────────────────
BG        = "#13151f"
CARD      = "#1e2233"
ACCENT    = "#00ffb3"
ACCENT2   = "#38b6ff"
TEXT      = "#ffffff"
SUBTEXT   = "#a0a8c0"
RED       = "#ff6b6b"
ORANGE    = "#ff9f43"
BORDER    = "#343a52"
BTN_NUM   = "#252840"
BTN_OP    = "#1e3a4a"

FONT_DISPLAY = ("Courier New", 28, "bold")
FONT_EQ      = ("Courier New", 13)
FONT_BTN     = ("Courier New", 16, "bold")
FONT_BTN_SM  = ("Courier New", 12, "bold")
FONT_HEAD    = ("Courier New", 14, "bold")
FONT_SMALL   = ("Courier New", 10)

# ── Calculator logic ──────────────────────────────────────────────────────────
def evaluate(tokens):
    tokens = list(tokens)
    i = 0
    while i < len(tokens):
        if tokens[i] == '^':
            result = tokens[i - 1] ** tokens[i + 1]
            tokens[i - 1 : i + 2] = [result]
        elif tokens[i] == '~':
            result = tokens[i + 1] ** 0.5
            tokens[i : i + 2] = [result]
        else:
            i += 1

    i = 0
    while i < len(tokens):
        if tokens[i] == '*':
            result = tokens[i - 1] * tokens[i + 1]
            tokens[i - 1 : i + 2] = [result]
        elif tokens[i] == '/':
            if tokens[i + 1] == 0:
                return None
            result = tokens[i - 1] / tokens[i + 1]
            tokens[i - 1 : i + 2] = [result]
        else:
            i += 1

    total = tokens[0]
    i = 1
    while i < len(tokens):
        if tokens[i] == '+':
            total += tokens[i + 1]
        elif tokens[i] == '-':
            total -= tokens[i + 1]
        i += 2

    return total


def calculate(equation):
    try:
        tokens = re.split(r'(\+|-|\*|/|\^|~|\(|\))', equation)
        tokens = [t.strip() for t in tokens if t.strip()]
        tokens = [float(t) if t not in '+-*/^~()' else t for t in tokens]

        while '(' in tokens:
            open_i = None
            for i, t in enumerate(tokens):
                if t == '(':
                    open_i = i
                elif t == ')' and open_i is not None:
                    inner = tokens[open_i + 1 : i]
                    sub_result = evaluate(inner)
                    if sub_result is None:
                        return None, "Error: Division by zero"
                    tokens[open_i : i + 1] = [sub_result]
                    break

        result = evaluate(tokens)
        if result is None:
            return None, "Error: Division by zero"

        # Format result nicely
        if result == int(result):
            return int(result), None
        return round(result, 10), None

    except Exception:
        return None, "Invalid expression"


# ── Main window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Number Calculator")
root.configure(bg=BG)
root.geometry("460x680")
root.resizable(False, False)

root.update_idletasks()
x = (root.winfo_screenwidth()  - 460) // 2
y = (root.winfo_screenheight() - 680) // 2
root.geometry(f"460x680+{x}+{y}")

# ── State ─────────────────────────────────────────────────────────────────────
equation_var = tk.StringVar(value="")
result_var   = tk.StringVar(value="0")
error_var    = tk.StringVar(value="")


def append(val):
    eq = equation_var.get()
    equation_var.set(eq + val)
    error_var.set("")
    # Live preview
    if equation_var.get():
        res, err = calculate(equation_var.get())
        if res is not None:
            result_var.set(str(res))


def backspace():
    eq = equation_var.get()
    equation_var.set(eq[:-1])
    error_var.set("")
    if equation_var.get():
        res, err = calculate(equation_var.get())
        if res is not None:
            result_var.set(str(res))
    else:
        result_var.set("0")


def clear():
    equation_var.set("")
    result_var.set("0")
    error_var.set("")


def equals():
    eq = equation_var.get()
    if not eq:
        return
    res, err = calculate(eq)
    if err:
        error_var.set(err)
        result_var.set("!")
    else:
        result_var.set(str(res))
        equation_var.set(str(res))
        error_var.set("")


# Keyboard support
def key_press(event):
    key = event.char
    if key in '0123456789.+-*/^~()':
        append(key)
    elif key == '\r':
        equals()
    elif key == '\x08':
        backspace()
    elif key.lower() == 'c':
        clear()


root.bind('<Key>', key_press)

# ── Header ────────────────────────────────────────────────────────────────────
hdr = tk.Frame(root, bg=BG)
hdr.pack(fill="x", padx=20, pady=(16, 0))
tk.Label(hdr, text="🔢", font=("Courier New", 22), bg=BG).pack(side="left")
tk.Label(hdr, text="Number Calculator V1.0", font=FONT_HEAD,
         fg=ACCENT, bg=BG).pack(side="left", padx=8)

# ── Display ───────────────────────────────────────────────────────────────────
display_card = tk.Frame(root, bg=CARD, highlightbackground=BORDER,
                        highlightthickness=1)
display_card.pack(padx=20, pady=(12, 8), fill="x")

# Equation line
eq_frame = tk.Frame(display_card, bg=CARD)
eq_frame.pack(fill="x", padx=16, pady=(12, 0))
tk.Label(eq_frame, textvariable=equation_var, font=FONT_EQ,
         fg=SUBTEXT, bg=CARD, anchor="e").pack(fill="x")

# Result line
tk.Label(display_card, textvariable=result_var, font=FONT_DISPLAY,
         fg=TEXT, bg=CARD, anchor="e").pack(fill="x", padx=16, pady=(4, 4))

# Error line
tk.Label(display_card, textvariable=error_var, font=FONT_SMALL,
         fg=RED, bg=CARD, anchor="e").pack(fill="x", padx=16, pady=(0, 10))

# ── Button helpers ────────────────────────────────────────────────────────────
def _lighten(hex_color):
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    r, g, b = min(255, r+25), min(255, g+25), min(255, b+25)
    return f"#{r:02x}{g:02x}{b:02x}"


def make_btn(parent, text, cmd, color=BTN_NUM, fg=TEXT, font=FONT_BTN,
             rowspan=1, colspan=1, row=0, col=0):
    btn = tk.Button(parent, text=text, command=cmd, font=font,
                    bg=color, fg=fg, activebackground=_lighten(color),
                    activeforeground=fg, relief="flat", bd=0, cursor="hand2")
    btn.grid(row=row, column=col, rowspan=rowspan, columnspan=colspan,
             padx=4, pady=4, sticky="nsew")
    btn.bind("<Enter>", lambda e: btn.config(bg=_lighten(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn


# ── Button grid ───────────────────────────────────────────────────────────────
btn_frame = tk.Frame(root, bg=BG)
btn_frame.pack(padx=20, pady=(0, 8), fill="both", expand=True)

for c in range(5):
    btn_frame.columnconfigure(c, weight=1)
for r in range(8):
    btn_frame.rowconfigure(r, weight=1)

# Row 0 — special ops
make_btn(btn_frame, "( )",  lambda: append("("),  color=BTN_OP,  fg=ACCENT2,  font=FONT_BTN_SM, row=0, col=0)
make_btn(btn_frame, ")",    lambda: append(")"),  color=BTN_OP,  fg=ACCENT2,  font=FONT_BTN_SM, row=0, col=1)
make_btn(btn_frame, "xⁿ",  lambda: append("^"),  color=BTN_OP,  fg=ORANGE,   font=FONT_BTN_SM, row=0, col=2)
make_btn(btn_frame, "√",   lambda: append("~"),  color=BTN_OP,  fg=ORANGE,   font=FONT_BTN_SM, row=0, col=3)
make_btn(btn_frame, "AC",  clear,                color=RED,     fg=BG,       font=FONT_BTN_SM, row=0, col=4)

# Row 1 — top numbers
make_btn(btn_frame, "7", lambda: append("7"), row=1, col=0)
make_btn(btn_frame, "8", lambda: append("8"), row=1, col=1)
make_btn(btn_frame, "9", lambda: append("9"), row=1, col=2)
make_btn(btn_frame, "÷", lambda: append("/"), color=BTN_OP, fg=ACCENT2, row=1, col=3)
make_btn(btn_frame, "⌫", backspace,            color=BTN_OP, fg=RED,     row=1, col=4)

# Row 2
make_btn(btn_frame, "4", lambda: append("4"), row=2, col=0)
make_btn(btn_frame, "5", lambda: append("5"), row=2, col=1)
make_btn(btn_frame, "6", lambda: append("6"), row=2, col=2)
make_btn(btn_frame, "×", lambda: append("*"), color=BTN_OP, fg=ACCENT2, row=2, col=3)
make_btn(btn_frame, "+", lambda: append("+"), color=BTN_OP, fg=ACCENT,  row=2, col=4)

# Row 3
make_btn(btn_frame, "1", lambda: append("1"), row=3, col=0)
make_btn(btn_frame, "2", lambda: append("2"), row=3, col=1)
make_btn(btn_frame, "3", lambda: append("3"), row=3, col=2)
make_btn(btn_frame, "-", lambda: append("-"), color=BTN_OP, fg=ACCENT,  row=3, col=3)
make_btn(btn_frame, "=", equals,              color=ACCENT, fg=BG,      row=3, col=4)

# Row 4 — bottom
make_btn(btn_frame, "0",  lambda: append("0"), colspan=2, row=4, col=0)
make_btn(btn_frame, ".",  lambda: append("."), row=4, col=2)
make_btn(btn_frame, "( ", lambda: append("("), color=BTN_OP, fg=ACCENT2, font=FONT_BTN_SM, row=4, col=3)
make_btn(btn_frame, " )", lambda: append(")"), color=BTN_OP, fg=ACCENT2, font=FONT_BTN_SM, row=4, col=4)

# ── Footer ────────────────────────────────────────────────────────────────────
footer = tk.Frame(root, bg=BG)
footer.pack(fill="x", padx=20, pady=(0, 12))
tk.Frame(footer, bg=BORDER, height=1).pack(fill="x", pady=(0, 8))
tk.Label(footer, text="~ for square root  •  xⁿ for power  •  keyboard supported",
         font=FONT_SMALL, fg=SUBTEXT, bg=BG).pack(side="left")

root.mainloop()