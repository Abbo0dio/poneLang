"""
Abstract Syntax Tree node definitions for the Pone language.
"""


class ASTNode:
    """Base class for all AST nodes."""
    pass


# ─── Expressions ─────────────────────────────────────────────

class Expr(ASTNode):
    """Base class for expressions."""
    pass


class NumberLiteral(Expr):
    def __init__(self, value: int | float):
        self.value = value

    def __repr__(self) -> str:
        return f"NumberLiteral({self.value})"


class StringLiteral(Expr):
    def __init__(self, value: str):
        self.value = value

    def __repr__(self) -> str:
        return f"StringLiteral({self.value!r})"


class BooleanLiteral(Expr):
    def __init__(self, value: bool):
        self.value = value

    def __repr__(self) -> str:
        return f"BooleanLiteral({self.value})"


class NilLiteral(Expr):
    def __repr__(self) -> str:
        return "NilLiteral()"


class Variable(Expr):
    def __init__(self, name: str):
        self.name = name

    def __repr__(self) -> str:
        return f"Variable({self.name})"


class BinaryOp(Expr):
    def __init__(self, left: Expr, op: str, right: Expr):
        self.left = left
        self.op = op
        self.right = right

    def __repr__(self) -> str:
        return f"BinaryOp({self.left} {self.op} {self.right})"


class UnaryOp(Expr):
    def __init__(self, op: str, expr: Expr):
        self.op = op
        self.expr = expr

    def __repr__(self) -> str:
        return f"UnaryOp({self.op} {self.expr})"


class CallExpr(Expr):
    def __init__(self, callee: str, arguments: list[Expr]):
        self.callee = callee
        self.arguments = arguments

    def __repr__(self) -> str:
        return f"CallExpr({self.callee}({self.arguments}))"


class GroupExpr(Expr):
    def __init__(self, expr: Expr):
        self.expr = expr

    def __repr__(self) -> str:
        return f"Group({self.expr})"


# ─── Statements ──────────────────────────────────────────────

class Stmt(ASTNode):
    """Base class for statements."""
    pass


class ExprStmt(Stmt):
    def __init__(self, expr: Expr):
        self.expr = expr

    def __repr__(self) -> str:
        return f"ExprStmt({self.expr})"


class LetStmt(Stmt):
    def __init__(self, name: str, var_type: str | None, value: Expr | None):
        self.name = name
        self.var_type = var_type  # "int", "float", "bool", "str", or None
        self.value = value

    def __repr__(self) -> str:
        return f"LetStmt({self.name}: {self.var_type} = {self.value})"


class PrintStmt(Stmt):
    def __init__(self, expr: Expr):
        self.expr = expr

    def __repr__(self) -> str:
        return f"PrintStmt({self.expr})"


class BlockStmt(Stmt):
    def __init__(self, statements: list[Stmt]):
        self.statements = statements

    def __repr__(self) -> str:
        return f"BlockStmt({self.statements})"


class IfStmt(Stmt):
    def __init__(self, condition: Expr, then_block: BlockStmt, else_block: BlockStmt | None):
        self.condition = condition
        self.then_block = then_block
        self.else_block = else_block

    def __repr__(self) -> str:
        return f"IfStmt({self.condition} ? {self.then_block} : {self.else_block})"


class WhileStmt(Stmt):
    def __init__(self, condition: Expr, body: BlockStmt):
        self.condition = condition
        self.body = body

    def __repr__(self) -> str:
        return f"WhileStmt({self.condition} {{ {self.body} }})"


class FuncDef(Stmt):
    def __init__(self, name: str, params: list[tuple[str, str]], return_type: str | None, body: BlockStmt):
        self.name = name
        self.params = params  # list of (name, type)
        self.return_type = return_type
        self.body = body

    def __repr__(self) -> str:
        return f"FuncDef({self.name}({self.params}) -> {self.return_type})"


class ReturnStmt(Stmt):
    def __init__(self, value: Expr | None):
        self.value = value

    def __repr__(self) -> str:
        return f"ReturnStmt({self.value})"


class Assignment(Stmt):
    def __init__(self, name: str, value: Expr):
        self.name = name
        self.value = value

    def __repr__(self) -> str:
        return f"Assignment({self.name} = {self.value})"


# ─── Program ─────────────────────────────────────────────────

class Program(ASTNode):
    def __init__(self, statements: list[Stmt]):
        self.statements = statements

    def __repr__(self) -> str:
        return f"Program({self.statements})"