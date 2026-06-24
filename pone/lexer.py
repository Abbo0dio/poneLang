"""
Lexer: Converts Pone source code into a stream of tokens.
"""

from .tokens import Token, TokenType, KEYWORDS


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []

    def error(self, message: str) -> LexerError:
        return LexerError(f"[Line {self.line}, Col {self.column}] {message}")

    def peek(self, offset: int = 0) -> str:
        idx = self.pos + offset
        return self.source[idx] if idx < len(self.source) else "\0"

    def advance(self) -> str:
        char = self.source[self.pos]
        self.pos += 1
        self.column += 1
        return char

    def skip_whitespace(self):
        while self.pos < len(self.source) and self.peek() in " \t\r":
            self.advance()

    def skip_comment(self):
        # Line comments start with #
        while self.pos < len(self.source) and self.peek() != "\n":
            self.advance()

    def read_number(self) -> Token:
        start_col = self.column
        num_str = ""
        is_float = False

        while self.pos < len(self.source) and (self.peek().isdigit() or self.peek() == "."):
            if self.peek() == ".":
                if is_float:
                    break
                is_float = True
            num_str += self.advance()

        if is_float:
            return Token(TokenType.NUMBER, float(num_str), self.line, start_col)
        else:
            return Token(TokenType.NUMBER, int(num_str), self.line, start_col)

    def read_string(self, delimiter: str) -> Token:
        start_col = self.column
        string_val = ""
        while self.pos < len(self.source):
            char = self.advance()
            if char == "\\":
                if self.pos < len(self.source):
                    esc = self.advance()
                    escape_map = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}
                    string_val += escape_map.get(esc, esc)
                else:
                    raise self.error("Unterminated string escape")
            elif char == delimiter:
                return Token(TokenType.STRING, string_val, self.line, start_col)
            elif char == "\n":
                self.line += 1
                self.column = 1
                string_val += char
            else:
                string_val += char
        raise self.error(f"Unterminated string (opened with '{delimiter}')")

    def read_identifier(self) -> Token:
        start_col = self.column
        ident = ""
        while self.pos < len(self.source) and (self.peek().isalnum() or self.peek() == "_"):
            ident += self.advance()

        token_type = KEYWORDS.get(ident, TokenType.IDENTIFIER)
        return Token(token_type, ident, self.line, start_col)

    def tokenize(self) -> list[Token]:
        while self.pos < len(self.source):
            char = self.peek()

            # Skip whitespace (not newlines)
            if char in " \t\r":
                self.skip_whitespace()
                continue

            # Comments
            if char == "#":
                self.skip_comment()
                continue

            # Newlines (significant - end of statements)
            if char == "\n":
                self.advance()
                self.line += 1
                self.column = 1
                # Don't add consecutive newlines
                if not self.tokens or self.tokens[-1].type != TokenType.NEWLINE:
                    self.tokens.append(Token(TokenType.NEWLINE, "\n", self.line - 1, self.column))
                continue

            # Numbers
            if char.isdigit():
                self.tokens.append(self.read_number())
                continue

            # Strings
            if char in ('"', "'"):
                self.advance()
                self.tokens.append(self.read_string(char))
                continue

            # Identifiers and keywords
            if char.isalpha() or char == "_":
                self.tokens.append(self.read_identifier())
                continue

            # Multi-character operators
            if char == "=":
                if self.peek(1) == "=":
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.EQUAL_EQUAL, "==", self.line, self.column - 2))
                else:
                    self.advance()
                    self.tokens.append(Token(TokenType.EQUAL, "=", self.line, self.column - 1))
                continue

            if char == "!":
                if self.peek(1) == "=":
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.NOT_EQUAL, "!=", self.line, self.column - 2))
                else:
                    raise self.error("Expected '=' after '!'")
                continue

            if char == "<":
                if self.peek(1) == "=":
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.LESS_EQUAL, "<=", self.line, self.column - 2))
                else:
                    self.advance()
                    self.tokens.append(Token(TokenType.LESS, "<", self.line, self.column - 1))
                continue

            if char == ">":
                if self.peek(1) == "=":
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.GREATER_EQUAL, ">=", self.line, self.column - 2))
                else:
                    self.advance()
                    self.tokens.append(Token(TokenType.GREATER, ">", self.line, self.column - 1))
                continue

            if char == "-":
                if self.peek(1) == ">":
                    self.advance()
                    self.advance()
                    self.tokens.append(Token(TokenType.ARROW, "->", self.line, self.column - 2))
                else:
                    self.advance()
                    self.tokens.append(Token(TokenType.MINUS, "-", self.line, self.column - 1))
                continue

            # Single-character tokens
            single_char_map = {
                "+": TokenType.PLUS,
                "*": TokenType.STAR,
                "/": TokenType.SLASH,
                "%": TokenType.MOD,
                "^": TokenType.POW,
                "(": TokenType.LPAREN,
                ")": TokenType.RPAREN,
                "{": TokenType.LBRACE,
                "}": TokenType.RBRACE,
                ";": TokenType.SEMICOLON,
                ",": TokenType.COMMA,
                ":": TokenType.COLON,
            }

            if char in single_char_map:
                self.advance()
                self.tokens.append(Token(single_char_map[char], char, self.line, self.column - 1))
                continue

            raise self.error(f"Unexpected character: {char!r}")

        # End with EOF
        self.tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return self.tokens