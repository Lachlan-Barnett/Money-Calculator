import os
import sys

CALC_DIR        = "Calculations"
TMP_RESULTS     = os.path.join(CALC_DIR, "tmp_results.txt")
TMP_AUTO_SAVE   = os.path.join(CALC_DIR, "tmp_auto_save.txt")

os.makedirs(CALC_DIR, exist_ok=True)

# ── Global state ──────────────────────────────────────────────────────────────
sBal    = 0.0
aSpent  = 0.0
credits = 0.0
num1    = 0
num2    = 0


def reset_state():
    global sBal, aSpent, credits, num1, num2
    sBal = aSpent = credits = 0.0
    num1 = num2 = 0


def credit(amount):
    global credits
    credits += amount


def spent(amount):
    global aSpent
    aSpent += amount


def process_amount(a):
    global num1, num2
    if a > 0:
        credit(a)
        num1 += 1
    elif a < 0:
        spent(-a)
        num2 += 1


# ── Input wrapper ─────────────────────────────────────────────────────────────
def get_input(prompt=""):
    val = input(prompt).strip()
    if val.lower() == "exit":
        delete_tmp_results()
        print("\nGoodbye!")
        os.system("taskkill /F /PID " + str(os.getpid()))
        sys.exit()
    return val


def get_float_input(prompt=""):
    while True:
        val = get_input(prompt)
        try:
            return float(val)
        except ValueError:
            print("Please enter a valid number or type 'exit' to quit.")


# ── File helpers ──────────────────────────────────────────────────────────────
def build_progress_lines(current_bal, all_amounts):
    lines = [f"current balance: {current_bal}\n"]
    for a in all_amounts:
        lines.append(f"{a}\n")
    lines.append("0\n")
    return lines


def build_file_lines(current_bal, all_amounts):
    starting_bal = current_bal - credits + aSpent
    net = credits - aSpent

    lines = build_progress_lines(current_bal, all_amounts)

    lines.append("\n--- Results ---\n")
    lines.append(f"Current balance: ${current_bal:.2f}\n")
    lines.append(f"Total spent:     ${aSpent:.2f}\n")
    lines.append(f"Total received:  ${credits:.2f}\n")
    lines.append(f"Started with:    ${starting_bal:.2f}\n")

    if net >= 0:
        lines.append(f"You are up:      ${net:.2f}\n")
    else:
        lines.append(f"You are down:    ${-net:.2f}\n")

    lines.append(f"Credits:         {num1} time{'s' if num1 != 1 else ''}\n")
    lines.append(f"Debits:          {num2} time{'s' if num2 != 1 else ''}\n")

    return lines


def write_file(filepath, current_bal, all_amounts):
    with open(filepath, 'w') as f:
        f.writelines(build_file_lines(current_bal, all_amounts))
    print(f"Saved to {filepath}.")


def auto_save_progress(filepath, current_bal, all_amounts):
    with open(filepath, 'w') as f:
        f.writelines(build_progress_lines(current_bal, all_amounts))


def save_tmp_results(current_bal, all_amounts):
    with open(TMP_RESULTS, 'w') as f:
        f.writelines(build_file_lines(current_bal, all_amounts))


def delete_tmp_results():
    if os.path.exists(TMP_RESULTS):
        os.remove(TMP_RESULTS)


def delete_auto_save():
    if os.path.exists(TMP_AUTO_SAVE):
        os.remove(TMP_AUTO_SAVE)


def load_amounts_from_lines(lines):
    clean = []

    for line in lines:
        if line.strip() == "--- Results ---":
            break
        clean.append(line)

    current_bal = float(clean[0].split(":")[1].strip())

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

    return current_bal, all_amounts


def print_existing_amounts(all_amounts):
    print()
    print("Current transactions in this file:")
    print("-----------------------------------")

    for i, a in enumerate(all_amounts, 1):
        if a > 0:
            print(f"  {i}. + ${a:.2f}")
        else:
            print(f"  {i}. - ${-a:.2f}")

    print("-----------------------------------")
    print("You can now add new amounts below.")
    print()


# ── Print results ─────────────────────────────────────────────────────────────
def print_results(current_bal):
    starting_bal = current_bal - credits + aSpent
    net = credits - aSpent

    print()
    print(f"Your current balance is: ${current_bal:.2f}")
    print(f"You have spent:          ${aSpent:.2f}")
    print(f"You have received:       ${credits:.2f}")
    print(f"You started with:        ${starting_bal:.2f}")

    if net >= 0:
        print(f"You are up:              ${net:.2f}")
    else:
        print(f"You are down:            ${-net:.2f}")

    print(f"You have received credits: {num1} times")
    print(f"You have spent money:      {num2} times")


# ── Save prompts ──────────────────────────────────────────────────────────────
def get_save_filename(existing_file=None):
    if existing_file:
        while True:
            ans = get_input(
                f"Overwrite the same file '{os.path.basename(existing_file)}'? (y/n/back): "
            ).lower()

            if ans == 'back':
                return None
            elif ans == 'y':
                return existing_file
            elif ans == 'n':
                break
            else:
                print("Please enter y, n, or back.")

    while True:
        name = get_input("Enter file name (e.g. mydata.txt) or type 'back': ")

        if name.lower() == 'back':
            return None

        filepath = os.path.join(CALC_DIR, name)

        if os.path.exists(filepath):
            while True:
                ow = get_input(
                    f"File '{name}' already exists. Overwrite? (y/n/back): "
                ).lower()

                if ow == 'back':
                    break
                elif ow == 'y':
                    return filepath
                elif ow == 'n':
                    print("Going back to filename entry.")
                    break
                else:
                    print("Please enter y, n, or back.")
        else:
            return filepath


def prompt_save(current_bal, all_amounts, loaded_file=None):
    while True:
        ans = get_input(
            "\nWould you like to save this data to a file? (y/n/back): "
        ).lower()

        if ans == 'back':
            print()
            print_results(current_bal)
            continue

        elif ans == 'n':
            save_tmp_results(current_bal, all_amounts)
            print("(Data temporarily saved — type 'back' at the next prompt to recover it.)")
            return False

        elif ans == 'y':
            filepath = get_save_filename(existing_file=loaded_file)

            if filepath is None:
                continue

            write_file(filepath, current_bal, all_amounts)
            return True

        else:
            print("Please enter y, n, or back.")


# ── Recover from tmp_results ──────────────────────────────────────────────────
def recover_tmp_results():
    global sBal, aSpent, credits, num1, num2

    try:
        with open(TMP_RESULTS, 'r') as f:
            lines = f.readlines()

        tmp_sBal, tmp_amounts = load_amounts_from_lines(lines)

    except Exception:
        print("Could not recover temporary data.")
        return

    reset_state()

    sBal = tmp_sBal

    for a in tmp_amounts:
        process_amount(a)

    print("\n--- Recovered last calculation ---")
    print_results(sBal)

    prompt_save(sBal, tmp_amounts)

    delete_tmp_results()


# ══════════════════════════════════════════════════════════════════════════════
# Main loop
# ══════════════════════════════════════════════════════════════════════════════
while True:
    reset_state()
    delete_tmp_results()

    # Check for previous auto-save
    if os.path.exists(TMP_AUTO_SAVE):

        print("A previous session was found.")

        ans = get_input(
            "Would you like to load it and continue? (y/n): "
        ).lower()

        print()

        if ans == 'y':

            try:
                with open(TMP_AUTO_SAVE, 'r') as f:
                    lines = f.readlines()

                sBal, all_amounts = load_amounts_from_lines(lines)

                print(
                    f"Loaded — Current balance: ${sBal:.2f}, "
                    f"{len(all_amounts)} transaction(s)."
                )

                print()
                print("What would you like to do?")
                print("1. Calculate as-is")
                print("2. Add more amounts first")
                print()

                file_choice = get_input("").strip()

                print()

                if file_choice == "2":

                    print_existing_amounts(all_amounts)

                    print("Enter a 0 when done adding amounts.")
                    print()

                    while True:
                        a = get_float_input(
                            "Amount credited or spent (negative value): "
                        )

                        if a == 0:
                            break

                        all_amounts.append(a)

                        auto_save_progress(
                            TMP_AUTO_SAVE,
                            sBal,
                            all_amounts
                        )

                for a in all_amounts:
                    process_amount(a)

                print_results(sBal)

                prompt_save(sBal, all_amounts)

                delete_auto_save()

                again = get_input(
                    "\nPress 1 to start again, Enter to exit, "
                    "or 'back' to recover last calculation: "
                ).lower()

                if again == 'back':

                    if os.path.exists(TMP_RESULTS):
                        recover_tmp_results()
                    else:
                        print("No temporary data to recover.")

                    again = get_input(
                        "\nPress 1 to start again or Enter to exit: "
                    ).lower()

                if again != "1":
                    delete_tmp_results()
                    os.system("taskkill /F /PID " + str(os.getpid()))
                    break

                continue

            except Exception:
                print("Could not load previous session. Starting fresh.")
                delete_auto_save()

        else:
            delete_auto_save()

    print("=======================")
    print(" Money Calculator V3.0")
    print("=======================")
    print("Type 'exit' at any time to quit.")
    print()
    print("How would you like to enter data?")
    print("1. Manual input")
    print("2. Read from file")
    print()

    choice = get_input("")

    print()

    # ── Manual input ──────────────────────────────────────────────────────────
    if choice == "1":

        sBal = get_float_input(
            "Please enter your current balance: "
        )

        print()
        print("Enter a 0 to calculate results.")
        print()

        all_amounts = []

        while True:

            a = get_float_input(
                "Amount credited or spent (negative value): "
            )

            if a == 0:
                break

            all_amounts.append(a)

            process_amount(a)

            auto_save_progress(
                TMP_AUTO_SAVE,
                sBal,
                all_amounts
            )

        delete_auto_save()

        print_results(sBal)

        prompt_save(sBal, all_amounts)

    # ── File input ────────────────────────────────────────────────────────────
    elif choice == "2":

        filename = get_input(
            "Enter file name (e.g. mydata.txt): "
        )

        print()

        filepath = os.path.join(CALC_DIR, filename)

        if not os.path.exists(filepath):
            filepath = filename

        try:
            with open(filepath, 'r') as f:
                lines = f.readlines()

        except FileNotFoundError:
            print(
                f"File '{filename}' not found. "
                f"Please check the name and try again."
            )
            continue

        try:
            sBal, all_amounts = load_amounts_from_lines(lines)

        except (IndexError, ValueError):
            print(
                "Invalid file format. "
                "First line must be: current balance: 1234.56"
            )
            continue

        print(f"Current balance: ${sBal:.2f}")
        print(f"Loaded {len(all_amounts)} existing transaction(s).")

        print()
        print("What would you like to do?")
        print("1. Calculate as-is")
        print("2. Add more amounts first")
        print()

        file_choice = get_input("")

        print()

        if file_choice == "2":

            print_existing_amounts(all_amounts)

            print("Enter a 0 when done adding amounts.")
            print()

            while True:

                a = get_float_input(
                    "Amount credited or spent (negative value): "
                )

                if a == 0:
                    break

                all_amounts.append(a)

                auto_save_progress(
                    TMP_AUTO_SAVE,
                    sBal,
                    all_amounts
                )

            delete_auto_save()

        for a in all_amounts:
            process_amount(a)

        print_results(sBal)

        prompt_save(sBal, all_amounts, loaded_file=filepath)

    # ── Invalid ───────────────────────────────────────────────────────────────
    else:
        print("Invalid choice, exiting.")
        os.system("taskkill /F /PID " + str(os.getpid()))
        break

    again = get_input(
        "\nPress 1 to start again, Enter to exit, "
        "or 'back' to recover last calculation: "
    ).lower()

    if again == 'back':

        if os.path.exists(TMP_RESULTS):
            recover_tmp_results()
        else:
            print("No temporary data to recover.")

        again = get_input(
            "\nPress 1 to start again or Enter to exit: "
        ).lower()

    if again != "1":
        delete_tmp_results()
        delete_auto_save()
        os.system("taskkill /F /PID " + str(os.getpid()))
        break