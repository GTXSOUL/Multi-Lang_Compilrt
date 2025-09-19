# main.py - Entry Point for Punjabi/Greek Interpreter

import sys

# -----------------------------
# Detect Language Header
# -----------------------------
with open("input.txt", encoding="utf-8") as f:
    lines = f.readlines()
    if not lines:
        raise Exception("Input file is empty.")

    lang_line = lines[0].strip().lower()
    code = "".join(lines[1:])

# -----------------------------
# Route to the Appropriate Interpreter
# -----------------------------
if lang_line == "language: punjabi":
    from Interpreters.Pnjabi_interpreter import Lexer, Parser, Interpreter

    tokens = Lexer(code).tokenize()
    parser = Parser(tokens)
    ast = parser.parse()
    Interpreter().eval(ast)

elif lang_line == "language: greek":
    from Interpreters.Greek_interpreter import greek_lexer, Parser, Interpreter

    tokens = greek_lexer(code)
    parser = Parser(tokens)
    ast = parser.parse()
    Interpreter().eval(ast)

else:
    raise Exception(f"Unsupported language header: '{lang_line}'")
