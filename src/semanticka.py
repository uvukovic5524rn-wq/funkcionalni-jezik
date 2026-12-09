from fractions import Fraction
from ast_cvorovi import (ObrazacBroj, ObrazacPromenljiva, Broj, Promenljiva, Poziv, Unarni, Binarni)

class Analizator:
    def __init__(self, program):
        self.program = program
        self.funkcije = {}
        self.greske = []
        self.upozorenja = []

    def analiziraj(self):
        self.grupisi_klauzule()
        for klauzule in self.funkcije.values():
            self.proveri_broj_obrazaca(klauzule)
            for klauzula in klauzule:
                self.proveri_klauzulu(klauzula)
            self.proveri_dostiznost(klauzule)
            self.proveri_potpunost(klauzule)
        return self.formatiraj(self.greske, "Semantička greška"), \
               self.formatiraj(self.upozorenja, "Upozorenje")

    def grupisi_klauzule(self):
        for definicija in self.program.definicije:
            self.funkcije.setdefault(definicija.ime.lexeme, []).append(definicija)

    def broj_obrazaca(self, ime):
        return len(self.funkcije[ime][0].obrasci)

    def proveri_broj_obrazaca(self, klauzule):
        prva = klauzule[0]
        for klauzula in klauzule[1:]:
            if len(klauzula.obrasci) != len(prva.obrasci):
                self.greska(klauzula.ime, f"funkcija '{klauzula.ime.lexeme}' ima različit broj obrazaca: " f"ovde {len(klauzula.obrasci)}, a u prvoj klauzuli (red {prva.ime.line}) " f"{len(prva.obrasci)}")

    def proveri_klauzulu(self, klauzula):
        promenljive = set()
        for obrazac in klauzula.obrasci:
            if isinstance(obrazac, ObrazacPromenljiva):
                ime = obrazac.token.lexeme
                if ime in promenljive:
                    self.greska(obrazac.token, f"promenljiva '{ime}' se ponavlja u obrascima iste klauzule")
                promenljive.add(ime)
        self.proveri_izraz(klauzula.telo, promenljive)

    def proveri_izraz(self, izraz, promenljive):
        if isinstance(izraz, Broj):
            return
        if isinstance(izraz, Promenljiva):
            ime = izraz.token.lexeme
            if ime not in promenljive:
                if ime in self.funkcije:
                    self.greska(izraz.token,
                                f"'{ime}' je funkcija i ne može se koristiti kao vrednost (potreban je poziv)")
                else:
                    self.greska(izraz.token, f"nepoznata promenljiva '{ime}'")
            return
        if isinstance(izraz, Poziv):
            self.proveri_poziv(izraz, promenljive)
            return
        if isinstance(izraz, Unarni):
            self.proveri_izraz(izraz.operand, promenljive)
            return
        if isinstance(izraz, Binarni):
            self.proveri_izraz(izraz.levo, promenljive)
            self.proveri_izraz(izraz.desno, promenljive)
            return
        raise TypeError(f"Nepoznat čvor: {izraz!r}")

    def proveri_poziv(self, poziv, promenljive):
        ime = poziv.ime.lexeme
        if ime in self.funkcije:
            ocekivano = self.broj_obrazaca(ime)
            if len(poziv.argumenti) != ocekivano:
                self.greska(poziv.ime, f"pogrešan broj argumenata za funkciju '{ime}' " f"(očekuje se {ocekivano}, dato {len(poziv.argumenti)})")
        elif ime in promenljive:
            self.greska(poziv.ime, f"'{ime}' je promenljiva, a ne funkcija")
        else:
            self.greska(poziv.ime, f"funkcija '{ime}' nije definisana")
        for argument in poziv.argumenti:
            self.proveri_izraz(argument, promenljive)

    def pokriva(self, raniji, kasniji):
        if isinstance(raniji, ObrazacPromenljiva):
            return True
        return (isinstance(kasniji, ObrazacBroj)
                and Fraction(raniji.token.lexeme) == Fraction(kasniji.token.lexeme))

    def proveri_dostiznost(self, klauzule):
        for j in range(1, len(klauzule)):
            for i in range(j):
                a, b = klauzule[i], klauzule[j]
                if len(a.obrasci) != len(b.obrasci):
                    continue
                if all(self.pokriva(x, y) for x, y in zip(a.obrasci, b.obrasci)):
                    self.upozorenje(b.ime, f"klauzula funkcije '{b.ime.lexeme}' se nikad ne primenjuje, " f"jer je pokriva prethodna klauzula (red {a.ime.line})")
                    break

    def proveri_potpunost(self, klauzule):
        for klauzula in klauzule:
            if all(isinstance(o, ObrazacPromenljiva) for o in klauzula.obrasci):
                return
        prva = klauzule[0]
        self.upozorenje(prva.ime,
                        f"funkcija '{prva.ime.lexeme}' možda ne pokriva sve vrednosti " f"(nijedna klauzula nema samo promenljive)")

    def greska(self, token, poruka):
        self.greske.append((token.line, token.column, poruka))

    def upozorenje(self, token, poruka):
        self.upozorenja.append((token.line, token.column, poruka))

    def formatiraj(self, stavke, naslov):
        return [f"{naslov} {red}:{kolona}: {poruka}" for red, kolona, poruka in sorted(stavke)]
