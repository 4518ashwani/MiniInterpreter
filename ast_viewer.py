
# Custom Mini Program Interpreter
# Step 23: Abstract Syntax Tree Viewer - Fixed Version

def describe_node(node):
    """Return a readable label for an AST node."""

    if not isinstance(node, tuple):
        return str(node)

    kind = node[0]

    if kind == "let":
        return f"LET {node[1]}"
    if kind == "print":
        return "PRINT"
    if kind == "if":
        return "IF"
    if kind == "while":
        return "WHILE"
    if kind == "else":
        return "ELSE"
    if kind == "number":
        return f"NUMBER {node[1]}"
    if kind == "string":
        return f"STRING {node[1]!r}"
    if kind == "variable":
        return f"VARIABLE {node[1]}"
    if kind == "unary":
        return f"UNARY {node[1]}"
    if kind == "binary":
        return f"BINARY {node[1]}"

    return str(kind).upper()


def get_children(node):
    """Return the child nodes of an AST node."""

    # The program and statement blocks are lists.
    if isinstance(node, list):
        return node

    if not isinstance(node, tuple):
        return []

    kind = node[0]

    if kind == "let":
        return [node[2]]

    if kind == "print":
        return [node[1]]

    if kind == "if":
        condition = node[1]
        then_block = node[2]
        else_block = node[3]

        children = [condition]
        children.extend(then_block)

        if else_block:
            children.append(("else", else_block))

        return children

    if kind == "else":
        return node[1]

    if kind == "while":
        return [node[1]] + node[2]

    if kind == "unary":
        return [node[2]]

    if kind == "binary":
        return [node[2], node[3]]

    return []


def format_ast(node):
    """Format the AST as a readable tree."""

    lines = ["PROGRAM"]
    children = get_children(node)

    def add_children(parent, prefix=""):
        children = get_children(parent)

        for index, child in enumerate(children):
            is_last = index == len(children) - 1

            connector = "└── " if is_last else "├── "
            lines.append(prefix + connector + describe_node(child))

            next_prefix = prefix + (
                "    " if is_last else "│   "
            )

            add_children(child, next_prefix)

    add_children(node)
    return "\n".join(lines)


if __name__ == "__main__":
    from lexer import tokenize
    from parser import Parser

    source = """
LET x = 10 + 5;
PRINT x;
"""

    try:
        tokens = tokenize(source)
        parser = Parser(tokens)
        ast = parser.parse_program()

        print(format_ast(ast))

    except SyntaxError as error:
        print(f"Error: {error}")
