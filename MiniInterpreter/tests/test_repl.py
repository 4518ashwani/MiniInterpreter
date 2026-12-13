
# Custom Mini Program Interpreter
# Step 22: Interactive REPL Tests

import sys
import unittest
from pathlib import Path
from io import StringIO
from unittest.mock import patch
from contextlib import redirect_stdout

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from main import interactive_mode


class TestInteractiveREPL(unittest.TestCase):

    def run_repl(self, commands):
        """Run the REPL with simulated user input."""
        output = StringIO()

        with patch("builtins.input", side_effect=commands):
            with redirect_stdout(output):
                interactive_mode()

        return output.getvalue()

    # Test 1: Arithmetic and output
    def test_arithmetic(self):
        output = self.run_repl([
            "PRINT 10 + 5;",
            "exit"
        ])
        self.assertIn("15", output)

    # Test 2: Variables persist between commands
    def test_variable_persistence(self):
        output = self.run_repl([
            "LET x = 10;",
            "PRINT x;",
            "exit"
        ])
        self.assertIn("10", output)

    # Test 3: Help command
    def test_help_command(self):
        output = self.run_repl([
            "help",
            "exit"
        ])
        self.assertIn("Mini Interpreter Help", output)

    # Test 4: Symbol table command
    def test_symbols_command(self):
        output = self.run_repl([
            "LET x = 10;",
            "symbols",
            "exit"
        ])
        self.assertIn("SYMBOL TABLE", output)
        self.assertIn("x", output)

    # Test 5: Multi-line IF block
    def test_multiline_if(self):
        output = self.run_repl([
            "LET age = 20;",
            "IF age >= 18 {",
            '    PRINT "Adult";',
            "}",
            "exit"
        ])
        self.assertIn("Adult", output)

    # Test 6: Multi-line IF/ELSE block
    def test_multiline_if_else(self):
        output = self.run_repl([
            "LET age = 15;",
            "IF age >= 18 {",
            '    PRINT "Adult";',
            "} ELSE {",
            '    PRINT "Minor";',
            "}",
            "exit"
        ])
        self.assertIn("Minor", output)

    # Test 7: Multi-line WHILE loop
    def test_multiline_while(self):
        output = self.run_repl([
            "LET x = 1;",
            "WHILE x <= 3 {",
            "    PRINT x;",
            "    LET x = x + 1;",
            "}",
            "exit"
        ])
        self.assertIn("1", output)
        self.assertIn("2", output)
        self.assertIn("3", output)

    # Test 8: Nested conditions
    def test_nested_if(self):
        output = self.run_repl([
            "LET x = 10;",
            "IF x > 5 {",
            "    IF x < 20 {",
            '        PRINT "Inside";',
            "    }",
            "}",
            "exit"
        ])
        self.assertIn("Inside", output)

    # Test 9: Syntax errors do not crash the REPL
    def test_syntax_error_recovery(self):
        output = self.run_repl([
            "LET x 10;",
            "PRINT 5;",
            "exit"
        ])
        self.assertIn("Error:", output)
        self.assertIn("5", output)

    # Test 10: Undefined variables are reported
    def test_undefined_variable(self):
        output = self.run_repl([
            "PRINT missing;",
            "exit"
        ])
        self.assertIn("Error:", output)
        self.assertIn("missing", output)

    # Test 11: Quit command
    def test_quit_command(self):
        output = self.run_repl(["quit"])
        self.assertIn("Interpreter closed.", output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
