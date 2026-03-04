"""
Lexer for the expression evaluator.
"""

import re
from dataclasses import dataclass
from typing import List, Optional

# Token types
TOKEN_NUMBER = "NUMBER"
TOKEN_PLUS = "PLUS"
TOKEN_MINUS = "MINUS"
TOKEN_STAR = "STAR"
TOKEN_SLASH = "SLASH"
TOKEN_CARET = "CARET"
TOKEN_LPAREN = "LPAREN"
TOKEN_RPAREN = "RPAREN"
TOKEN_EOF = "EOF"


@dataclass
class Token:
    type: str
    value: Optional[str] = None
    pos: int = 0  # position in the input string


class LexerError(Exception):
    pass


class Lexer:
    _token_specification = [
        (TOKEN_NUMBER, r"(?:\d+\.\d*|\.\d+|\d+)"),
        (TOKEN_PLUS, r"\+"),
        (TOKEN_MINUS, r"-"),
        (TOKEN_STAR, r"\*"),
        (TOKEN_SLASH, r"/"),
        (TOKEN_CARET, r"\^"),
        (TOKEN_LPAREN, r"\("),
        (TOKEN_RPAREN, r"\)"),
        ("SKIP", r"[ \t]+"),
        ("MISMATCH", r"."),
    ]

    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.tokens: List[Token] = []
        self._compile_regex()
        self._tokenize()

    def _compile_regex(self):
        parts = []
        for name, pattern in self._token_specification:
            parts.append(f"(?P<{name}>{pattern})")
        self.regex = re.compile("|".join(parts))

    def _tokenize(self):
        for mo in self.regex.finditer(self.text):
            kind = mo.lastgroup
            value = mo.group()
            start = mo.start()
            if kind == "SKIP":
                continue
            elif kind == "MISMATCH":
                raise LexerError(f"Unexpected character '{value}' at position {start}")
            else:
                token = Token(type=kind, value=value, pos=start)
                self.tokens.append(token)
        self.tokens.append(Token(type=TOKEN_EOF, value=None, pos=len(self.text)))

    def get_tokens(self) -> List[Token]:
        return self.tokens