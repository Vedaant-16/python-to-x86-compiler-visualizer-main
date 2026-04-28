from modules.utils import is_arithmetic_operator, is_integer, is_identifier


def split_line_by_space(line):
    return line.split()


def is_pure_assignment(parts):
    return len(parts) == 3 and parts[1] == "="


def is_binary_expr(parts):
    return len(parts) == 5 and parts[1] == "=" and is_arithmetic_operator(parts[3])


def is_label(line):
    return line.endswith(":")


def is_control_line(parts):
    return bool(parts) and parts[0] in {"if", "goto"}


def try_fold(parts):
    if not is_binary_expr(parts):
        return None, None

    lhs, _, a, op, b = parts

    if not (is_integer(a) and is_integer(b)):
        return None, None

    x = int(a)
    y = int(b)

    if op == "+":
        value = x + y
    elif op == "-":
        value = x - y
    elif op == "*":
        value = x * y
    elif op == "/":
        if y == 0:
            return None, None
        value = x // y
    elif op == "%":
        if y == 0:
            return None, None
        value = x % y
    else:
        return None, None

    folded_line = f"{lhs} = {value}"
    log_line = f"Constant Folding: {a} {op} {b} -> {value}"

    return folded_line, log_line


def optimize_tac(tac_lines):
    optimized = []
    logs = []
    const_map = {}
    after_first_pass = []

    for line in tac_lines:
        parts = split_line_by_space(line)

        if not parts:
            after_first_pass.append(line)
            continue

        if is_label(line) or is_control_line(parts):
            after_first_pass.append(line)
            continue

        replaced = parts[:]

        for i in range(len(replaced)):
            if replaced[i] in const_map:
                if not (i == 0 and len(replaced) >= 2 and replaced[1] == "="):
                    logs.append(f"Constant Propagation: Replaced {replaced[i]} with {const_map[replaced[i]]}")
                    replaced[i] = const_map[replaced[i]]

        folded_line, log_line = try_fold(replaced)

        if folded_line:
            after_first_pass.append(folded_line)
            logs.append(log_line)

            folded_parts = split_line_by_space(folded_line)
            if is_pure_assignment(folded_parts) and is_integer(folded_parts[2]):
                const_map[folded_parts[0]] = folded_parts[2]

            continue

        rebuilt_line = " ".join(replaced)
        after_first_pass.append(rebuilt_line)

        if is_pure_assignment(replaced) and is_integer(replaced[2]):
            const_map[replaced[0]] = replaced[2]
        elif len(replaced) >= 2 and replaced[1] == "=":
            if replaced[0] in const_map:
                del const_map[replaced[0]]

    used_vars = set()

    for line in reversed(after_first_pass):
        parts = split_line_by_space(line)

        if not parts or is_label(line):
            continue

        if parts[0] == "if" and len(parts) >= 6:
            if is_identifier(parts[1]) or parts[1].startswith("t"):
                used_vars.add(parts[1])
            if is_identifier(parts[3]) or parts[3].startswith("t"):
                used_vars.add(parts[3])
            continue

        if parts[0] == "goto":
            continue

        if len(parts) >= 3 and parts[1] == "=":
            for token in parts[2:]:
                if is_identifier(token) or token.startswith("t"):
                    used_vars.add(token)

    for line in after_first_pass:
        parts = split_line_by_space(line)

        if not parts:
            optimized.append(line)
            continue

        if is_label(line) or is_control_line(parts):
            optimized.append(line)
            continue

        if len(parts) >= 3 and parts[1] == "=":
            lhs = parts[0]

            if lhs.startswith("t") and lhs not in used_vars:
                logs.append(f"Dead Code Elimination: Removed unused temporary {lhs}")
                continue

        optimized.append(line)

    if not logs:
        logs.append("No optimizations applied.")

    return {
        "optimized_tac": optimized,
        "optimization_log": logs
    }