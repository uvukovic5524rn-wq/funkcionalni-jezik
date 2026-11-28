import sys
from tokeni import Token, Kind

MAX_INT = 2**31 - 1

SIMBOLI = {
    '+': Kind.PLUS,
    '-': Kind.MINUS,
    '*': Kind.STAR,
    '/': Kind.SLASH,
    '%': Kind.PERCENT,
    '(': Kind.LPAREN,
    ')': Kind.RPAREN,
    ',': Kind.COMMA,
    '=': Kind.ASSIGN,
}

class LeksickaGreska(Exception):
    pass

def je_cifra(c):
    return '0' <= c <= '9'

def je_slovo(c):
    return 'a' <= c <= 'z' or 'A' <= c <= 'Z' or c == '_'

class Lekser:
    def __init__(self, source):
        self.source = source
        self.current = 0
        self.line = 1
        self.column = 1
        self.tokens = []

    def scan(self):
        while not self.at_end():
            self.scan_one()
        self.tokens.append(Token(Kind.EOF, "", self.line, self.column))
        return self.tokens

    def scan_one(self):
        start = self.current
        start_line, start_column = self.line, self.column
        c = self.consume()

        if c in ' \t\r\n':
            return

        if c == '/' and self.match('/'):
            while not self.at_end() and self.peek() != '\n':
                self.consume()
            return

        if je_cifra(c):
            self.broj(start, start_line, start_column)
            return

        if je_slovo(c):
            while je_slovo(self.peek()) or je_cifra(self.peek()):
                self.consume()
            self.dodaj(Kind.IDENT, start, start_line, start_column)
            return

        if c in SIMBOLI:
            self.dodaj(SIMBOLI[c], start, start_line, start_column)
            return

        raise LeksickaGreska(
            f"Leksička greška {start_line}:{start_column}: neočekivan znak '{c}'")

    def broj(self, start, start_line, start_column):
        while je_cifra(self.peek()):
            self.consume()

        if self.peek() == '.':
            if not je_cifra(self.peek_next()):
                raise LeksickaGreska(
                    f"Leksička greška {start_line}:{start_column}: "
                    f"realan broj mora imati cifre iza tačke")
            self.consume()
            while je_cifra(self.peek()):
                self.consume()
            self.dodaj(Kind.REAL, start, start_line, start_column)
            return

        text = self.source[start:self.current]
        if int(text) > MAX_INT:
            raise LeksickaGreska(
                f"Leksička greška {start_line}:{start_column}: "
                f"ceo broj je van opsega int: {text}")
        self.dodaj(Kind.INT, start, start_line, start_column)

    def dodaj(self, kind, start, line, column):
        text = self.source[start:self.current]
        self.tokens.append(Token(kind, text, line, column))

    def at_end(self):
        return self.current >= len(self.source)

    def peek(self):
        return '\0' if self.at_end() else self.source[self.current]

    def peek_next(self):
        if self.current + 1 >= len(self.source):
            return '\0'
        return self.source[self.current + 1]

    def consume(self):
        c = self.source[self.current]
        self.current += 1
        if c == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return c

    def match(self, expected):
        if self.at_end() or self.source[self.current] != expected:
            return False
        self.consume()
        return True


if __name__ == "__main__":
    with open(sys.argv[1], encoding="UTF-8") as f:
        kod = f.read()
    try:
        for t in Lekser(kod).scan():
            print(f"{t.line}:{t.column}\t{t.kind.name}\t{t.lexeme!r}")
    except LeksickaGreska as e:
        print(e)
        sys.exit(1)