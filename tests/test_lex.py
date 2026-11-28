import os
import sys
import unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from lekser import Lekser, LeksickaGreska
from tokeni import Kind

def vrste(kod):
    return [t.kind for t in Lekser(kod).scan()][:-1]

class TestLekser(unittest.TestCase):

    def test_definicija(self):
        self.assertEqual(
            vrste("faktorijal(0) = 1"),
            [Kind.IDENT, Kind.LPAREN, Kind.INT, Kind.RPAREN, Kind.ASSIGN, Kind.INT])

    def test_uvek_zavrsava_sa_eof(self):
        self.assertEqual(Lekser("").scan()[-1].kind, Kind.EOF)

    def test_operatori(self):
        self.assertEqual(
            vrste("+ - * / % ,"),
            [Kind.PLUS, Kind.MINUS, Kind.STAR, Kind.SLASH, Kind.PERCENT, Kind.COMMA])

    def test_realan_i_ceo_broj(self):
        self.assertEqual(vrste("3 3.14"), [Kind.INT, Kind.REAL])

    def test_komentar_se_preskace(self):
        self.assertEqual(vrste("// samo komentar\n1"), [Kind.INT])

    def test_deljenje_nije_komentar(self):
        self.assertEqual(vrste("n / 10"), [Kind.IDENT, Kind.SLASH, Kind.INT])
        self.assertEqual(vrste("n/10"), [Kind.IDENT, Kind.SLASH, Kind.INT])

    def test_pozicije(self):
        tokeni = Lekser("f(0)\n  g").scan()
        g = tokeni[-2]
        self.assertEqual((g.lexeme, g.line, g.column), ("g", 2, 3))

    def test_najveci_int_prolazi(self):
        self.assertEqual(vrste("2147483647"), [Kind.INT])

    def test_nepoznat_znak(self):
        with self.assertRaises(LeksickaGreska):
            Lekser("f(n) = n @ 2").scan()

    def test_realan_bez_decimala(self):
        with self.assertRaises(LeksickaGreska):
            Lekser("f(n) = 3.").scan()

    def test_prevelik_ceo_broj(self):
        with self.assertRaises(LeksickaGreska):
            Lekser("f(n) = 2147483648").scan()

    def test_poruka_greske_ima_poziciju(self):
        with self.assertRaises(LeksickaGreska) as ctx:
            Lekser("f(n) = n @ 2").scan()
        self.assertIn("1:10", str(ctx.exception))

if __name__ == "__main__":
    unittest.main()