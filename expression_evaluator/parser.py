"""
Parser for the expression evaluator.
"""

from dataclasses import dataclass
from typing import List

from .lexer import Lexer, LexerError, Token, TOKEN_EOF, TOKEN_NUMBER, TOKEN_PLUS, TOKEN_MINUS, TOKEN_STAR, TOKEN_SLASH, TOKEN_CARET, TOKEN_LPAREN, TOKEN_RPAREN


class ParseError(Exception):
    def __init__(self, position: int, message: str):
        super().__init__(f"Error at position {position}: {message}")
        self.position = position
        self.message = message


# AST node definitions
@dataclass
class Number:
    value: float


@dataclass
class BinOp:
    left: object
    op: Token
    right: object


@dataclass
class UnaryOp:
    op: Token
    expr: object


class Parser:
    def __init__(self, text: str):
        try:
            self.tokens: List[Token] = Lexer(text).get_tokens()
        except LexerError as e:
            import re
            m = re.search(r'position (\d+)', str(e))
            pos = int(m.group(1)) if m else 0
            raise ParseError(pos, "unexpected character")
        self.pos = 0
        self.current_token = self.tokens[self.pos]

    def error(self, message: str):
        raise ParseError(self.current_token.pos, message)

    def eat(self, token_type: str):
        if self.current_token.type == token_type:
            self.pos += 1
            self.current_token = self.tokens[self.pos]
        else:
            self.error(f"expected {token_type}")

    def parse(self):
        node = self.expr()
        if self.current_token.type != TOKEN_EOF:
            # Position should point to the character after the last valid token
            raise ParseError(self.current_token.pos + 1, "unexpected token after expression")
        return node

    # expr -> term ((PLUS|MINUS) term)*
    def expr(self):
        node = self.term()
        while self.current_token.type in (TOKEN_PLUS, TOKEN_MINUS):
            op = self.current_token
            self.eat(op.type)
            node = BinOp(left=node, op=op, right=self.term())
        return node

    # term -> unary ((STAR|SLASH) unary)*
    def term(self):
        node = self.unary()
        while self.current_token.type in (TOKEN_STAR, TOKEN_SLASH):
            op = self.current_token
            self.eat(op.type)
            node = BinOp(left=node, op=op, right=self.unary())
        return node

    # power -> primary (CARET power)*
    # Exponentiation is right-associative and has higher precedence than unary
    def power(self):
        node = self.primary()
        if self.current_token.type == TOKEN_CARET:
            op = self.current_token
            self.eat(TOKEN_CARET)
            right = self.power()  # right-assoc
            node = BinOp(left=node, op=op, right=right)
        return node

    # unary -> (MINUS) unary | power
    def unary(self):
        if self.current_token.type == TOKEN_MINUS:
            op = self.current_token
            self.eat(TOKEN_MINUS)
            expr = self.unary()
            return UnaryOp(op=op, expr=expr)
        return self.power()

    # primary -> NUMBER | LPAREN expr RPAREN
    def primary(self):
        token = self.current_token
        if token.type == TOKEN_NUMBER:
            self.eat(TOKEN_NUMBER)
            return Number(value=float(token.value))
        elif token.type == TOKEN_LPAREN:
            self.eat(TOKEN_LPAREN)
            node = self.expr()
            if self.current_token.type != TOKEN_RPAREN:
                self.error("expected ')'")
            self.eat(TOKEN_RPAREN)
            return node
        else:
            self.error("expected number or '('")