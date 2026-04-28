from modules.utils import (
    trim,
    get_indent_level,
    is_identifier,
    is_integer,
    is_arithmetic_operator,
    is_relational_operator,
    get_precedence,
    reverse_rel_op
)
from modules.lexer import tokenize_line

temp_counter = 1
label_counter = 1


def new_temp():
    global temp_counter
    value = f"t{temp_counter}"
    temp_counter += 1
    return value


def new_label():
    global label_counter
    value = f"L{label_counter}"
    label_counter += 1
    return value


def infix_to_postfix(tokens):
    output = []
    ops = []

    for token in tokens:
        if is_identifier(token) or is_integer(token):
            output.append(token)

        elif token == "(":
            ops.append(token)

        elif token == ")":
            while ops and ops[-1] != "(":
                output.append(ops.pop())
            if ops and ops[-1] == "(":
                ops.pop()

        elif is_arithmetic_operator(token):
            while ops and ops[-1] != "(" and get_precedence(ops[-1]) >= get_precedence(token):
                output.append(ops.pop())
            ops.append(token)

    while ops:
        output.append(ops.pop())

    return output


def generate_expression_tac(expr_tokens, tac_lines):
    postfix = infix_to_postfix(expr_tokens)
    st = []

    for token in postfix:
        if is_identifier(token) or is_integer(token):
            st.append(token)

        elif is_arithmetic_operator(token):
            if len(st) < 2:
                return ""

            right = st.pop()
            left = st.pop()

            temp = new_temp()
            tac_lines.append(f"{temp} = {left} {token} {right}")
            st.append(temp)

    if not st:
        return ""

    return st.pop()


def split_condition(tokens):
    rel_index = -1
    rel_op = ""

    for i in range(1, len(tokens) - 1):
        if is_relational_operator(tokens[i]):
            rel_index = i
            rel_op = tokens[i]
            break

    if rel_index == -1:
        return None, None, None

    left_expr = tokens[1:rel_index]
    right_expr = tokens[rel_index + 1:-1]

    return left_expr, rel_op, right_expr


def generate_tac(lines):
    result = {
        "is_valid": True,
        "tac_lines": [],
        "error_message": ""
    }

    global temp_counter, label_counter
    temp_counter = 1
    label_counter = 1

    if_stack = []

    for i, raw_line in enumerate(lines, start=1):
        if not trim(raw_line):
            continue

        current_indent = get_indent_level(raw_line)
        clean_line = trim(raw_line)
        tokens = tokenize_line(clean_line)

        while if_stack and current_indent < if_stack[-1]["indent"]:
            ctx = if_stack.pop()

            if ctx["has_else"]:
                result["tac_lines"].append(f"{ctx['end_label']}:")
            else:
                result["tac_lines"].append(f"{ctx['false_label']}:")

        if not tokens:
            continue

        if tokens[0] == "if":
            left_expr, rel_op, right_expr = split_condition(tokens)

            if left_expr is None or right_expr is None:
                result["is_valid"] = False
                result["error_message"] = f"TAC Generation Error (line {i}): Invalid IF condition"
                return result

            left_val = generate_expression_tac(left_expr, result["tac_lines"])
            right_val = generate_expression_tac(right_expr, result["tac_lines"])

            if not left_val or not right_val:
                result["is_valid"] = False
                result["error_message"] = f"TAC Generation Error (line {i}): Could not generate TAC for IF condition"
                return result

            false_label = new_label()
            end_label = new_label()

            result["tac_lines"].append(
                f"if {left_val} {reverse_rel_op(rel_op)} {right_val} goto {false_label}"
            )

            if_stack.append({
                "indent": current_indent,
                "false_label": false_label,
                "end_label": end_label,
                "has_else": False
            })

        elif tokens[0] == "else":
            if not if_stack:
                result["is_valid"] = False
                result["error_message"] = f"TAC Generation Error (line {i}): else without matching if"
                return result

            ctx = if_stack.pop()

            result["tac_lines"].append(f"goto {ctx['end_label']}")
            result["tac_lines"].append(f"{ctx['false_label']}:")

            ctx["has_else"] = True
            if_stack.append(ctx)

        else:
            if len(tokens) < 3 or tokens[1] != "=":
                result["is_valid"] = False
                result["error_message"] = f"TAC Generation Error (line {i}): Unsupported assignment format"
                return result

            lhs = tokens[0]
            rhs = tokens[2:]

            rhs_result = generate_expression_tac(rhs, result["tac_lines"])

            if not rhs_result:
                result["is_valid"] = False
                result["error_message"] = f"TAC Generation Error (line {i}): Could not generate TAC for expression"
                return result

            result["tac_lines"].append(f"{lhs} = {rhs_result}")

    while if_stack:
        ctx = if_stack.pop()

        if ctx["has_else"]:
            result["tac_lines"].append(f"{ctx['end_label']}:")
        else:
            result["tac_lines"].append(f"{ctx['false_label']}:")

    return result