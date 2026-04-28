import re

def trim(s):
    return s.strip()

def get_indent_level(line):
    spaces = 0
    for ch in line:
        if ch == ' ':
            spaces += 1
        elif ch == '\t':
            spaces += 4
        else:
            break
    return spaces // 4

def is_identifier(token):
    return re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', token) is not None

def is_integer(token):
    return token.isdigit()

def is_keyword(token):
    return token in {"if", "else"}

def is_supported_keyword(token):
    return token in {"if", "else"}

def is_arithmetic_operator(token):
    return token in {"+", "-", "*", "/", "%"}

def is_relational_operator(token):
    return token in {">", "<", ">=", "<=", "==", "!="}

def is_separator(token):
    return token in {":", "(", ")", ","}

def is_operator_token(token):
    return is_arithmetic_operator(token) or is_relational_operator(token)

def get_precedence(op):
    if op in {"*", "/", "%"}:
        return 2
    if op in {"+", "-"}:
        return 1
    return 0

def is_balanced_parentheses(tokens):
    stack = []
    for token in tokens:
        if token == "(":
            stack.append(token)
        elif token == ")":
            if not stack:
                return False
            stack.pop()
    return len(stack) == 0

def reverse_rel_op(op):
    mapping = {
        ">": "<=",
        "<": ">=",
        ">=": "<",
        "<=": ">",
        "==": "!=",
        "!=": "=="
    }
    return mapping.get(op, op)