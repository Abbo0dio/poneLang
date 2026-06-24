"""
Parser: Converts token stream into an Abstract Syntax Tree (AST).
"""

from .tokens import TokenType
from .ast_nodes import *


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: list):
        self.tokens = tokens
        self.pos = 0

    def error(self, message: str) -> ParseError:
        token = self.current()
        return ParseError(f"[Line {token.line}, Col {token.column}] {message}")

    def current(self):
        return self.tokens[self.pos]

    def peek(self, offset: int = 0):
        idx = self.pos + offset
        if idx < len(self.tokens):
            return self.tokens[idx]
        return self.tokens[-1]

    def check(self, *types: TokenType) -> bool:
        return self.current().type in types

    def match(self, *types: TokenType) -> bool:
        if self.current().type in types:
            self.advance()
            return True
        return False

    def consume(self, type_: TokenType, message: str):
        if self.current().type == type_:
            return self.advance()
        raise self.error(message)

    def advance(self):
        token = self.current()
        self.pos += 1
        return token

    def skip_newlines(self):
        while self.check(TokenType.NEWLINE):
            self.advance()

    def parse(self) -> Program:
        statements = []
        while not self.check(TokenType.EOF):
            self.skip_newlines()
            if self.check(TokenType.EOF):
                break
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
            # Expect statement separator
            if not self.check(TokenType.EOF) and not self.check(TokenType.RBRACE):
                if not self.match(TokenType.NEWLINE, TokenType.SEMICOLON):
                    # Auto-semicolon on newline or }
                    pass
        return Program(statements)

    # ─── Statement Parsing ──────────────────────────────────────

    def parse_statement(self) -> Stmt:
        self.skip_newlines()

        if self.check(TokenType.LET):
            return self.parse_let()
        elif self.check(TokenType.PRINT):
            return self.parse_print()
        elif self.check(TokenType.IF):
            return self.parse_if()
        elif self.check(TokenType.WHILE):
            return self.parse_while()
        elif self.check(TokenType.FUNC):
            return self.parse_func_def()
        elif self.check(TokenType.RETURN):
            return self.parse_return()
        elif self.check(TokenType.LBRACE):
            return self.parse_block()
        else:
            return self.parse_expression_statement()

    def parse_let(self) -> LetStmt:
        """let name[: type] = expr"""
        self.advance()  # consume 'let'
        name_token = self.consume(TokenType.IDENTIFIER, "Expected variable name after 'let'")
        name = name_token.value

        var_type = None
        if self.match(TokenType.COLON):
            type_token = self.advance()
            var_type = type_token.value

        value = None
        if self.match(TokenType.EQUAL):
            value = self.parse_expression()

        return LetStmt(name, var_type, value)

    def parse_print(self) -> PrintStmt:
        """print expr"""
        self.advance()  # consume 'print'
        expr = self.parse_expression()
        return PrintStmt(expr)

    def parse_if(self) -> IfStmt:
        """if condition { block } [else { block }]"""
        self.advance()  # consume 'if'
        condition = self.parse_expression()
        then_block = self.parse_block()
        else_block = None
        if self.match(TokenType.ELSE):
            # Handle 'else if'
            if self.check(TokenType.IF):
                # else if -> wrap as IfStmt inside a block
                else_block = BlockStmt([self.parse_if()])
            else:
                else_block = self.parse_block()
        return IfStmt(condition, then_block, else_block)

    def parse_while(self) -> WhileStmt:
        """while condition { block }"""
        self.advance()  # consume 'while'
        condition = self.parse_expression()
        body = self.parse_block()
        return WhileStmt(condition, body)

    def parse_func_def(self) -> FuncDef:
        """func name(params) [-> return_type] { block }"""
        self.advance()  # consume 'func'
        name_token = self.consume(TokenType.IDENTIFIER, "Expected function name after 'func'")
        name = name_token.value

        self.consume(TokenType.LPAREN, f"Expected '(' after function name '{name}'")

        params = []
        if not self.check(TokenType.RPAREN):
            self.skip_newlines()
            # Parse parameters: name: type
            param_name = self.consume(TokenType.IDENTIFIER, "Expected parameter name").value
            param_type = None
            if self.match(TokenType.COLON):
                type_token = self.advance()
                param_type = type_token.value
            params.append((param_name, param_type))

            while self.match(TokenType.COMMA):
                self.skip_newlines()
                param_name = self.consume(TokenType.IDENTIFIER, "Expected parameter name").value
                param_type = None
                if self.match(TokenType.COLON):
                    type_token = self.advance()
                    param_type = type_token.value
                params.append((param_name, param_type))

        self.consume(TokenType.RPAREN, f"Expected ')' after parameters in function '{name}'")

        return_type = None
        if self.match(TokenType.ARROW):
            type_token = self.advance()
            return_type = type_token.value

        body = self.parse_block()
        return FuncDef(name, params, return_type, body)

    def parse_return(self) -> ReturnStmt:
        """return [expr]"""
        self.advance()  # consume 'return'
        if self.check(TokenType.NEWLINE, TokenType.SEMICOLON, TokenType.RBRACE, TokenType.EOF):
            return ReturnStmt(None)
        value = self.parse_expression()
        return ReturnStmt(value)

    def parse_block(self) -> BlockStmt:
        """{ stmt* }"""
        self.consume(TokenType.LBRACE, "Expected '{' to start a block")
        statements = []
        while not self.check(TokenType.RBRACE) and not self.check(TokenType.EOF):
            self.skip_newlines()
            if self.check(TokenType.RBRACE):
                break
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
            # Handle statement separators inside block
            self.skip_newlines()
        self.consume(TokenType.RBRACE, "Expected '}' to end a block")
        return BlockStmt(statements)

    def parse_expression_statement(self) -> Stmt:
        expr = self.parse_expression()
        # Handle assignment: variable = expr
        if isinstance(expr, Variable) and self.match(TokenType.EQUAL):
            value = self.parse_expression()
            return Assignment(expr.name, value)
        return ExprStmt(expr)

    # ─── Expression Parsing (Pratt-style) ──────────────────────

    def parse_expression(self, precedence: int = 0) -> Expr:
        # Prefix
        left = self.parse_prefix()

        if left is None:
            raise self.error(f"Unexpected token: {self.current().value!r}")

        # Infix - handle calls separately since LPAREN has no precedence entry
        while True:
            # Always handle function calls (highest precedence)
            if isinstance(left, Variable) and self.check(TokenType.LPAREN):
                left = self.parse_call(left)
            elif precedence < self.get_precedence():
                left = self.parse_infix(left)
            else:
                break

        return left

    def parse_prefix(self) -> Expr | None:
        token = self.current()

        if self.match(TokenType.NUMBER):
            return NumberLiteral(token.value)
        elif self.match(TokenType.STRING):
            return StringLiteral(token.value)
        elif self.match(TokenType.TRUE):
            return BooleanLiteral(True)
        elif self.match(TokenType.FALSE):
            return BooleanLiteral(False)
        elif self.match(TokenType.NIL):
            return NilLiteral()
        elif self.match(TokenType.IDENTIFIER, TokenType.INT, TokenType.FLOAT, TokenType.BOOL, TokenType.STR):
            return Variable(token.value)
        elif self.match(TokenType.LPAREN):
            expr = self.parse_expression()
            self.consume(TokenType.RPAREN, "Expected ')' after expression")
            return GroupExpr(expr)
        elif self.match(TokenType.MINUS):
            expr = self.parse_expression(self.get_prefix_precedence())
            return UnaryOp("-", expr)
        elif self.match(TokenType.NOT):
            expr = self.parse_expression(self.get_prefix_precedence())
            return UnaryOp("not", expr)
        elif self.match(TokenType.PLUS):
            # Unary plus - just parse next expression
            return self.parse_expression(self.get_prefix_precedence())

        return None

    def parse_infix(self, left: Expr) -> Expr:
        token = self.current()

        # Function call
        if self.check(TokenType.LPAREN):
            return self.parse_call(left)

        # Binary operators
        op_map = {
            TokenType.PLUS: "+",
            TokenType.MINUS: "-",
            TokenType.STAR: "*",
            TokenType.SLASH: "/",
            TokenType.MOD: "%",
            TokenType.POW: "^",
            TokenType.EQUAL_EQUAL: "==",
            TokenType.NOT_EQUAL: "!=",
            TokenType.LESS: "<",
            TokenType.LESS_EQUAL: "<=",
            TokenType.GREATER: ">",
            TokenType.GREATER_EQUAL: ">=",
            TokenType.AND: "and",
            TokenType.OR: "or",
        }

        if token.type in op_map:
            op = op_map[token.type]
            # Save precedence BEFORE advancing
            prec = self.get_precedence()
            self.advance()
            right = self.parse_expression(prec)
            return BinaryOp(left, op, right)

        return left

    def parse_call(self, callee_expr: Expr) -> Expr:
        """Parses a function call: callee(args)"""
        if not isinstance(callee_expr, Variable):
            raise self.error("Can only call named functions")

        self.advance()  # consume '('
        callee_name = callee_expr.name
        arguments = []
        if not self.check(TokenType.RPAREN):
            arguments.append(self.parse_expression())
            while self.match(TokenType.COMMA):
                arguments.append(self.parse_expression())
        self.consume(TokenType.RPAREN, "Expected ')' after function arguments")
        return CallExpr(callee_name, arguments)

    # ─── Precedence Table ──────────────────────────────────────

    PRECEDENCE = {
        TokenType.OR: 1,
        TokenType.AND: 2,
        TokenType.EQUAL_EQUAL: 3,
        TokenType.NOT_EQUAL: 3,
        TokenType.LESS: 4,
        TokenType.LESS_EQUAL: 4,
        TokenType.GREATER: 4,
        TokenType.GREATER_EQUAL: 4,
        TokenType.PLUS: 5,
        TokenType.MINUS: 5,
        TokenType.STAR: 6,
        TokenType.SLASH: 6,
        TokenType.MOD: 6,
        TokenType.POW: 7,
    }

    PREFIX_PRECEDENCE = 8  # for unary operators

    def get_precedence(self) -> int:
        token = self.current()
        return self.PRECEDENCE.get(token.type, 0)

    def get_prefix_precedence(self) -> int:
        return self.PREFIX_PRECEDENCE