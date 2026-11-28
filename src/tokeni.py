from dataclasses import dataclass
from enum import Enum, auto

class Kind(Enum):
    IDENT = auto()
    INT = auto()
    REAL = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    LPAREN = auto()
    RPAREN = auto()
    COMMA = auto()
    ASSIGN = auto()
    EOF = auto()

@dataclass(frozen = True)
class Token:
    kind: Kind
    lexeme: str
    line: int
    column: int
