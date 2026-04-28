from modules.utils import (
    trim,
    is_identifier,
    is_keyword
)
from modules.lexer import tokenize_code

def analyze_semantics(lines):
    result = {"is_valid": True, "messages": [], "error_message": ""}
    assigned_vars = set()

    for i, raw_line in enumerate(lines):
        if not trim(raw_line):
            continue

        line_number = i + 1
        clean_line = trim(raw_line)
        tokens = tokenize_code([clean_line])

        token_values = [t["value"] for t in tokens]

        if not token_values:
            continue

        if token_values[0] == "if":
            for token in token_values[1:-1]:
                if is_identifier(token) and not is_keyword(token):
                    if token not in assigned_vars:
                        result["is_valid"] = False
                        result["error_message"] = (
                            f"Semantic Error (line {line_number}): Variable '{token}' used before assignment in condition"
                        )
                        return result

            result["messages"].append(f"Line {line_number}: IF condition is semantically valid")

        elif token_values[0] == "else":
            result["messages"].append(f"Line {line_number}: ELSE block is semantically valid")

        else:
            lhs = token_values[0]
            rhs_tokens = token_values[2:]

            for token in rhs_tokens:
                if is_identifier(token) and not is_keyword(token):
                    if token not in assigned_vars:
                        result["is_valid"] = False
                        result["error_message"] = (
                            f"Semantic Error (line {line_number}): Variable '{token}' used before assignment"
                        )
                        return result

            assigned_vars.add(lhs)
            result["messages"].append(f"Line {line_number}: Assignment is semantically valid")

    return result