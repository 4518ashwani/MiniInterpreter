
# Custom Mini Program Interpreter
# Step 26: Complete Main Program - Fixed Version

import sys
from pathlib import Path

from lexer import tokenize
from parser import Parser
from semantic import SemanticAnalyzer
from interpreter import Interpreter
from ast_viewer import format_ast
from ast_exporter import export_ast_dot


def compile_program(source, declared_variables=None):
    """Run lexical, syntax and semantic analysis."""

    # Phase 1: Lexical Analysis
    tokens = tokenize(source)

    # Phase 2: Syntax Analysis
    parser = Parser(tokens)
    ast = parser.parse_program()

    # Phase 3: Semantic Analysis
    analyzer = SemanticAnalyzer()

    if declared_variables:
        analyzer.declared_variables.update(declared_variables)

    analyzer.analyze(ast)

    return ast


def run_program(source, interpreter=None):
    """Compile and execute a Mini program."""

    existing_variables = (
        interpreter.variables.keys()
        if interpreter is not None
        else None
    )

    ast = compile_program(source, existing_variables)

    if interpreter is None:
        interpreter = Interpreter()

    interpreter.execute(ast)

    return interpreter


def show_help():
    """Display Mini Interpreter help."""

    print("""
Mini Interpreter Help
---------------------

1. VARIABLE DECLARATION

   LET x = 10;
   LET marks = 85;

2. OUTPUT

   PRINT x;
   PRINT x + 5;

3. ARITHMETIC

   PRINT 10 + 5;
   PRINT 10 - 5;
   PRINT 10 * 5;
   PRINT 10 / 5;

4. CONDITIONAL STATEMENTS

   IF x > 5 {
       PRINT "Greater";
   } ELSE {
       PRINT "Smaller or equal";
   }

5. WHILE LOOP

   WHILE x < 10 {
       PRINT x;
       LET x = x + 1;
   }

6. INTERACTIVE COMMANDS

   help       Display help
   symbols    Display symbol table
   exit       Exit interpreter
   quit       Exit interpreter

7. FILE EXECUTION COMMANDS

   py main.py hello.mini
   py main.py hello.mini --symbols
   py main.py hello.mini --ast
   py main.py hello.mini --ast-dot

""")


def count_braces(source):
    """Count braces outside strings and comments."""

    depth = 0
    in_string = False
    escaped = False
    i = 0

    while i < len(source):
        char = source[i]

        if not in_string and source[i:i + 2] == "//":
            break

        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False

        else:
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1

        i += 1

    return depth


def interactive_mode():
    """Interactive REPL with multi-line block support."""

    print("========================================")
    print("   MINI INTERPRETER - INTERACTIVE MODE")
    print("========================================")
    print("Type 'help' for instructions.")
    print("Type 'symbols' to view variables.")
    print("Type 'exit' or 'quit' to stop.\n")

    interpreter = Interpreter()

    buffer = []
    brace_depth = 0
    collecting = False

    while True:
        try:
            prompt = "... " if collecting else ">>> "
            source = input(prompt)

            if not collecting:
                command = source.strip().lower()

                if command in ("exit", "quit"):
                    print("Interpreter closed.")
                    break

                if command == "help":
                    show_help()
                    continue

                if command == "symbols":
                    interpreter.show_symbol_table()
                    continue

                if not source.strip():
                    continue

            buffer.append(source)
            brace_depth += count_braces(source)

            if brace_depth > 0:
                collecting = True
                continue

            if brace_depth < 0:
                print("Error: Unexpected closing brace.")
                buffer.clear()
                brace_depth = 0
                collecting = False
                continue

            program = "\n".join(buffer)

            try:
                interpreter = run_program(program, interpreter)

            except (
                SyntaxError,
                NameError,
                ValueError,
                TypeError,
                ZeroDivisionError
            ) as error:
                print(f"Error: {error}")

            finally:
                buffer.clear()
                brace_depth = 0
                collecting = False

        except KeyboardInterrupt:
            print("\nInterpreter closed.")
            break

        except EOFError:
            print("\nInterpreter closed.")
            break


def main():
    """Main command-line interface."""

    arguments = sys.argv[1:]

    # Start interactive mode
    if not arguments:
        interactive_mode()
        return

    # Read optional flags
    show_symbols = "--symbols" in arguments
    show_ast = "--ast" in arguments
    show_ast_dot = "--ast-dot" in arguments

    flags = ("--symbols", "--ast", "--ast-dot")

    file_arguments = [
        arg for arg in arguments
        if arg not in flags
    ]

    # Validate arguments
    if len(file_arguments) != 1:
        print("Usage:")
        print("  py main.py")
        print("  py main.py <filename.mini>")
        print("  py main.py <filename.mini> --symbols")
        print("  py main.py <filename.mini> --ast")
        print("  py main.py <filename.mini> --ast-dot")
        sys.exit(1)

    file_path = Path(file_arguments[0])

    if not file_path.is_file():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    try:
        # Read source code
        source = file_path.read_text(encoding="utf-8")

        # Compile program
        ast = compile_program(source)

        # Display AST
        if show_ast:
            print("\n--- ABSTRACT SYNTAX TREE ---")
            print(format_ast(ast))
            print()

        # Export AST graph
        if show_ast_dot:
            filename = export_ast_dot(ast, "ast.dot")
            print(
                f"\nAST graph exported successfully: {filename}"
            )

        # Execute program
        interpreter = Interpreter()
        interpreter.execute(ast)

        # Display symbol table
        if show_symbols:
            interpreter.show_symbol_table()

    except (
        SyntaxError,
        NameError,
        ValueError,
        TypeError,
        ZeroDivisionError,
        OSError
    ) as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
