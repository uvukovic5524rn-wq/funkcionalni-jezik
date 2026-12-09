import glob
import os
import sys
import unittest
KOREN = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(KOREN, "src"))
from lekser import Lekser, LeksickaGreska
from parser import Parser, SintaksnaGreska
from ast_cvorovi import (Program, Definicija, ObrazacBroj, ObrazacPromenljiva, Broj, Promenljiva, Poziv, Unarni, Binarni)

def parsiraj(kod):
    return Parser(Lekser(kod).scan()).parse()

def telo(kod):
    return parsiraj(kod).definicije[0].telo

def primeri(folder):
    putanje = sorted(glob.glob(os.path.join(KOREN, "examples", folder, "*.txt")))
    assert putanje, f"nema primera u examples/{folder}"
    return putanje

class TestStablo(unittest.TestCase):
    
    def test_prazan_program(self):
        self.assertEqual(parsiraj("").definicije, [])
        self.assertEqual(parsiraj("// samo komentar\n").definicije, [])

    def test_obrasci(self):
        d = parsiraj("f(0, 1.5, n) = n").definicije[0]
        self.assertIsInstance(d.obrasci[0], ObrazacBroj)
        self.assertIsInstance(d.obrasci[1], ObrazacBroj)
        self.assertIsInstance(d.obrasci[2], ObrazacPromenljiva)

    def test_vise_klauzula_iste_funkcije(self):
        p = parsiraj("f(0) = 1\nf(n) = n")
        self.assertEqual([d.ime.lexeme for d in p.definicije], ["f", "f"])

    def test_prioritet_mnozenja(self):
        # 2 + 3 * 4  ->  2 + (3 * 4)
        t = telo("f(n) = 2 + 3 * 4")
        self.assertIsInstance(t, Binarni)
        self.assertEqual(t.operator.lexeme, "+")
        self.assertIsInstance(t.desno, Binarni)
        self.assertEqual(t.desno.operator.lexeme, "*")

    def test_leva_asocijativnost(self):
        # 10 - 3 - 2  ->  (10 - 3) - 2
        t = telo("f(n) = 10 - 3 - 2")
        self.assertEqual(t.desno.token.lexeme, "2")
        self.assertIsInstance(t.levo, Binarni)

    def test_zagrade_menjaju_redosled(self):
        t = telo("f(n) = (2 + 3) * 4")
        self.assertEqual(t.operator.lexeme, "*")
        self.assertIsInstance(t.levo, Binarni)

    def test_unarni_minus(self):
        # -2 * 3  ->  (-2) * 3
        t = telo("f(n) = -2 * 3")
        self.assertEqual(t.operator.lexeme, "*")
        self.assertIsInstance(t.levo, Unarni)

    def test_poziv_i_promenljiva(self):
        t = telo("f(n) = g(n, 1) + n")
        self.assertIsInstance(t.levo, Poziv)
        self.assertEqual(len(t.levo.argumenti), 2)
        self.assertIsInstance(t.desno, Promenljiva)

    def test_poziv_bez_argumenata(self):
        self.assertEqual(telo("f(n) = g()").argumenti, [])

    def test_novi_red_nije_bitan(self):
        self.assertEqual(len(parsiraj("f(0) = 1 g(0) = 2").definicije), 2)

    def test_broj(self):
        self.assertIsInstance(telo("f(n) = 1.5"), Broj)

class TestGreske(unittest.TestCase):

    def proveri(self, kod, deo_poruke):
        with self.assertRaises(SintaksnaGreska) as ctx:
            parsiraj(kod)
        self.assertIn(deo_poruke, str(ctx.exception))

    def test_nezatvorena_zagrada(self):
        self.proveri("f(n) = (n + 1", "očekuje se ')'")

    def test_nedostaje_jednako(self):
        self.proveri("f(n) n + 1", "očekuje se '='")

    def test_nedostaje_izraz(self):
        self.proveri("f(n) =", "očekuje se izraz")

    def test_operator_bez_operanda(self):
        self.proveri("f(n) = n +", "očekuje se izraz")

    def test_prazan_obrazac(self):
        self.proveri("f(, n) = 1", "očekuje se obrazac")

    def test_bez_obrazaca(self):
        self.proveri("f() = 1", "očekuje se obrazac")

    def test_izraz_u_obrascu(self):
        self.proveri("f(n + 1) = 2", "očekuje se ')'")

    def test_broj_na_pocetku_programa(self):
        self.proveri("5 = 3", "očekuje se ime funkcije")

    def test_poruka_ima_poziciju(self):
        self.proveri("f(n) = n +", "Sintaksna greška 1:11")
        self.proveri("f(n) n + 1", "Sintaksna greška 1:6")

class TestPrimeri(unittest.TestCase):

    def test_svi_ispravni_primeri_prolaze(self):
        for putanja in primeri("valid"):
            with self.subTest(fajl=os.path.basename(putanja)):
                with open(putanja, encoding="UTF-8") as f:
                    parsiraj(f.read())

    def test_leksicki_neispravni_primeri(self):
        for putanja in primeri("lex_errors"):
            with self.subTest(fajl=os.path.basename(putanja)):
                with open(putanja, encoding="UTF-8") as f:
                    with self.assertRaises(LeksickaGreska):
                        parsiraj(f.read())

    def test_sintaksno_neispravni_primeri(self):
        for putanja in primeri("parse_errors"):
            with self.subTest(fajl=os.path.basename(putanja)):
                with open(putanja, encoding="UTF-8") as f:
                    with self.assertRaises(SintaksnaGreska):
                        parsiraj(f.read())

if __name__ == "__main__":
    unittest.main()