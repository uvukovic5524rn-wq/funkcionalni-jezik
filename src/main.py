import sys
from lekser import Lekser, LeksickaGreska
from parser import Parser, SintaksnaGreska
from ast_cvorovi import ispisi

def main():
    if len(sys.argv) != 2:
        print("Upotreba: python3 src/main.py <fajl>")
        return 2
    with open(sys.argv[1], encoding="utf-8") as f:
        kod = f.read()
    try:
        tokeni = Lekser(kod).scan()
        stablo = Parser(tokeni).parse()
    except (LeksickaGreska, SintaksnaGreska) as e:
        print(e)
        return 1
    print(ispisi(stablo))
    return 0

if __name__ == "__main__":
    sys.exit(main())