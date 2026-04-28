from modules.utils import (
    is_arithmetic_operator,
    is_relational_operator,
    is_integer,
    is_identifier
)

def get_token_type(token):
    if token in {"if", "else"}:
        return "Keyword"
    elif token == "=":
        return "Assignment Operator"
    elif is_arithmetic_operator(token):
        return "Arithmetic Operator"
    elif is_relational_operator(token):
        return "Relational Operator"
    elif token in {":", "(", ")", ","}:
        return "Separator"
    elif is_integer(token):
        return "Integer Constant"
    elif is_identifier(token):
        return "Identifier / Variable"
    else:
        return "Unknown Token"

def tokenize_line(line):
    tokens = []
    current = ""
    i = 0

    while i < len(line):
        ch = line[i]

        if ch.isalnum() or ch == "_":
            current += ch
            i += 1
            continue

        if current:
            tokens.append(current)
            current = ""

        if ch.isspace():
            i += 1
            continue

        if ch in {">", "<", "=", "!"} and i + 1 < len(line) and line[i + 1] == "=":
            tokens.append(ch + "=")
            i += 2
            continue

        tokens.append(ch)
        i += 1

    if current:
        tokens.append(current)

    return tokens

def tokenize_code(lines):
    all_tokens = []

    for line_index, line in enumerate(lines, start=1):
        line_tokens = tokenize_line(line)

        for token_value in line_tokens:
            all_tokens.append({
                "value": token_value,
                "type": get_token_type(token_value),
                "line": line_index
            })

    return all_tokens

def format_tokens_for_display(tokens):
    output = []
    for t in tokens:
        output.append(f"Line {t['line']}: {t['value']} -> {t['type']}")
    return output