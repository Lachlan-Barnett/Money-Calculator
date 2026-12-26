import re
import os
import sys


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


while True:
    print("=======================")
    print(" Number Calculator V1.0")
    print("=======================")
    print("Type 'exit' at any time to quit.")
    print()

    equation = input("Enter your calculation: ")
    print()

    if equation.lower() == 'exit':
        print("Goodbye!")
        os.system("taskkill /F /PID " + str(os.getpid()))
        sys.exit()

    operators = ['+', '-', '/', '*', '^', '~', '(', ')']
    has_operator = any(op in equation for op in operators)
    has_digit = any(c.isdigit() for c in equation)

    if not has_operator or not has_digit:
        print("Invalid input, exiting.")
        os.system("taskkill /F /PID " + str(os.getpid()))
        break

    try:
        tokens = re.split(r'(\+|-|\*|/|\^|~|\(|\))', equation)
        tokens = [t.strip() for t in tokens if t.strip()]
        tokens = [float(t) if t not in '+-*/^~()' else t for t in tokens]

        # Pass 1 — handle brackets
        divide_by_zero = False
        while '(' in tokens:
            open_i = None
            for i, t in enumerate(tokens):
                if t == '(':
                    open_i = i
                elif t == ')' and open_i is not None:
                    inner = tokens[open_i + 1 : i]
                    sub_result = evaluate(inner)
                    if sub_result is None:
                        print("Error: Can't divide by zero.")
                        divide_by_zero = True
                        break
                    tokens[open_i : i + 1] = [sub_result]
                    break
            if divide_by_zero:
                break

        if divide_by_zero:
            print()
            continue

        # Pass 2 — handle ^ and ~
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

        # Pass 3 — handle * and /
        i = 0
        divide_by_zero = False
        while i < len(tokens):
            if tokens[i] == '*':
                result = tokens[i - 1] * tokens[i + 1]
                tokens[i - 1 : i + 2] = [result]
            elif tokens[i] == '/':
                if tokens[i + 1] == 0:
                    print("Error: Can't divide by zero.")
                    divide_by_zero = True
                    break
                result = tokens[i - 1] / tokens[i + 1]
                tokens[i - 1 : i + 2] = [result]
            else:
                i += 1

        if divide_by_zero:
            print()
            continue

        # Pass 4 — handle + and -
        total = tokens[0]
        i = 1
        while i < len(tokens):
            if tokens[i] == '+':
                total += tokens[i + 1]
            elif tokens[i] == '-':
                total -= tokens[i + 1]
            i += 2

        print(f"= {total}")

    except (ValueError, IndexError):
        print("Invalid input, exiting.")
        os.system("taskkill /F /PID " + str(os.getpid()))
        break

    print()