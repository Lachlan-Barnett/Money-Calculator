import os
import tkinter as tk
from tkinter import filedialog, messagebox

CALC_DIR = "Calculations"
TMP_FILE = os.path.join(CALC_DIR, "tmp.txt")
os.makedirs(CALC_DIR, exist_ok=True)

# ── Colours & fonts ───────────────────────────────────────────────────────────
BG         = "#13151f"
CARD       = "#1e2233"
ACCENT     = "#00ffb3"
ACCENT2    = "#38b6ff"
TEXT       = "#ffffff"
SUBTEXT    = "#a0a8c0"
RED        = "#ff6b6b"
BORDER     = "#343a52"

FONT_HEAD   = ("Courier New", 22, "bold")
FONT_LABEL  = ("Courier New", 11)
FONT_SMALL  = ("Courier New", 10)
FONT_MONO   = ("Courier New", 12)
FONT_RESULT = ("Courier New", 13, "bold")

# ── Global state ──────────────────────────────────────────────────────────────
sBal             = 0.0
aSpent           = 0.0
credits          = 0.0
num1             = 0
num2             = 0
current_amounts  = []   # amounts used in last/current calculation
current_loaded_file = None  # filepath if loaded from file, else None
calculation_saved   = False


def reset_state():
    global sBal, aSpent, credits, num1, num2, current_amounts, current_loaded_file, calculation_saved
    sBal = aSpent = credits = 0.0
    num1 = num2 = 0
    current_amounts = []
    current_loaded_file = None
    calculation_saved = False


def process_amounts(amounts):
    global aSpent, credits, num1, num2
    aSpent = credits = 0.0
    num1 = num2 = 0
    for a in amounts:
        if a > 0:
            credits += a
            num1 += 1
        elif a < 0:
            aSpent += -a
            num2 += 1


# ── File helpers ──────────────────────────────────────────────────────────────
def build_file_lines(starting_bal, all_amounts):
    bal = starting_bal + credits - aSpent
    net = credits - aSpent
    lines = [f"starting balance: {starting_bal}\n"]
    for a in all_amounts:
        lines.append(f"{a}\n")
    lines.append("0\n")
    lines.append("\n--- Results ---\n")
    lines.append(f"Started with:    ${starting_bal:.2f}\n")
    lines.append(f"Total spent:     ${aSpent:.2f}\n")
    lines.append(f"Total received:  ${credits:.2f}\n")
    lines.append(f"Ended with:      ${bal:.2f}\n")
    if net >= 0:
        lines.append(f"You are up:      ${net:.2f}\n")
    else:
        lines.append(f"You are down:    ${-net:.2f}\n")
    lines.append(f"Credits:         {num1} time{'s' if num1 != 1 else ''}\n")
    lines.append(f"Debits:          {num2} time{'s' if num2 != 1 else ''}\n")
    return lines


def write_file(filepath, starting_bal, all_amounts):
    with open(filepath, 'w') as f:
        f.writelines(build_file_lines(starting_bal, all_amounts))


def save_tmp():
    if current_amounts:
        with open(TMP_FILE, 'w') as f:
            f.writelines(build_file_lines(sBal, current_amounts))


def delete_tmp():
    if os.path.exists(TMP_FILE):
        os.remove(TMP_FILE)


def load_amounts_from_lines(lines):
    """Strip results block and return (starting_bal, all_amounts)."""
    clean = []
    for line in lines:
        if line.strip() == "--- Results ---":
            break
        clean.append(line)
    starting_bal = float(clean[0].split(":")[1].strip())
    all_amounts = []
    for line in clean[1:]:
        line = line.strip()
        if not line:
            continue
        try:
            a = float(line)
        except ValueError:
            continue
        if a == 0:
            break
        all_amounts.append(a)
    return starting_bal, all_amounts


# ── Main window ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Money Calculator")
root.configure(bg=BG)
root.geometry("620x700")
root.resizable(False, False)

root.update_idletasks()
x = (root.winfo_screenwidth()  - 620) // 2
y = (root.winfo_screenheight() - 700) // 2
root.geometry(f"620x700+{x}+{y}")

# ── Widget helpers ────────────────────────────────────────────────────────────
def label(parent, text, font=FONT_LABEL, fg=TEXT, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=BG, **kw)

def card_label(parent, text, font=FONT_LABEL, fg=TEXT, **kw):
    return tk.Label(parent, text=text, font=font, fg=fg, bg=CARD, **kw)

def card_frame(parent, **kw):
    return tk.Frame(parent, bg=CARD, bd=0, highlightbackground=BORDER,
                    highlightthickness=1, **kw)

def styled_entry(parent, width=30, **kw):
    return tk.Entry(parent, width=width, font=FONT_MONO,
                    bg="#22253a", fg=TEXT, insertbackground=ACCENT,
                    relief="flat", bd=8, **kw)

def _lighten(hex_color):
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    r, g, b = min(255, r+30), min(255, g+30), min(255, b+30)
    return f"#{r:02x}{g:02x}{b:02x}"

def accent_btn(parent, text, cmd, color=ACCENT, **kw):
    btn = tk.Button(parent, text=text, command=cmd,
                    font=("Courier New", 11, "bold"),
                    bg=color, fg=BG, activebackground=color,
                    activeforeground=BG, relief="flat", bd=0,
                    padx=16, pady=8, cursor="hand2", **kw)
    btn.bind("<Enter>", lambda e: btn.config(bg=_lighten(color)))
    btn.bind("<Leave>", lambda e: btn.config(bg=color))
    return btn

def ghost_btn(parent, text, cmd, **kw):
    btn = tk.Button(parent, text=text, command=cmd,
                    font=FONT_SMALL, bg=CARD, fg=SUBTEXT,
                    activebackground=CARD, activeforeground=TEXT,
                    relief="flat", bd=0, padx=10, pady=5, cursor="hand2", **kw)
    return btn

def ghost_btn_bg(parent, text, cmd, **kw):
    btn = tk.Button(parent, text=text, command=cmd,
                    font=FONT_SMALL, bg=BG, fg=SUBTEXT,
                    activebackground=BG, activeforeground=TEXT,
                    relief="flat", bd=0, padx=10, pady=5, cursor="hand2", **kw)
    return btn

# ── Page manager ──────────────────────────────────────────────────────────────
pages = {}

def show_page(name):
    for p in pages.values():
        p.pack_forget()
    pages[name].pack(fill="both", expand=True)

# ═════════════════════════════════════════════════════════════════════════════
#  EXIT BAR — always at bottom
# ═════════════════════════════════════════════════════════════════════════════
exit_bar = tk.Frame(root, bg=BG)
exit_bar.pack(side="bottom", fill="x", padx=24, pady=(0, 14))
tk.Frame(exit_bar, bg=BORDER, height=1).pack(fill="x", pady=(0, 10))
accent_btn(exit_bar, "  Exit  ", root.destroy, color=RED).pack(side="right")

# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 1 — Home
# ═════════════════════════════════════════════════════════════════════════════
home = tk.Frame(root, bg=BG)
pages["home"] = home

tk.Label(home, text="💰", font=("Courier New", 48), bg=BG, fg=ACCENT).pack(pady=(40, 4))
label(home, "Money Calculator V2.0", font=FONT_HEAD, fg=ACCENT).pack()
label(home, "track your spending & credits", font=FONT_SMALL, fg=SUBTEXT).pack(pady=(4, 20))

home_card = card_frame(home)
home_card.pack(padx=60, fill="x")

card_label(home_card, "How would you like to enter data?",
           font=("Courier New", 12, "bold"), fg=TEXT).pack(pady=(20, 16))

btn_row = tk.Frame(home_card, bg=CARD)
btn_row.pack(pady=(0, 16))

accent_btn(btn_row, "  Manual Input  ", lambda: go_manual(), color=ACCENT).pack(side="left", padx=8)
accent_btn(btn_row, "  Load File  ",    lambda: go_file(),   color=ACCENT2).pack(side="left", padx=8)

# Recover button — shown only when tmp exists
recover_btn = accent_btn(home_card, "  Recover Last Calculation  ",
                         lambda: do_recover(), color="#ff9f43")
recover_btn.pack(pady=(0, 20))

label(home, "v2.0  •  built with Python", font=FONT_SMALL, fg=BORDER).pack(pady=8)


def refresh_home():
    """Show/hide recover button based on tmp presence."""
    if os.path.exists(TMP_FILE):
        recover_btn.pack(pady=(0, 20))
    else:
        recover_btn.pack_forget()
    show_page("home")


def go_manual():
    delete_tmp()
    reset_state()
    manual_entries.clear()
    bal_entry.delete(0, "end")
    amt_entry.delete(0, "end")
    refresh_ledger()
    show_page("manual")


def go_file():
    delete_tmp()
    reset_state()
    file_lbl.config(text="No file selected", fg=SUBTEXT)
    file_path_var.set("No file selected")
    show_page("file")


# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 2 — Manual input
# ═════════════════════════════════════════════════════════════════════════════
manual = tk.Frame(root, bg=BG)
pages["manual"] = manual

hdr = tk.Frame(manual, bg=BG)
hdr.pack(fill="x", padx=24, pady=(20, 0))
ghost_btn_bg(hdr, "← Back", refresh_home).pack(side="left")
label(hdr, "Manual Input", font=("Courier New", 14, "bold"), fg=ACCENT).pack(side="left", padx=12)

bal_card = card_frame(manual)
bal_card.pack(padx=24, pady=(12, 6), fill="x")
bal_inner = tk.Frame(bal_card, bg=CARD)
bal_inner.pack(padx=16, pady=14, fill="x")
card_label(bal_inner, "Starting Balance  ($)", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w")
bal_entry = styled_entry(bal_inner, width=20)
bal_entry.pack(anchor="w", pady=(4, 0))

amt_card = card_frame(manual)
amt_card.pack(padx=24, pady=6, fill="x")
amt_inner = tk.Frame(amt_card, bg=CARD)
amt_inner.pack(padx=16, pady=14, fill="x")
card_label(amt_inner, "Enter Amount  (negative = spent)", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w")

amt_row = tk.Frame(amt_inner, bg=CARD)
amt_row.pack(anchor="w", pady=(4, 0), fill="x")
amt_entry = styled_entry(amt_row, width=16)
amt_entry.pack(side="left")

ledger_frame = tk.Frame(amt_inner, bg=CARD)
ledger_frame.pack(fill="x", pady=(10, 0))

manual_entries = []


def add_amount():
    try:
        a = float(amt_entry.get())
    except ValueError:
        messagebox.showerror("Invalid", "Please enter a valid number.")
        return
    if a == 0:
        messagebox.showinfo("Note", "Enter 0 only when ready to calculate.")
        return
    manual_entries.append(a)
    amt_entry.delete(0, "end")
    refresh_ledger()


def refresh_ledger(entries=None, frame=None):
    target = frame or ledger_frame
    for w in target.winfo_children():
        w.destroy()
    src = entries if entries is not None else manual_entries
    if not src:
        tk.Label(target, text="No entries yet.", font=FONT_SMALL,
                 fg=SUBTEXT, bg=CARD).pack(anchor="w")
        return
    for v in src[-6:]:
        col  = ACCENT if v > 0 else RED
        sign = "+" if v > 0 else ""
        tk.Label(target, text=f"  {sign}${v:.2f}", font=FONT_SMALL,
                 fg=col, bg=CARD).pack(anchor="w")
    if len(src) > 6:
        tk.Label(target, text=f"  … and {len(src)-6} more", font=FONT_SMALL,
                 fg=SUBTEXT, bg=CARD).pack(anchor="w")


refresh_ledger()

accent_btn(amt_row, "+ Add", add_amount, color=ACCENT).pack(side="left", padx=(8, 0))
amt_entry.bind("<Return>", lambda e: add_amount())


def manual_undo():
    if manual_entries:
        manual_entries.pop()
        refresh_ledger()


ghost_btn(amt_inner, "Undo last", manual_undo).pack(anchor="w", pady=(6, 0))


def manual_calculate():
    global sBal, current_amounts, current_loaded_file
    reset_state()
    try:
        sBal = float(bal_entry.get())
    except ValueError:
        messagebox.showerror("Invalid", "Please enter a valid starting balance.")
        return
    if not manual_entries:
        messagebox.showinfo("No data", "Please add at least one amount.")
        return
    current_amounts = list(manual_entries)
    current_loaded_file = None
    process_amounts(current_amounts)
    show_results()


accent_btn(manual, "  Calculate  ", manual_calculate).pack(pady=12)

# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 3 — File browser
# ═════════════════════════════════════════════════════════════════════════════
file_page = tk.Frame(root, bg=BG)
pages["file"] = file_page

hdr2 = tk.Frame(file_page, bg=BG)
hdr2.pack(fill="x", padx=24, pady=(20, 0))
ghost_btn_bg(hdr2, "← Back", refresh_home).pack(side="left")
label(hdr2, "Load from File", font=("Courier New", 14, "bold"), fg=ACCENT2).pack(side="left", padx=12)

fcard = card_frame(file_page)
fcard.pack(padx=24, pady=(16, 6), fill="x")
fin = tk.Frame(fcard, bg=CARD)
fin.pack(padx=16, pady=16, fill="x")

card_label(fin, "Select your .txt file", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w")
card_label(fin, "Format:  first line = 'starting balance: 1234.56'",
           fg=SUBTEXT, font=("Courier New", 9)).pack(anchor="w", pady=(2, 8))

file_path_var = tk.StringVar(value="No file selected")
fp_row = tk.Frame(fin, bg=CARD)
fp_row.pack(fill="x", anchor="w")

file_lbl = tk.Label(fp_row, text="No file selected", font=FONT_SMALL,
                    fg=SUBTEXT, bg=CARD)
file_lbl.pack(side="left")


def browse_file():
    path = filedialog.askopenfilename(
        title="Select data file",
        initialdir=CALC_DIR,
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    if path:
        file_path_var.set(path)
        short = os.path.basename(path)
        file_lbl.config(text=f"📄  {short}", fg=ACCENT)


accent_btn(fin, "Browse…", browse_file, color=ACCENT2).pack(anchor="w", pady=(10, 0))


def load_file_and_continue():
    global sBal, current_amounts, current_loaded_file
    path = file_path_var.get()
    if path == "No file selected":
        messagebox.showerror("No file", "Please select a file first.")
        return
    try:
        with open(path, 'r') as f:
            lines = f.readlines()
    except Exception as e:
        messagebox.showerror("Error", f"Could not open file:\n{e}")
        return
    try:
        loaded_bal, loaded_amounts = load_amounts_from_lines(lines)
    except (IndexError, ValueError):
        messagebox.showerror("Format error", "First line must be: starting balance: 1234.56")
        return

    reset_state()
    sBal = loaded_bal
    current_amounts = loaded_amounts
    current_loaded_file = path
    show_file_action()


accent_btn(file_page, "  Load File  ", load_file_and_continue, color=ACCENT2).pack(pady=16)

# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 4 — File action (calculate or add more)
# ═════════════════════════════════════════════════════════════════════════════
file_action = tk.Frame(root, bg=BG)
pages["file_action"] = file_action

fa_hdr = tk.Frame(file_action, bg=BG)
fa_hdr.pack(fill="x", padx=24, pady=(20, 0))
ghost_btn_bg(fa_hdr, "← Back", lambda: show_page("file")).pack(side="left")
label(fa_hdr, "File Loaded", font=("Courier New", 14, "bold"), fg=ACCENT2).pack(side="left", padx=12)

fa_card = card_frame(file_action)
fa_card.pack(padx=24, pady=(16, 6), fill="x")
fa_inner = tk.Frame(fa_card, bg=CARD)
fa_inner.pack(padx=16, pady=20, fill="x")

fa_info_lbl = card_label(fa_inner, "", fg=TEXT, font=FONT_LABEL)
fa_info_lbl.pack(anchor="w", pady=(0, 16))

card_label(fa_inner, "What would you like to do?", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w", pady=(0, 10))

fa_btn_row = tk.Frame(fa_inner, bg=CARD)
fa_btn_row.pack(anchor="w")


def show_file_action():
    fa_info_lbl.config(
        text=f"Starting balance: ${sBal:.2f}\n"
             f"Loaded {len(current_amounts)} transaction(s)."
    )
    show_page("file_action")


def fa_calculate():
    process_amounts(current_amounts)
    show_results()


def fa_add_more():
    add_ledger_frame_ref.clear()
    add_entries.clear()
    show_page("file_add")
    refresh_add_ledger()


accent_btn(fa_btn_row, "  Calculate as-is  ", fa_calculate, color=ACCENT2).pack(side="left", padx=(0, 8))
accent_btn(fa_btn_row, "  Add More Amounts  ", fa_add_more, color=ACCENT).pack(side="left")

# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 5 — Add more amounts (file mode)
# ═════════════════════════════════════════════════════════════════════════════
file_add = tk.Frame(root, bg=BG)
pages["file_add"] = file_add

add_hdr = tk.Frame(file_add, bg=BG)
add_hdr.pack(fill="x", padx=24, pady=(20, 0))
ghost_btn_bg(add_hdr, "← Back", lambda: show_page("file_action")).pack(side="left")
label(add_hdr, "Add Amounts", font=("Courier New", 14, "bold"), fg=ACCENT).pack(side="left", padx=12)

add_card = card_frame(file_add)
add_card.pack(padx=24, pady=(12, 6), fill="x")
add_inner = tk.Frame(add_card, bg=CARD)
add_inner.pack(padx=16, pady=14, fill="x")

card_label(add_inner, "Enter Amount  (negative = spent)", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w")

add_amt_row = tk.Frame(add_inner, bg=CARD)
add_amt_row.pack(anchor="w", pady=(4, 0), fill="x")
add_amt_entry = styled_entry(add_amt_row, width=16)
add_amt_entry.pack(side="left")

add_ledger_outer = tk.Frame(add_inner, bg=CARD)
add_ledger_outer.pack(fill="x", pady=(10, 0))

add_entries = []
add_ledger_frame_ref = []   # mutable ref so refresh can find the frame


def refresh_add_ledger():
    for w in add_ledger_outer.winfo_children():
        w.destroy()
    if not add_entries:
        tk.Label(add_ledger_outer, text="No new entries yet.", font=FONT_SMALL,
                 fg=SUBTEXT, bg=CARD).pack(anchor="w")
        return
    for v in add_entries[-6:]:
        col  = ACCENT if v > 0 else RED
        sign = "+" if v > 0 else ""
        tk.Label(add_ledger_outer, text=f"  {sign}${v:.2f}", font=FONT_SMALL,
                 fg=col, bg=CARD).pack(anchor="w")
    if len(add_entries) > 6:
        tk.Label(add_ledger_outer, text=f"  … and {len(add_entries)-6} more",
                 font=FONT_SMALL, fg=SUBTEXT, bg=CARD).pack(anchor="w")


def add_more_amount():
    try:
        a = float(add_amt_entry.get())
    except ValueError:
        messagebox.showerror("Invalid", "Please enter a valid number.")
        return
    if a == 0:
        return
    add_entries.append(a)
    add_amt_entry.delete(0, "end")
    refresh_add_ledger()


def add_more_undo():
    if add_entries:
        add_entries.pop()
        refresh_add_ledger()


def add_more_calculate():
    global current_amounts
    current_amounts = current_amounts + add_entries
    process_amounts(current_amounts)
    show_results()


accent_btn(add_amt_row, "+ Add", add_more_amount, color=ACCENT).pack(side="left", padx=(8, 0))
add_amt_entry.bind("<Return>", lambda e: add_more_amount())
ghost_btn(add_inner, "Undo last", add_more_undo).pack(anchor="w", pady=(6, 0))
accent_btn(file_add, "  Calculate  ", add_more_calculate).pack(pady=12)

# ═════════════════════════════════════════════════════════════════════════════
#  PAGE 6 — Results
# ═════════════════════════════════════════════════════════════════════════════
results_page = tk.Frame(root, bg=BG)
pages["results"] = results_page

rhdr = tk.Frame(results_page, bg=BG)
rhdr.pack(fill="x", padx=24, pady=(20, 0))


def new_calculation():
    save_tmp()
    reset_state()
    manual_entries.clear()
    bal_entry.delete(0, "end")
    amt_entry.delete(0, "end")
    refresh_ledger()
    file_lbl.config(text="No file selected", fg=SUBTEXT)
    file_path_var.set("No file selected")
    refresh_home()


ghost_btn_bg(rhdr, "← New Calculation", new_calculation).pack(side="left")
label(rhdr, "Results", font=("Courier New", 14, "bold"), fg=ACCENT).pack(side="left", padx=12)

rcard = card_frame(results_page)
rcard.pack(padx=24, pady=(12, 6), fill="x")

summary_frame = tk.Frame(rcard, bg=CARD)
summary_frame.pack(padx=20, pady=16, fill="x")

result_rows = {}


def make_row(parent, key, label_text):
    row = tk.Frame(parent, bg=CARD)
    row.pack(fill="x", pady=3)
    tk.Label(row, text=label_text, font=FONT_LABEL, fg=SUBTEXT,
             bg=CARD, width=22, anchor="w").pack(side="left")
    val = tk.Label(row, text="—", font=FONT_RESULT, fg=TEXT, bg=CARD)
    val.pack(side="right")
    result_rows[key] = val


make_row(summary_frame, "start",    "Started with")
make_row(summary_frame, "spent",    "Total spent")
make_row(summary_frame, "received", "Total received")
make_row(summary_frame, "end",      "Ended with")

tk.Frame(rcard, bg=BORDER, height=1).pack(fill="x", padx=20)

net_frame = tk.Frame(rcard, bg=CARD)
net_frame.pack(padx=20, pady=12, fill="x")
make_row(net_frame, "net", "Net change")

ccard = card_frame(results_page)
ccard.pack(padx=24, pady=6, fill="x")
cin = tk.Frame(ccard, bg=CARD)
cin.pack(padx=20, pady=14, fill="x")
card_label(cin, "Transaction breakdown", fg=SUBTEXT, font=FONT_SMALL).pack(anchor="w", pady=(0, 8))
count_frame = tk.Frame(cin, bg=CARD)
count_frame.pack(fill="x")
make_row(count_frame, "credits_count", "Credits received")
make_row(count_frame, "debits_count",  "Debits made")

# Save button
save_btn_frame = tk.Frame(results_page, bg=BG)
save_btn_frame.pack(pady=(8, 0))
accent_btn(save_btn_frame, "  💾  Save to File  ", lambda: do_save(), color=ACCENT2).pack()


def show_results():
    global calculation_saved
    calculation_saved = False
    bal = sBal + credits - aSpent
    net = credits - aSpent

    result_rows["start"].config(   text=f"${sBal:.2f}",    fg=TEXT)
    result_rows["spent"].config(   text=f"${aSpent:.2f}",  fg=RED)
    result_rows["received"].config(text=f"${credits:.2f}", fg=ACCENT)
    result_rows["end"].config(     text=f"${bal:.2f}",     fg=TEXT)

    if net >= 0:
        result_rows["net"].config(text=f"+${net:.2f}", fg=ACCENT)
    else:
        result_rows["net"].config(text=f"-${-net:.2f}", fg=RED)

    result_rows["credits_count"].config(
        text=f"{num1} transaction{'s' if num1 != 1 else ''}", fg=ACCENT)
    result_rows["debits_count"].config(
        text=f"{num2} transaction{'s' if num2 != 1 else ''}", fg=RED)

    show_page("results")


def do_save():
    global calculation_saved, current_loaded_file

    if current_loaded_file:
        # File mode: ask overwrite same or new name
        overwrite = messagebox.askyesno(
            "Save",
            f"Overwrite the same file?\n'{os.path.basename(current_loaded_file)}'\n\n"
            "Click No to save as a new file."
        )
        if overwrite:
            write_file(current_loaded_file, sBal, current_amounts)
            calculation_saved = True
            messagebox.showinfo("Saved", f"Saved to {current_loaded_file}")
            return

    # Ask for new filename via dialog — opens directly in Calculations folder
    path = filedialog.asksaveasfilename(
        title="Save calculation",
        initialdir=CALC_DIR,
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    if not path:
        return   # user cancelled

    # Keep file inside Calculations folder if they didn't navigate away
    if not os.path.dirname(path).endswith(CALC_DIR):
        path = os.path.join(CALC_DIR, os.path.basename(path))

    write_file(path, sBal, current_amounts)
    current_loaded_file = path
    calculation_saved = True
    messagebox.showinfo("Saved", f"Saved to {path}")


# ── Recover from tmp ──────────────────────────────────────────────────────────
def do_recover():
    global sBal, current_amounts, current_loaded_file
    try:
        with open(TMP_FILE, 'r') as f:
            lines = f.readlines()
        tmp_sBal, tmp_amounts = load_amounts_from_lines(lines)
    except Exception:
        messagebox.showerror("Error", "Could not recover temporary data.")
        return
    reset_state()
    sBal = tmp_sBal
    current_amounts = tmp_amounts
    current_loaded_file = None
    process_amounts(current_amounts)
    delete_tmp()
    show_results()


# ── Start ─────────────────────────────────────────────────────────────────────
refresh_home()
root.mainloop()