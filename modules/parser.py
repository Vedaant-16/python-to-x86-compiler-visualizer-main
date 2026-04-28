from modules.lexer import tokenize_line
from modules.utils import (
    trim,
    get_indent_level,
    is_identifier,
    is_integer,
    is_arithmetic_operator,
    is_relational_operator,
    is_balanced_parentheses
)

UNSUPPORTED_KEYWORDS = {
    "while", "for", "def", "return", "class", "import",
    "and", "or", "not", "elif", "break", "continue"
}


def contains_unsupported_construct(tokens):
    for token in tokens:
        if token in UNSUPPORTED_KEYWORDS:
            return token
    return None


def is_valid_if_condition(tokens):
    if len(tokens) < 5:
        return False

    if tokens[0] != "if" or tokens[-1] != ":":
        return False

    condition_tokens = tokens[1:-1]

    rel_count = 0
    for t in condition_tokens:
        if is_relational_operator(t):
            rel_count += 1

    if rel_count != 1:
        return False

    if not is_balanced_parentheses(condition_tokens):
        return False

    return True


def is_valid_else(tokens):
    return len(tokens) == 2 and tokens[0] == "else" and tokens[1] == ":"


def is_valid_assignment(tokens):
    if len(tokens) < 3:
        return False

    if "=" not in tokens:
        return False

    eq_index = tokens.index("=")

    if eq_index != 1:
        return False

    if not is_identifier(tokens[0]):
        return False

    rhs = tokens[2:]

    if not rhs:
        return False

    if not is_balanced_parentheses(rhs):
        return False

    for token in rhs:
        if not (
            is_identifier(token)
            or is_integer(token)
            or is_arithmetic_operator(token)
            or token in {"(", ")"}
        ):
            return False

    prev_type = "START"

    for token in rhs:
        if is_identifier(token) or is_integer(token):
            current_type = "OPERAND"
        elif is_arithmetic_operator(token):
            current_type = "OPERATOR"
        elif token == "(":
            current_type = "LPAREN"
        elif token == ")":
            current_type = "RPAREN"
        else:
            current_type = "UNKNOWN"

        if prev_type == "START" and current_type in {"OPERATOR", "RPAREN"}:
            return False
        if prev_type == "OPERAND" and current_type == "OPERAND":
            return False
        if prev_type == "OPERAND" and current_type == "LPAREN":
            return False
        if prev_type == "RPAREN" and current_type == "OPERAND":
            return False
        if prev_type == "OPERATOR" and current_type in {"OPERATOR", "RPAREN"}:
            return False
        if prev_type == "LPAREN" and current_type in {"OPERATOR", "RPAREN"}:
            return False

        prev_type = current_type

    if prev_type in {"OPERATOR", "LPAREN"}:
        return False

    return True


def build_simple_parse_tree(line):
    clean = trim(line)
    tokens = tokenize_line(clean)

    if not tokens:
        return "EMPTY"

    if tokens[0] == "if":
        rel_index = -1

        for i in range(1, len(tokens) - 1):
            if is_relational_operator(tokens[i]):
                rel_index = i
                break

        if rel_index == -1:
            return "IF\n└── Invalid Condition"

        left_expr = " ".join(tokens[1:rel_index])
        rel_op = tokens[rel_index]
        right_expr = " ".join(tokens[rel_index + 1:-1])

        return (
            "IF\n"
            f"├── LEFT_EXPR: {left_expr}\n"
            f"├── REL_OP: {rel_op}\n"
            f"└── RIGHT_EXPR: {right_expr}"
        )

    elif tokens[0] == "else":
        return (
            "ELSE\n"
            "└── Block Start"
        )

    elif "=" in tokens:
        eq_index = tokens.index("=")
        lhs = tokens[0]
        rhs = " ".join(tokens[eq_index + 1:])

        return (
            "ASSIGN\n"
            f"├── LHS: {lhs}\n"
            f"└── RHS: {rhs}"
        )

    return "UNKNOWN"


def generate_parse_trees(lines):
    trees = []

    for line_index, raw_line in enumerate(lines, start=1):
        clean_line = trim(raw_line)

        if not clean_line:
            continue

        tree = build_simple_parse_tree(clean_line)

        trees.append(f"Line {line_index}:\n{tree}")

    return trees


def validate_syntax(lines):
    result = {
        "is_valid": True,
        "messages": [],
        "error_message": ""
    }

    indent_stack = []

    for line_index, raw_line in enumerate(lines, start=1):
        clean_line = trim(raw_line)

        if not clean_line:
            continue

        current_indent = get_indent_level(raw_line)
        tokens = tokenize_line(clean_line)

        if not tokens:
            continue

        unsupported = contains_unsupported_construct(tokens)
        if unsupported:
            result["is_valid"] = False
            result["error_message"] = f"Syntax Error (line {line_index}): Unsupported construct '{unsupported}'"
            return result

        if tokens[0] == "if":
            if not is_valid_if_condition(tokens):
                result["is_valid"] = False
                result["error_message"] = f"Syntax Error (line {line_index}): Invalid IF condition"
                return result

            indent_stack.append(current_indent)
            result["messages"].append(f"Line {line_index}: Valid If Statement")

        elif tokens[0] == "else":
            if not is_valid_else(tokens):
                result["is_valid"] = False
                result["error_message"] = f"Syntax Error (line {line_index}): Invalid ELSE statement"
                return result

            if not indent_stack:
                result["is_valid"] = False
                result["error_message"] = f"Syntax Error (line {line_index}): ELSE without matching IF"
                return result

            result["messages"].append(f"Line {line_index}: Valid Else Statement")

        else:
            if not is_valid_assignment(tokens):
                result["is_valid"] = False
                result["error_message"] = f"Syntax Error (line {line_index}): Invalid Assignment"
                return result

            result["messages"].append(f"Line {line_index}: Valid Assignment")

    return result