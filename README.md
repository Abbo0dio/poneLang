# Pone Language

A simple, Python-based programming language with an interpreter written in **pure Python**.

Pone features a hand-written **Lexer**, **Recursive Descent Parser**, and **Tree-Walking Interpreter** — all built from scratch.

## Features

| Feature | Example |
|---------|---------|
| **Variables** | `let x: int = 42` |
| **Type annotations** | `int`, `float`, `str`, `bool` |
| **Reassignment** | `x = x + 1` |
| **Arithmetic** | `+`, `-`, `*`, `/`, `%`, `^` (power) |
| **Comparisons** | `==`, `!=`, `<`, `<=`, `>`, `>=` |
| **Logic** | `and`, `or`, `not` |
| **If/Else** | `if ... { } else { }` / `else if ... { }` |
| **While loops** | `while ... { }` |
| **Functions** | `func name(params) -> type { }` |
| **Recursion** | Full support |
| **Closures** | Functions close over their definition scope |
| **Strings** | `"hello"`, with `+` concatenation |
| **Built-ins** | `str()`, `int()`, `float()`, `len()`, `type()`, `input()` |
| **Comments** | `# line comments` |

## Quick Start

```bash
# Run a file
python -m pone demo.pone

# Start the REPL
python -m pone
```

## Example Program

```python
# Recursive fibonacci
func fibonacci(n: int) -> int {
    if n <= 1 {
        return n
    }
    return fibonacci(n - 1) + fibonacci(n - 2)
}

print "fib(10) = " + str(fibonacci(10))

# While loop
let i: int = 1
while i <= 5 {
    print i
    i = i + 1
}
```

## Project Structure

```
pone/
├── __init__.py       # Package init
├── __main__.py       # REPL & file runner
├── tokens.py         # Token type definitions
├── lexer.py          # Source → Tokens
├── parser.py         # Tokens → AST
├── ast_nodes.py      # AST node classes
├── environment.py    # Variable scoping
└── interpreter.py    # AST → Execution
demo.pone             # Demo program
```

## How It Works

1. **Lexer** — Reads source code character by character, producing a stream of tokens
2. **Parser** — Uses a Pratt-style recursive descent parser to build an Abstract Syntax Tree (AST)
3. **Interpreter** — Walks the AST and executes it using a tree-walking interpreter with proper scoping

## License

MIT