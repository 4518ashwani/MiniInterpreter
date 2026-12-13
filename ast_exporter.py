
# Custom Mini Program Interpreter
# Step 25: Export AST as a Graphviz DOT file

def export_ast_dot(ast, output_file="ast.dot"):
    """Export an AST as a Graphviz DOT graph."""

    lines = [
        "digraph AST {",
        '    graph [label="Abstract Syntax Tree", labelloc="t"];',
        '    node [shape=box, style="rounded"];',
        '    edge [arrowsize=0.7];',
    ]

    counter = 0

    def describe(node):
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

    def children(node):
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
            result = [node[1]] + node[2]
            if node[3]:
                result.append(("else", node[3]))
            return result
        if kind == "else":
            return node[1]
        if kind == "while":
            return [node[1]] + node[2]
        if kind == "unary":
            return [node[2]]
        if kind == "binary":
            return [node[2], node[3]]

        return []

    def add_node(node, parent_id=None):
        nonlocal counter

        node_id = counter
        counter += 1

        # Escape text for safe DOT labels.
        label = describe(node)
        label = (
            label.replace("\\", "\\\\")
                 .replace('"', '\\"')
                 .replace("\n", "\\n")
        )

        lines.append(f'    node{node_id} [label="{label}"];')

        if parent_id is not None:
            lines.append(f"    node{parent_id} -> node{node_id};")

        for child in children(node):
            add_node(child, node_id)

        return node_id

    add_node(ast, None)
    lines.append("}")

    with open(output_file, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")

    return output_file


if __name__ == "__main__":
    from lexer import tokenize
    from parser import Parser

    source = """
LET x = 10 + 5;
PRINT x;
"""

    tokens = tokenize(source)
    parser = Parser(tokens)
    ast = parser.parse_program()

    filename = export_ast_dot(ast)
    print(f"AST exported successfully: {filename}")
    print("Open ast.dot with a Graphviz-compatible viewer.")
