"""
Tests for the expression evaluator.
"""

import pytest

from expression_evaluator.parser import Parser, ParseError
from expression_evaluator.evaluator import evaluate, EvaluationError


def eval_expr(expr: str):
    parser = Parser(expr)
    ast = parser.parse()
    return evaluate(ast)


@pytest.mark.parametrize(
    "expr,expected",
    [
        ("2+3", 5),
        ("10-4", 6),
        ("3*7", 21),
        ("15/4", 3.75),
        ("2+3*4", 14),
        ("(2+3)*4", 20),
        ("2^3^2", 512),  # right-associative
        ("-3^2", -9),
        ("3.14*2", 6.28),
        (".5+.5", 1.0),
        ("-5", -5),
        ("--5", 5),
        ("-(3+2)", -5),
        ("((2+3))", 5),
        ("(1+(2*(3+4)))", 15),
        ("42", 42),
        ("  2   +   3 ", 5),
        ("2+3+4+5", 14),
        ("2*3*4", 24),
        ("2^2^3", 256),  # 2^(2^3)=256
        ("-(-2)", 2),
        ("-(-(-2))", -2),
        ("0.1+0.2", 0.30000000000000004),
        ("5/2", 2.5),
        ("5/0", ZeroDivisionError),
    ],
)
def test_basic(expr, expected):
    if expected is ZeroDivisionError:
        with pytest.raises(ZeroDivisionError):
            eval_expr(expr)
    else:
        assert eval_expr(expr) == expected


@pytest.mark.parametrize(
    "expr,position,msg_part",
    [
        ("2+&3", 2, "unexpected character"),
        ("2+", 2, "expected number or '('"),
        ("(2+3", 4, "expected ')'"),
        ("", 0, "expected number or '('"),
        ("2+3)", 4, "unexpected token after expression"),
    ],
)
def test_malformed(expr, position, msg_part):
    with pytest.raises(ParseError) as exc:
        eval_expr(expr)
    assert exc.value.position == position
    assert msg_part in str(exc.value)