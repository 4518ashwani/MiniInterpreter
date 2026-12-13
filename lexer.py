
# Custom Mini Program Interpreter
# Step 16: Backward-Compatible Lexer with Line Tracking

KEYWORDS = {"LET", "PRINT", "IF", "ELSE", "WHILE"}

SINGLE_CHAR_TOKENS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "MULTIPLY",
    "/": "DIVIDE",
    "=": "ASSIGN",
    "<": "LESS_THAN",
    ">": "GREATER_THAN",
    "!": "NOT",
    ";": "SEMICOLON",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
}

TWO_CHAR_OPERATORS = {"==", "!=", "<=", ">="}


class Token(tuple):
    """A two-element token with additional line information."""

    def __new__(cls, token_type, value, line):
        obj = super().__new__(cls, (token_type, value))
        obj.line = line
        return obj


def tokenize(source):
    tokens = []
    i = 0
    line = 1

    while i < len(source):
        char = source[i]

        # Skip whitespace
        if char.isspace():
            if char == "\n":
                line += 1
            i += 1
            continue

        # Skip single-line comments
        if source[i:i + 2] == "//":
            while i < len(source) and source[i] != "\n":
                i += 1
            continue

        # Read strings
        if char == '"':
            start_line = line
            i += 1
            value = ""

            while i < len(source) and source[i] != '"':
                char = source[i]

                if char == "\\":
                    if i + 1 >= len(source):
                        raise SyntaxError(
                            f"Line {start_line}: "
                            "Unterminated string literal"
                        )

                    escaped = source[i + 1]

                    if escaped == "\n":
                        line += 1
                        value += "\n"
                        i += 2
                        continue

                    escape_map = {
                        "n": "\n",
                        "t": "\t",
                        '"': '"',
                        "\\": "\\",
                    }

                    value += escape_map.get(escaped, escaped)
                    i += 2
                    continue

                if char == "\n":
                    line += 1

                value += char
                i += 1

            if i >= len(source):
                raise SyntaxError(
                    f"Line {start_line}: Unterminated string literal"
                )

            i += 1
            tokens.append(Token("STRING", value, start_line))
            continue

        # Read integers
        if char.isdigit():
            start = i
            token_line = line

            while i < len(source) and source[i].isdigit():
                i += 1

            tokens.append(
                Token("NUMBER", source[start:i], token_line)
            )
            continue

        # Read identifiers and keywords
        if char.isalpha() or char == "_":
            start = i
            token_line = line

            while i < len(source) and (
                source[i].isalnum() or source[i] == "_"
            ):
                i += 1

            value = source[start:i]

            if value in KEYWORDS:
                token_type = "KEYWORD"
            else:
                token_type = "IDENTIFIER"

            tokens.append(Token(token_type, value, token_line))
            continue

        # Read two-character operators
        operator = source[i:i + 2]

        if operator in TWO_CHAR_OPERATORS:
            tokens.append(Token("OPERATOR", operator, line))
            i += 2
            continue

        # Read single-character tokens
        if char in SINGLE_CHAR_TOKENS:
            tokens.append(
                Token(SINGLE_CHAR_TOKENS[char], char, line)
            )
            i += 1
            continue

        # Report invalid characters
        raise SyntaxError(
            f"Line {line}: Unexpected character {char!r}"
        )

    tokens.append(Token("EOF", "", line))
    return tokens


if __name__ == "__main__":
    program = """
LET age = 20;
IF age >= 18 {
    PRINT "Adult";
}
"""

    try:
        print("Tokens:")
        for token in tokenize(program):
            print(f"{token} (line {token.line})")
    except SyntaxError as error:
        print(error)
