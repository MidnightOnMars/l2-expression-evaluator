"""
Evaluator for the expression evaluator.
"""

from .parser import BinOp, UnaryOp, Number, ParseError


class EvaluationError(Exception):
    pass


def evaluate(node):
    if isinstance(node, Number):
        return node.value
    if isinstance(node, UnaryOp):
        val = evaluate(node.expr)
        if node.op.type == "MINUS":
            return -val
        else:
            raise EvaluationError(f"Unsupported unary operator {node.op.type}")
    if isinstance(node, BinOp):
        left = evaluate(node.left)
        right = evaluate(node.right)
        op_type = node.op.type
        if op_type == "PLUS":
            return left + right
        if op_type == "MINUS":
            return left - right
        if op_type == "STAR":
            return left * right
        if op_type == "SLASH":
            if right == 0:
                raise ZeroDivisionError("division by zero")
            return left / right
        if op_type == "CARET":
            return left ** right
        raise EvaluationError(f"Unsupported binary operator {op_type}")
    raise EvaluationError(f"Unknown node type: {type(node)}")