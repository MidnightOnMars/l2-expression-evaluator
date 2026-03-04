"""
Command-line interface for the expression evaluator.
"""

import sys
import argparse

from .parser import Parser, ParseError
from .evaluator import evaluate, EvaluationError


def eval_expression(expr: str):
    parser = Parser(expr)
    ast = parser.parse()
    return evaluate(ast)


def repl():
    while True:
        try:
            line = input("> ").strip()
        except EOFError:
            break
        if not line:
            continue
        if line.lower() in ("quit", "exit"):
            break
        try:
            result = eval_expression(line)
            print(result)
        except ZeroDivisionError:
            print("Error: division by zero", file=sys.stderr)
        except (ParseError, EvaluationError) as e:
            print(e, file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(prog="calc", description="Expression evaluator")
    parser.add_argument("expression", nargs="?", help="Expression to evaluate")
    args = parser.parse_args()

    if args.expression is not None:
        # CLI mode
        try:
            result = eval_expression(args.expression)
            print(result)
        except ZeroDivisionError:
            print("Error: division by zero", file=sys.stderr)
            sys.exit(1)
        except (ParseError, EvaluationError) as e:
            print(e, file=sys.stderr)
            sys.exit(1)
    else:
        # Check for piped input
        if not sys.stdin.isatty():
            data = sys.stdin.read().strip()
            if data:
                try:
                    result = eval_expression(data)
                    print(result)
                except ZeroDivisionError:
                    print("Error: division by zero", file=sys.stderr)
                    sys.exit(1)
                except (ParseError, EvaluationError) as e:
                    print(e, file=sys.stderr)
                    sys.exit(1)
        else:
            repl()


if __name__ == "__main__":
    main()