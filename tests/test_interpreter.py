
# Custom Mini Program Interpreter
# Automated Test Suite - 11 Tests

import sys
import unittest
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout

# Add project root to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer
from interpreter import Interpreter


def run_program(source):
    """Run source code through the complete interpreter pipeline."""

    # Phase 1: Lexical analysis
    tokens = tokenize(source)

    # Phase 2: Syntax analysis
    parser = Parser(tokens)
    ast = parser.parse_program()

    # Phase 3: Semantic analysis
    analyzer = SemanticAnalyzer()
    analyzer.analyze(ast)

    # Phase 4: Execution
    interpreter = Interpreter()
    interpreter.execute(ast)


class TestMiniInterpreter(unittest.TestCase):

    def capture_output(self, source):
        """Capture printed output for comparison."""
        output = StringIO()

        with redirect_stdout(output):
            run_program(source)

        return output.getvalue().strip()

    # Test 1: Arithmetic operations
    def test_arithmetic(self):
        source = """
        PRINT 10 + 5;
        PRINT 10 * 2;
        """
        self.assertEqual(
            self.capture_output(source),
            "15\n20"
        )

    # Test 2: Variables
    def test_variables(self):
        source = """
        LET x = 10;
        PRINT x;
        """
        self.assertEqual(
            self.capture_output(source),
            "10"
        )

    # Test 3: IF and ELSE
    def test_if_else(self):
        source = """
        LET age = 20;

        IF age >= 18 {
            PRINT "Adult";
        } ELSE {
            PRINT "Minor";
        }
        """
        self.assertEqual(
            self.capture_output(source),
            "Adult"
        )

    # Test 4: WHILE loop
    def test_while_loop(self):
        source = """
        LET x = 1;

        WHILE x <= 3 {
            PRINT x;
            LET x = x + 1;
        }
        """
        self.assertEqual(
            self.capture_output(source),
            "1\n2\n3"
        )

    # Test 5: Undefined variable
    def test_undefined_variable(self):
        source = "PRINT missing;"

        with self.assertRaises(NameError):
            run_program(source)

    # Test 6: Invalid syntax
    def test_syntax_error(self):
        source = "LET x 10;"

        with self.assertRaises(SyntaxError):
            run_program(source)

    # Test 7: Comparison operators
    def test_comparison_operators(self):
        source = """
        PRINT 5 > 3;
        PRINT 5 == 5;
        PRINT 5 != 3;
        PRINT 2 <= 4;
        """

        self.assertEqual(
            self.capture_output(source),
            "True\nTrue\nTrue\nTrue"
        )

    # Test 8: String output
    def test_string_output(self):
        source = 'PRINT "Hello World";'

        self.assertEqual(
            self.capture_output(source),
            "Hello World"
        )

    # Test 9: Nested IF statements
    def test_nested_if(self):
        source = """
        LET x = 10;

        IF x > 5 {
            IF x < 20 {
                PRINT "Inside";
            }
        }
        """

        self.assertEqual(
            self.capture_output(source),
            "Inside"
        )

    # Test 10: Missing semicolon
    def test_missing_semicolon(self):
        source = "LET x = 10"

        with self.assertRaises(SyntaxError):
            run_program(source)

    # Test 11: Division by zero
    def test_division_by_zero(self):
        source = "PRINT 10 / 0;"

        with self.assertRaises(ZeroDivisionError):
            run_program(source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
