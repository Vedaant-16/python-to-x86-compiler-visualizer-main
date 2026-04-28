from modules.utils import is_arithmetic_operator


def split_line_by_space(line):
    return line.split()


def is_label(line):
    return line.endswith(":")


def jump_for_rel_op(op):
    mapping = {
        "<=": "JLE",
        ">=": "JGE",
        "<": "JL",
        ">": "JG",
        "==": "JE",
        "!=": "JNE"
    }
    return mapping.get(op, "JMP")


def generate_assembly(tac_lines):
    assembly = []

    for line in tac_lines:
        parts = split_line_by_space(line)

        if not parts:
            continue

        if is_label(line):
            assembly.append(line)
            continue

        if parts[0] == "goto" and len(parts) == 2:
            assembly.append(f"JMP {parts[1]}")
            continue

        if parts[0] == "if" and len(parts) == 6:
            left = parts[1]
            rel_op = parts[2]
            right = parts[3]
            label = parts[5]

            assembly.append(f"MOV AX, {left}")
            assembly.append(f"CMP AX, {right}")
            assembly.append(f"{jump_for_rel_op(rel_op)} {label}")
            continue

        if len(parts) == 3 and parts[1] == "=":
            lhs = parts[0]
            rhs = parts[2]

            assembly.append(f"MOV AX, {rhs}")
            assembly.append(f"MOV {lhs}, AX")
            continue

        if len(parts) == 5 and parts[1] == "=" and is_arithmetic_operator(parts[3]):
            lhs = parts[0]
            a = parts[2]
            op = parts[3]
            b = parts[4]

            assembly.append(f"MOV AX, {a}")

            if op == "+":
                assembly.append(f"ADD AX, {b}")
            elif op == "-":
                assembly.append(f"SUB AX, {b}")
            elif op == "*":
                assembly.append(f"MUL AX, {b}")
            elif op == "/":
                assembly.append(f"DIV AX, {b}")
            elif op == "%":
                assembly.append(f"MOD AX, {b}")

            assembly.append(f"MOV {lhs}, AX")
            continue

        assembly.append(f"; Unsupported TAC line: {line}")

    if not assembly:
        assembly.append("; No assembly generated.")

    return assembly