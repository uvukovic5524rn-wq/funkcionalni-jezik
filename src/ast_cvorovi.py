from dataclasses import dataclass
from typing import List, Union
from tokeni import Token

@dataclass(frozen=True)
class ObrazacBroj:
    token: Token

@dataclass(frozen=True)
class ObrazacPromenljiva:
    token: Token
    
Obrazac = Union[ObrazacBroj, ObrazacPromenljiva]

@dataclass(frozen=True)
class Broj:
    token: Token

@dataclass(frozen=True)
class Promenljiva:
    token: Token

@dataclass(frozen=True)
class Poziv:
    ime: Token
    argumenti: List["Izraz"]

@dataclass(frozen=True)
class Unarni:
    operator: Token
    operand: "Izraz"

@dataclass(frozen=True)
class Binarni:
    levo: "Izraz"
    operator: Token
    desno: "Izraz"

Izraz = Union[Broj, Promenljiva, Poziv, Unarni, Binarni]

@dataclass(frozen=True)
class Definicija:
    ime: Token
    obrasci: List[Obrazac]
    telo: Izraz

@dataclass(frozen=True)
class Program:
    definicije: List[Definicija]

def ispisi(cvor, uvlaka=0):
    pad = "  " * uvlaka
    if isinstance(cvor, Program):
        redovi = [pad + "Program"]
        for d in cvor.definicije:
            redovi.append(ispisi(d, uvlaka + 1))
        return "\n".join(redovi)
    if isinstance(cvor, Definicija):
        redovi = [f"{pad}Definicija {cvor.ime.lexeme}"]
        for o in cvor.obrasci:
            redovi.append(ispisi(o, uvlaka + 1))
        redovi.append(f"{pad}  =")
        redovi.append(ispisi(cvor.telo, uvlaka + 2))
        return "\n".join(redovi)
    if isinstance(cvor, ObrazacBroj):
        return f"{pad}ObrazacBroj {cvor.token.lexeme}"
    if isinstance(cvor, ObrazacPromenljiva):
        return f"{pad}ObrazacPromenljiva {cvor.token.lexeme}"
    if isinstance(cvor, Broj):
        return f"{pad}Broj {cvor.token.lexeme}"
    if isinstance(cvor, Promenljiva):
        return f"{pad}Promenljiva {cvor.token.lexeme}"
    if isinstance(cvor, Poziv):
        redovi = [f"{pad}Poziv {cvor.ime.lexeme}"]
        for a in cvor.argumenti:
            redovi.append(ispisi(a, uvlaka + 1))
        return "\n".join(redovi)
    if isinstance(cvor, Unarni):
        return f"{pad}Unarni {cvor.operator.lexeme}\n" + ispisi(cvor.operand, uvlaka + 1)
    if isinstance(cvor, Binarni):
        return (f"{pad}Binarni {cvor.operator.lexeme}\n"
                + ispisi(cvor.levo, uvlaka + 1) + "\n"
                + ispisi(cvor.desno, uvlaka + 1))
    raise TypeError(f"Nepoznat čvor: {cvor!r}")