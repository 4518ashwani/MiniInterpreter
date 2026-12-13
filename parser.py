
# Custom Mini Program Interpreter
# Step 17: Parser with Exact Line-Number Error Reporting

from lexer import tokenize


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        token = self.current()

        if token[0] != "EOF":
            self.pos += 1

        return token

    def error(self, message):
        token = self.current()
        line = getattr(token, "line", None)

        if line is not None:
            location = f"Line {line}"
        else:
            location = f"token position {self.pos}"

        raise SyntaxError(
            f"Syntax Error at {location}: "
            f"{message}. Found {token}"
        )

    def expect(self, token_type, value=None):
        token = self.current()

        if token[0] != token_type:
            self.error(f"Expected {token_type}")

        if value is not None and token[1] != value:
            self.error(f"Expected {value!r}")

        return self.advance()

    def parse_program(self):
        statements = []

        while self.current()[0] != "EOF":
            old_pos = self.pos
            statements.append(self.parse_statement())

            if self.pos == old_pos:
                self.error("Parser could not advance")

        self.expect("EOF")
        return statements

    def parse_block(self):
        self.expect("LBRACE")
        statements = []

        while self.current()[0] not in ("RBRACE", "EOF"):
            old_pos = self.pos
            statements.append(self.parse_statement())

            if self.pos == old_pos:
                self.error("Parser could not advance")

        self.expect("RBRACE")
        return statements

    def parse_statement(self):
        token = self.current()

        # LET name = expression;
        if token == ("KEYWORD", "LET"):
            self.advance()

            name = self.expect("IDENTIFIER")[1]
            self.expect("ASSIGN")
            expression = self.parse_expression()
            self.expect("SEMICOLON")

            return ("let", name, expression)

        # PRINT expression;
        if token == ("KEYWORD", "PRINT"):
            self.advance()

            expression = self.parse_expression()
            self.expect("SEMICOLON")

            return ("print", expression)

        # IF condition { ... } ELSE { ... }
        if token == ("KEYWORD", "IF"):
            self.advance()

            condition = self.parse_expression()
            then_block = self.parse_block()
            else_block = []

            if self.current() == ("KEYWORD", "ELSE"):
                self.advance()
                else_block = self.parse_block()

            return ("if", condition, then_block, else_block)

        # WHILE condition { ... }
        if token == ("KEYWORD", "WHILE"):
            self.advance()

            condition = self.parse_expression()
            body = self.parse_block()

            return ("while", condition, body)

        self.error("Expected LET, PRINT, IF, or WHILE statement")

    # Comparison operators
    def parse_expression(self):
        return self.parse_comparison()

    def parse_comparison(self):
        node = self.parse_addition()

        comparison_operators = {
            "==", "!=", "<", "<=", ">", ">="
        }

        while True:
            token = self.current()

            if token[0] in ("LESS_THAN", "GREATER_THAN"):
                operator = self.advance()[1]

            elif (
                token[0] == "OPERATOR"
                and token[1] in comparison_operators
            ):
                operator = self.advance()[1]

            else:
                break

            right = self.parse_addition()
            node = ("binary", operator, node, right)

        return node

    # Addition and subtraction
    def parse_addition(self):
        node = self.parse_term()

        while self.current()[0] in ("PLUS", "MINUS"):
            operator = self.advance()[1]
            right = self.parse_term()
            node = ("binary", operator, node, right)

        return node

    # Multiplication and division
    def parse_term(self):
        node = self.parse_factor()

        while self.current()[0] in ("MULTIPLY", "DIVIDE"):
            operator = self.advance()[1]
            right = self.parse_factor()
            node = ("binary", operator, node, right)

        return node

    # Numbers, strings, variables, parentheses and negative numbers
    def parse_factor(self):
        token = self.current()

        if token[0] == "NUMBER":
            self.advance()
            return ("number", int(token[1]))

        if token[0] == "STRING":
            self.advance()
            return ("string", token[1])

        if token[0] == "IDENTIFIER":
            self.advance()
            return ("variable", token[1])

        if token[0] == "LPAREN":
            self.advance()
            node = self.parse_expression()
            self.expect("RPAREN")
            return node

        if token[0] == "MINUS":
            self.advance()
            return ("unary", "-", self.parse_factor())

        self.error(
            "Expected a number, string, variable, or parentheses"
        )


if __name__ == "__main__":
    source = """
LET age = 20

PRINT age;
"""

    try:
        tokens = tokenize(source)
        parser = Parser(tokens)
        ast = parser.parse_program()

        print("Parser successful!")
        print("\nAbstract Syntax Tree:")
        print(ast)

    except SyntaxError as error:
        print(error)
