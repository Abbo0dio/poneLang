"""
Runtime Environment: Manages variable scopes for the Pone language.
"""


class ReturnException(Exception):
    def __init__(self, value):
        self.value = value


class RuntimeError_(Exception):
    pass


class Environment:
    def __init__(self, parent: "Environment | None" = None):
        self.variables: dict[str, object] = {}
        self.functions: dict[str, object] = {}
        self.parent = parent

    def define_var(self, name: str, value: object):
        self.variables[name] = value

    def get_var(self, name: str) -> object:
        if name in self.variables:
            return self.variables[name]
        if self.parent is not None:
            return self.parent.get_var(name)
        raise RuntimeError_(f"Undefined variable: '{name}'")

    def set_var(self, name: str, value: object):
        if name in self.variables:
            self.variables[name] = value
            return
        if self.parent is not None:
            self.parent.set_var(name, value)
            return
        raise RuntimeError_(f"Undefined variable: '{name}'")

    def define_func(self, name: str, func):
        self.functions[name] = func

    def get_func(self, name: str):
        if name in self.functions:
            return self.functions[name]
        if self.parent is not None:
            return self.parent.get_func(name)
        raise RuntimeError_(f"Undefined function: '{name}'")

    def new_child(self) -> "Environment":
        return Environment(parent=self)