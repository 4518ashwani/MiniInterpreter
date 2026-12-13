
# Custom Mini Program Interpreter
# Step 18: Improved Semantic Analyzer

class SemanticAnalyzer:
    def __init__(self):
        self.declared_variables = set()

    def analyze(self, statements):
        for statement in statements:
            self.check_statement(statement)

    def semantic_error(self, message, line=None):
        if line is not None:
            raise NameError(
                f"Semantic Error at Line {line}: {message}"
            )

        raise NameError(f"Semantic Error: {message}")

    def check_statement(self, statement):
        statement_type = statement[0]

        # LET name = expression;
        if statement_type == "let":
            name = statement[1]
            expression = statement[2]

            # A variable must be declared only after its
            # initialization expression has been checked.
            self.check_expression(expression)
            self.declared_variables.add(name)

        # PRINT expression;
        elif statement_type == "print":
            self.check_expression(statement[1])

        # IF condition { ... } ELSE { ... }
        elif statement_type == "if":
            condition = statement[1]
            then_block = statement[2]
            else_block = statement[3]

            self.check_expression(condition)

            self.analyze(then_block)
            self.analyze(else_block)

        # WHILE condition { ... }
        elif statement_type == "while":
            condition = statement[1]
            body = statement[2]

            self.check_expression(condition)
            self.analyze(body)

        else:
            raise ValueError(
                f"Unknown statement type: {statement_type}"
            )

    def check_expression(self, node):
        node_type = node[0]

        # Numbers and strings need no variable checks
        if node_type in ("number", "string"):
            return

        # Variable must be declared before use
        if node_type == "variable":
            name = node[1]

            if name not in self.declared_variables:
                self.semantic_error(
                    f"Variable '{name}' used before declaration"
                )

        # Unary expression, such as -x
        elif node_type == "unary":
            self.check_expression(node[2])

        # Binary expression, such as x + y
        elif node_type == "binary":
            self.check_expression(node[2])
            self.check_expression(node[3])

        else:
            raise ValueError(
                f"Unknown expression type: {node_type}"
            )


# Test the semantic analyzer
if __name__ == "__main__":
    from lexer import tokenize
    from parser import Parser

    source = """
LET age = 20;

IF age >= 18 {
    PRINT "Adult";
} ELSE {
    PRINT "Minor";
}

WHILE age < 23 {
    PRINT age;
    LET age = age + 1;
}
"""

    try:
        tokens = tokenize(source)
        parser = Parser(tokens)
        ast = parser.parse_program()

        analyzer = SemanticAnalyzer()
        analyzer.analyze(ast)

        print("Semantic analysis successful!")

    except (SyntaxError, NameError, ValueError) as error:
        print(error)
