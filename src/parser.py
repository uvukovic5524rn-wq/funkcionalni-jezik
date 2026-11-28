from tokeni import Token, Kind
from ast_cvorovi import (Program, Definicija, ObrazacBroj, ObrazacPromenljiva, Broj, Promenljiva, Poziv, Unarni, Binarni)

class SintaksnaGreska(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        if not tokens or tokens[-1].kind != Kind.EOF:
            raise ValueError("Parser očekuje listu tokena koja se završava sa EOF")
        self.tokens = tokens
        self.current = 0

    def parse(self):
        definicije = []
        while not self.check(Kind.EOF):
            definicije.append(self.definicija())
        self.consume(Kind.EOF, "očekuje se kraj programa")
        return Program(definicije)

    def definicija(self):
        ime = self.consume(Kind.IDENT, "očekuje se ime funkcije")
        self.consume(Kind.LPAREN, "očekuje se '(' posle imena funkcije")
        obrasci = [self.obrazac()]
        while self.match(Kind.COMMA):
            obrasci.append(self.obrazac())
        self.consume(Kind.RPAREN, "očekuje se ')' posle obrazaca")
        self.consume(Kind.ASSIGN, "očekuje se '=' posle zaglavlja funkcije")
        telo = self.izraz()
        return Definicija(ime, obrasci, telo)

    def obrazac(self):
        if self.match(Kind.INT, Kind.REAL):
            return ObrazacBroj(self.previous())
        if self.match(Kind.IDENT):
            return ObrazacPromenljiva(self.previous())
        raise self.greska(self.peek(), "očekuje se obrazac (broj ili ime promenljive)")

    def izraz(self):
        levo = self.clan()
        while self.match(Kind.PLUS, Kind.MINUS):
            operator = self.previous()
            levo = Binarni(levo, operator, self.clan())
        return levo

    def clan(self):
        levo = self.faktor()
        while self.match(Kind.STAR, Kind.SLASH, Kind.PERCENT):
            operator = self.previous()
            levo = Binarni(levo, operator, self.faktor())
        return levo

    def faktor(self):
        if self.match(Kind.MINUS):
            operator = self.previous()
            return Unarni(operator, self.faktor())
        return self.primarni()

    def primarni(self):
        if self.match(Kind.INT, Kind.REAL):
            return Broj(self.previous())
        if self.check(Kind.IDENT) and self.check_next(Kind.LPAREN):
            return self.poziv()
        if self.match(Kind.IDENT):
            return Promenljiva(self.previous())
        if self.match(Kind.LPAREN):
            u_zagradi = self.izraz()
            self.consume(Kind.RPAREN, "očekuje se ')' posle izraza")
            return u_zagradi
        raise self.greska(self.peek(), "očekuje se izraz")

    def poziv(self):
        ime = self.consume(Kind.IDENT, "očekuje se ime funkcije")
        self.consume(Kind.LPAREN, "očekuje se '(' posle imena funkcije")
        argumenti = []
        if not self.check(Kind.RPAREN):
            argumenti.append(self.izraz())
            while self.match(Kind.COMMA):
                argumenti.append(self.izraz())
        self.consume(Kind.RPAREN, "očekuje se ')' posle argumenata")
        return Poziv(ime, argumenti)

    def peek(self):
        return self.tokens[self.current]

    def previous(self):
        return self.tokens[self.current - 1]

    def check(self, kind):
        return self.peek().kind == kind

    def check_next(self, kind):
        if self.current + 1 >= len(self.tokens):
            return False
        return self.tokens[self.current + 1].kind == kind

    def match(self, *kinds):
        if self.peek().kind in kinds:
            if self.peek().kind != Kind.EOF:
                self.current += 1
            return True
        return False

    def consume(self, kind, poruka):
        if self.check(kind):
            token = self.peek()
            if kind != Kind.EOF:
                self.current += 1
            return token
        raise self.greska(self.peek(), poruka)

    def greska(self, token, poruka):
        pronadjeno = "kraj programa" if token.kind == Kind.EOF else f"'{token.lexeme}'"
        return SintaksnaGreska(
            f"Sintaksna greška {token.line}:{token.column}: {poruka} (pronađeno {pronadjeno})")