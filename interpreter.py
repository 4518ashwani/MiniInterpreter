
from lexer import tokenize
from parser import Parser


class Interpreter:
    def __init__(self):
        # Stores variable names and their values
        self.variables = {}

    def show_symbol_table(self):
        """Display all variables and their current values."""
        print("\n--- SYMBOL TABLE ---")

        if not self.variables:
            print("No variables declared.")
            return

        print(f"{'Variable':<20} {'Value':<20}")
        print("-" * 40)

        for name, value in self.variables.items():
            print(f"{name:<20} {str(value):<20}")

    def evaluate(self, expression):
        """Evaluate an expression and return its value."""
        kind = expression[0]

        if kind == "number":
            return expression[1]

        if kind == "string":
            return expression[1]

        if kind == "variable":
            name = expression[1]

            if name not in self.variables:
                raise NameError(
                    f"Undefined variable: '{name}'"
                )

            return self.variables[name]

        if kind == "unary":
            operator = expression[1]
            value = self.evaluate(expression[2])

            if operator == "-":
                if not isinstance(value, (int, float)):
                    raise TypeError(
                        "Unary minus requires a number."
                    )
                return -value

        if kind == "binary":
            operator = expression[1]
            left = self.evaluate(expression[2])
            right = self.evaluate(expression[3])

            # Arithmetic operators
            if operator == "+":
                if isinstance(left, str) and isinstance(right, str):
                    return left + right

                if (
                    isinstance(left, (int, float))
                    and isinstance(right, (int, float))
                ):
                    return left + right

                raise TypeError(
                    "Addition requires two numbers or two strings."
                )

            if operator == "-":
                self.check_numbers(left, right, operator)
                return left - right

            if operator == "*":
                self.check_numbers(left, right, operator)
                return left * right

            if operator == "/":
                self.check_numbers(left, right, operator)

                if right == 0:
                    raise ZeroDivisionError(
                        "Cannot divide by zero."
                    )

                return left / right

            if operator == "%":
                self.check_numbers(left, right, operator)

                if right == 0:
                    raise ZeroDivisionError(
                        "Cannot use modulo with zero."
                    )

                return left % right

            # Comparison operators
            if operator in ("==", "!=", "<", ">", "<=", ">="):
                if operator == "==":
                    return left == right

                if operator == "!=":
                    return left != right

                if operator == "<":
                    return left < right

                if operator == ">":
                    return left > right

                if operator == "<=":
                    return left <= right

                if operator == ">=":
                    return left >= right

        raise ValueError(
            f"Unsupported expression: {expression}"
        )

    def check_numbers(self, left, right, operator):
        """Ensure arithmetic operands are numbers."""
        if (
            not isinstance(left, (int, float))
            or isinstance(left, bool)
            or not isinstance(right, (int, float))
            or isinstance(right, bool)
        ):
            raise TypeError(
                f"Operator '{operator}' requires numeric operands."
            )

    def execute(self, statements):
        """Execute a list of statements."""
        for statement in statements:
            self.execute_statement(statement)

    def execute_statement(self, statement):
        """Execute one statement."""
        kind = statement[0]

        # LET variable = expression;
        if kind == "let":
            name = statement[1]
            expression = statement[2]
            self.variables[name] = self.evaluate(expression)
            return

        # PRINT expression;
        if kind == "print":
            value = self.evaluate(statement[1])
            print(value)
            return

        # IF condition { ... } ELSE { ... }
        if kind == "if":
            condition = self.evaluate(statement[1])
            then_block = statement[2]
            else_block = statement[3]

            if condition:
                self.execute(then_block)
            else:
                self.execute(else_block)

            return

        # WHILE condition { ... }
        if kind == "while":
            condition = statement[1]
            body = statement[2]

            while self.evaluate(condition):
                self.execute(body)

            return

        raise ValueError(
            f"Unsupported statement: {statement}"
        )


if __name__ == "__main__":
    source = """
    LET age = 20;
    LET marks = 85;

    PRINT age + marks;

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

    tokens = tokenize(source)
    parser = Parser(tokens)
    ast = parser.parse_program()

    interpreter = Interpreter()
    interpreter.execute(ast)
    interpreter.show_symbol_table()
