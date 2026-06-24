"""
Pone Language - Main entry point.

Usage:
    python -m pone          # Start REPL
    python -m pone file.pone  # Run a .pone file
"""

import sys
import os

from .lexer import Lexer, LexerError
from .parser import Parser, ParseError
from .interpreter import Interpreter, RuntimeError_
from .environment import ReturnException


def run_source(source: str, filename: str = "<repl>") -> None:
    """Tokenize, parse, and interpret Pone source code."""
    try:
        # Lexing
        lexer = Lexer(source)
        tokens = lexer.tokenize()

        # Parsing
        parser = Parser(tokens)
        program = parser.parse()

        # Interpretation
        interpreter = Interpreter()
        interpreter.interpret(program)

    except LexerError as e:
        print(f"Warning: Lexer Error: {e}", file=sys.stderr)
    except ParseError as e:
        print(f"Warning: Parse Error: {e}", file=sys.stderr)
    except RuntimeError_ as e:
        print(f"Warning: Runtime Error: {e}", file=sys.stderr)
    except ReturnException:
        pass  # return outside function, just ignore


def repl() -> None:
    """Run the Pone REPL (Read-Eval-Print Loop)."""
    print(f"  ╔══════════════════════════╗")
    print(f"  ║   Pone Language v0.1     ║")
    print(f"  ║   Python-based & simple  ║")
    print(f"  ╚══════════════════════════╝")
    print(f"  Type 'exit' or Ctrl+C to quit.\n")

    interpreter = Interpreter()
    source_lines = []
    brace_depth = 0

    while True:
        try:
            if brace_depth > 0:
                prompt = "... "
            else:
                prompt = ">>> "

            line = input(prompt)

            if line.strip().lower() in ("exit", "quit"):
                print("Goodbye!")
                break

            source_lines.append(line)

            # Track brace depth for multi-line input
            brace_depth += line.count("{")
            brace_depth -= line.count("}")

            if brace_depth > 0:
                continue

            source = "\n".join(source_lines)
            source_lines = []
            brace_depth = 0

            if source.strip() == "":
                continue

            try:
                lexer = Lexer(source)
                tokens = lexer.tokenize()

                parser = Parser(tokens)
                program = parser.parse()

                result = interpreter.interpret(program)
                if result is not None:
                    print(f"= {result}")

            except LexerError as e:
                print(f"Warning: {e}", file=sys.stderr)
            except ParseError as e:
                print(f"Warning: {e}", file=sys.stderr)
            except RuntimeError_ as e:
                print(f"Warning: {e}", file=sys.stderr)
            except ReturnException:
                pass

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except EOFError:
            print("\nGoodbye!")
            break


def run_file(path: str) -> None:
    """Read and execute a .pone file."""
    if not os.path.exists(path):
        print(f"Error: File '{path}' not found.", file=sys.stderr)
        sys.exit(1)

    with open(path, "r") as f:
        source = f.read()

    run_source(source, path)


def main():
    if len(sys.argv) > 1:
        run_file(sys.argv[1])
    else:
        repl()


if __name__ == "__main__":
    main()