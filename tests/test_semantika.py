import glob
import os
import sys
import unittest
KOREN = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(KOREN, "src"))
from lekser import Lekser
from parser import Parser
from semanticka import Analizator

def analiziraj(kod):
    return Analizator(Parser(Lekser(kod).scan()).parse()).analiziraj()
    
def nedostizne(upozorenja):
    return [u for u in upozorenja if "nikad ne primenjuje" in u]

def primeri(folder):
    putanje = sorted(glob.glob(os.path.join(KOREN, "examples", folder, "*.txt")))
    assert putanje, f"nema primera u examples/{folder}"
    return putanje

class TestGreske(unittest.TestCase):
    
    def proveri(self, kod, deo_poruke):
        greske, _ = analiziraj(kod)
        self.assertEqual(len(greske), 1, greske)
        self.assertIn(deo_poruke, greske[0])

    def test_nedefinisana_funkcija(self):
        self.proveri("f(n) = g(n)", "funkcija 'g' nije definisana")

    def test_pogresan_broj_argumenata(self):
        self.proveri("zbir(a, b) = a + b\nf(n) = zbir(n)", "(očekuje se 2, dato 1)")

    def test_rekurzija_pogresan_broj_argumenata(self):
        self.proveri("f(0) = 1\nf(n) = f(n - 1, 0)", "(očekuje se 1, dato 2)")

    def test_razlicit_broj_obrazaca(self):
        self.proveri("f(0) = 1\nf(a, b) = a + b", "u prvoj klauzuli (red 1)")

    def test_nepoznata_promenljiva(self):
        self.proveri("f(n) = n + m", "nepoznata promenljiva 'm'")

    def test_promenljiva_iz_druge_klauzule(self):
        self.proveri("f(0) = n\nf(n) = n * 2", "nepoznata promenljiva 'n'")

    def test_ponovljena_promenljiva(self):
        self.proveri("f(a, a) = a", "se ponavlja")

    def test_funkcija_kao_vrednost(self):
        self.proveri("f(n) = f", "ne može se koristiti kao vrednost")

    def test_promenljiva_kao_funkcija(self):
        self.proveri("f(n) = n(2)", "je promenljiva, a ne funkcija")

    def test_poruka_ima_poziciju(self):
        greske, _ = analiziraj("f(n) = n + m")
        self.assertTrue(greske[0].startswith("Semantička greška 1:12"), greske[0])

    def test_vise_gresaka_odjednom(self):
        greske, _ = analiziraj("f(n) = a + b")
        self.assertEqual(len(greske), 2)

    def test_razlicite_greske_u_istom_programu(self):
        greske, _ = analiziraj("f(n) = g(n) + zbir(n) + m\nzbir(a, b) = a + b")
        self.assertEqual(len(greske), 3, greske)
        self.assertIn("funkcija 'g' nije definisana", greske[0])
        self.assertIn("pogrešan broj argumenata za funkciju 'zbir'", greske[1])
        self.assertIn("nepoznata promenljiva 'm'", greske[2])

class TestIspravno(unittest.TestCase):

    def test_medjusobna_rekurzija(self):
        greske, upozorenja = analiziraj("par(0) = 1\npar(n) = nepar(n - 1)\nnepar(0) = 0\nnepar(n) = par(n - 1)")
        self.assertEqual((greske, upozorenja), ([], []))

    def test_funkcija_i_promenljiva_istog_imena(self):
        greske, _ = analiziraj("g(x) = x\nf(g) = g(1) + g")
        self.assertEqual(greske, [])

    def test_redosled_definicija_nije_bitan(self):
        greske, _ = analiziraj("f(n) = g(n)\ng(n) = n")
        self.assertEqual(greske, [])

    def test_klauzule_nisu_uzastopne(self):
        greske, upozorenja = analiziraj("f(0) = 1\ng(n) = n\nf(n) = n")
        self.assertEqual((greske, upozorenja), ([], []))

class TestUpozorenja(unittest.TestCase):

    def test_promenljiva_pokriva_broj(self):
        _, upozorenja = analiziraj("f(n) = n\nf(0) = 1")
        self.assertEqual(len(upozorenja), 1)
        self.assertIn("nikad ne primenjuje", upozorenja[0])
        self.assertIn("Upozorenje 2:1", upozorenja[0])

    def test_isti_broj(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(0) = 2")
        self.assertEqual(len(nedostizne(upozorenja)), 1)

    def test_isti_broj_drugi_zapis(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(0.0) = 2\nf(n) = n")
        self.assertEqual(len(nedostizne(upozorenja)), 1)
        _, upozorenja = analiziraj("f(0.5) = 1\nf(0.50) = 2\nf(n) = n")
        self.assertEqual(len(nedostizne(upozorenja)), 1)

    def test_razlicite_vrednosti_nisu_nedostizne(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(0.5) = 2\nf(n) = n")
        self.assertEqual(upozorenja, [])

    def test_broj_ne_pokriva_promenljivu(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(n) = n")
        self.assertEqual(upozorenja, [])

    def test_razliciti_brojevi_nisu_nedostizni(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(1) = 1\nf(n) = n")
        self.assertEqual(upozorenja, [])

    def test_vise_obrazaca(self):
        _, upozorenja = analiziraj("f(a, b) = a\nf(0, 0) = 1")
        self.assertEqual(len(upozorenja), 1)

    def test_delimicno_pokrivanje_nije_nedostizno(self):
        _, upozorenja = analiziraj("f(0, b) = b\nf(a, 0) = a\nf(x, y) = x")
        self.assertEqual(upozorenja, [])

class TestPotpunost(unittest.TestCase):

    def test_bez_opste_klauzule(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(1) = 2")
        self.assertEqual(len(upozorenja), 1)
        self.assertIn("možda ne pokriva sve vrednosti", upozorenja[0])
        self.assertIn("Upozorenje 1:1", upozorenja[0])

    def test_sa_opstom_klauzulom(self):
        _, upozorenja = analiziraj("f(0) = 1\nf(n) = n")
        self.assertEqual(upozorenja, [])

    def test_opsta_klauzula_nije_na_kraju(self):
        _, upozorenja = analiziraj("f(n) = n\nf(0) = 1")
        self.assertEqual(len(upozorenja), 1)
        self.assertIn("nikad ne primenjuje", upozorenja[0])

    def test_vise_obrazaca_bez_opste(self):
        _, upozorenja = analiziraj("f(0, b) = b\nf(a, 0) = a")
        self.assertEqual(len(upozorenja), 1)
        self.assertIn("možda ne pokriva", upozorenja[0])

    def test_svaka_funkcija_posebno(self):
        _, upozorenja = analiziraj("f(0) = 1\ng(n) = n\nh(1) = 2")
        self.assertEqual(len(upozorenja), 2)

class TestPrimeri(unittest.TestCase):

    def analiziraj_fajl(self, putanja):
        with open(putanja, encoding="UTF-8") as f:
            return analiziraj(f.read())

    def test_ispravni_primeri_nemaju_gresaka_ni_upozorenja(self):
        for putanja in primeri("valid"):
            with self.subTest(fajl=os.path.basename(putanja)):
                self.assertEqual(self.analiziraj_fajl(putanja), ([], []))

    def test_semanticki_neispravni_primeri(self):
        for putanja in primeri("semantic_errors"):
            with self.subTest(fajl=os.path.basename(putanja)):
                greske, _ = self.analiziraj_fajl(putanja)
                self.assertTrue(greske)

    def test_primeri_sa_upozorenjima(self):
        for putanja in primeri("semantic_warnings"):
            with self.subTest(fajl=os.path.basename(putanja)):
                greske, upozorenja = self.analiziraj_fajl(putanja)
                self.assertEqual(greske, [])
                self.assertTrue(upozorenja)

if __name__ == "__main__":
    unittest.main()
