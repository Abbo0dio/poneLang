"""
Interpreter: Executes the AST for the Pone language.
"""

from .ast_nodes import *
from .environment import Environment, ReturnException, RuntimeError_


class Interpreter:
    def __init__(self):
        self.global_env = Environment()

        # Register built-in functions
        self._register_builtins()

    def _register_builtins(self):
        builtins = {
            "len": lambda args: self._check_arg_count("len", args, 1) or len(args[0]),
            "input": lambda args: input(args[0] if args else ""),
            "int": lambda args: self._check_arg_count("int", args, 1) or int(args[0]),
            "float": lambda args: self._check_arg_count("float", args, 1) or float(args[0]),
            "str": lambda args: self._check_arg_count("str", args, 1) or str(args[0]),
            "type": lambda args: self._check_arg_count("type", args, 1) or type(args[0]).__name__,
        }
        for name, func in builtins.items():
            self.global_env.define_var(name, func)

    def _check_arg_count(self, name: str, args: list, expected: int):
        if len(args) != expected:
            raise RuntimeError_(f"'{name}' expects {expected} argument(s), got {len(args)}")
        return None

    def interpret(self, node: ASTNode):
        if isinstance(node, Program):
            return self._visit_program(node)
        return self._visit(node)

    def _visit(self, node: ASTNode, env: Environment | None = None):
        if env is None:
            env = self.global_env

        # Statements
        if isinstance(node, Program):
            return self._visit_program(node, env)
        elif isinstance(node, ExprStmt):
            return self._visit_expr_stmt(node, env)
        elif isinstance(node, LetStmt):
            return self._visit_let_stmt(node, env)
        elif isinstance(node, PrintStmt):
            return self._visit_print_stmt(node, env)
        elif isinstance(node, IfStmt):
            return self._visit_if_stmt(node, env)
        elif isinstance(node, WhileStmt):
            return self._visit_while_stmt(node, env)
        elif isinstance(node, FuncDef):
            return self._visit_func_def(node, env)
        elif isinstance(node, ReturnStmt):
            return self._visit_return_stmt(node, env)
        elif isinstance(node, Assignment):
            return self._visit_assignment(node, env)
        elif isinstance(node, BlockStmt):
            return self._visit_block_stmt(node, env)
        # Expressions
        elif isinstance(node, NumberLiteral):
            return node.value
        elif isinstance(node, StringLiteral):
            return node.value
        elif isinstance(node, BooleanLiteral):
            return node.value
        elif isinstance(node, NilLiteral):
            return None
        elif isinstance(node, Variable):
            return self._visit_variable(node, env)
        elif isinstance(node, BinaryOp):
            return self._visit_binary_op(node, env)
        elif isinstance(node, UnaryOp):
            return self._visit_unary_op(node, env)
        elif isinstance(node, CallExpr):
            return self._visit_call_expr(node, env)
        elif isinstance(node, GroupExpr):
            return self._visit(node.expr, env)

        raise RuntimeError_(f"Unknown node type: {type(node).__name__}")

    def _visit_program(self, node: Program, env: Environment = None):
        if env is None:
            env = self.global_env
        result = None
        for stmt in node.statements:
            result = self._visit(stmt, env)
        return result

    def _visit_expr_stmt(self, node: ExprStmt, env: Environment):
        return self._visit(node.expr, env)

    def _visit_let_stmt(self, node: LetStmt, env: Environment):
        value = None
        if node.value is not None:
            value = self._visit(node.value, env)
        env.define_var(node.name, value)
        return value

    def _visit_print_stmt(self, node: PrintStmt, env: Environment):
        value = self._visit(node.expr, env)
        print(value)
        return None

    def _visit_if_stmt(self, node: IfStmt, env: Environment):
        condition = self._visit(node.condition, env)
        if self._is_truthy(condition):
            return self._visit(node.then_block, env)
        elif node.else_block is not None:
            return self._visit(node.else_block, env)
        return None

    def _visit_while_stmt(self, node: WhileStmt, env: Environment):
        result = None
        while self._is_truthy(self._visit(node.condition, env)):
            try:
                result = self._visit(node.body, env)
            except ReturnException as e:
                return e.value
        return result

    def _visit_func_def(self, node: FuncDef, env: Environment):
        func = UserFunction(node, env)
        env.define_func(node.name, func)
        return func

    def _visit_assignment(self, node: Assignment, env: Environment):
        value = self._visit(node.value, env)
        env.set_var(node.name, value)
        return value

    def _visit_return_stmt(self, node: ReturnStmt, env: Environment):
        value = self._visit(node.value, env) if node.value else None
        raise ReturnException(value)

    def _visit_block_stmt(self, node: BlockStmt, env: Environment):
        block_env = env.new_child()
        result = None
        for stmt in node.statements:
            result = self._visit(stmt, block_env)
        return result

    def _visit_variable(self, node: Variable, env: Environment):
        # Check if it's a function first
        try:
            return env.get_func(node.name)
        except RuntimeError_:
            pass
        return env.get_var(node.name)

    def _visit_binary_op(self, node: BinaryOp, env: Environment):
        if node.op in ("==", "!=", "<", "<=", ">", ">=", "and", "or"):
            # Short-circuit for logical operators
            if node.op == "and":
                left = self._visit(node.left, env)
                if not self._is_truthy(left):
                    return left
                return self._visit(node.right, env)
            elif node.op == "or":
                left = self._visit(node.left, env)
                if self._is_truthy(left):
                    return left
                return self._visit(node.right, env)
            # Comparison operators - evaluate both sides
            left = self._visit(node.left, env)
            right = self._visit(node.right, env)
            if node.op == "==":
                return left == right
            elif node.op == "!=":
                return left != right
            elif node.op == "<":
                return left < right
            elif node.op == "<=":
                return left <= right
            elif node.op == ">":
                return left > right
            elif node.op == ">=":
                return left >= right
        else:
            left = self._visit(node.left, env)
            right = self._visit(node.right, env)

            if node.op == "+":
                if isinstance(left, str) and isinstance(right, str):
                    return left + right
                if isinstance(left, (int, float)) and isinstance(right, (int, float)):
                    return left + right
                raise RuntimeError_(f"Type mismatch: cannot add {type(left).__name__} and {type(right).__name__}")
            elif node.op == "-":
                return left - right
            elif node.op == "*":
                if isinstance(left, str) and isinstance(right, int):
                    return left * right
                return left * right
            elif node.op == "/":
                if right == 0:
                    raise RuntimeError_("Division by zero")
                return left / right
            elif node.op == "%":
                return left % right
            elif node.op == "^":
                return left ** right

        raise RuntimeError_(f"Unknown binary operator: {node.op}")

    def _visit_unary_op(self, node: UnaryOp, env: Environment):
        expr = self._visit(node.expr, env)
        if node.op == "-":
            return -expr
        elif node.op == "not":
            return not self._is_truthy(expr)
        raise RuntimeError_(f"Unknown unary operator: {node.op}")

    def _visit_call_expr(self, node: CallExpr, env: Environment):
        # Evaluate arguments
        args = [self._visit(arg, env) for arg in node.arguments]

        # Try as a variable (built-in function)
        try:
            func = env.get_var(node.callee)
            if callable(func):
                return func(args)
        except RuntimeError_:
            pass

        # Try as a user-defined function
        func = env.get_func(node.callee)
        if isinstance(func, UserFunction):
            return func.call(self, args)
        raise RuntimeError_(f"'{node.callee}' is not callable")

    def _is_truthy(self, value: object) -> bool:
        if value is None:
            return False
        if isinstance(value, bool):
            return value
        return True


class UserFunction:
    def __init__(self, node: FuncDef, closure: Environment):
        self.node = node
        self.closure = closure

    def call(self, interpreter: Interpreter, args: list) -> object:
        if len(args) != len(self.node.params):
            raise RuntimeError_(
                f"Function '{self.node.name}' expects {len(self.node.params)} arguments, got {len(args)}"
            )

        # Create function scope with closure
        func_env = self.closure.new_child()

        # Bind parameters
        for (param_name, param_type), arg in zip(self.node.params, args):
            func_env.define_var(param_name, arg)

        try:
            interpreter._visit(self.node.body, func_env)
        except ReturnException as e:
            return e.value
        return None

    def __repr__(self):
        return f"<func {self.node.name}({', '.join(p[0] for p in self.node.params)})>"