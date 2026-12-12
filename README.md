
# Mali funkcionalni jezik sa pattern matchingom

Projekat iz predmeta **Programski prevodioci**

---

## Sadržaj

- [O projektu](#o-projektu)
- [Karakteristike jezika](#karakteristike-jezika)
- [Sintaksa i primeri](#sintaksa-i-primeri)
- [Arhitektura prevodioca](#arhitektura-prevodioca)
- [Obrada grešaka](#obrada-grešaka)
- [Struktura projekta](#struktura-projekta)
- [Pokretanje](#pokretanje)
- [Testiranje](#testiranje)

---

## O projektu

Projekat se bavi razvojem malog funkcionalnog programskog jezika koji podržava definisanje funkcija, rekurziju i poklapanje obrazaca (*pattern matching*). Prevodilac je implementiran u programskom jeziku Python, bez korišćenja gotovih generatora leksera i parsera.

Jezik je namenjen pisanju jednostavnih matematičkih funkcija, kao što su faktorijal, Fibonačijevi brojevi i najveći zajednički delilac. Njegove mogućnosti su namerno ograničene kako bi se lakše pratili postupci analize i prevođenja programa.

Trenutno su implementirane leksička, sintaksna i semantička analiza, dok su interpretacija programa i generisanje JVM koda naredne faze razvoja.

## Karakteristike jezika

Jezik podržava:

- Definisanje funkcija pomoću jednog ili više pravila
- Rekurzivne pozive funkcija
- Poklapanje obrazaca sa konkretnim brojevima i promenljivama
- Cele i realne brojeve
- Aritmetičke operatore `+`, `-`, `*`, `/` i `%`
- Pozivanje funkcija unutar izraza
- Zagrade i unarni minus
- Komentare koji počinju oznakom `//`

Program se sastoji od definicija funkcija. Svaka funkcija može imati više pravila, koja se razlikuju prema obrascima argumenata. Predviđeno je da se pri izvršavanju pravila proveravaju redom kojim su napisana.

## Sintaksa i primeri

### Definisanje funkcija

Funkcija se definiše navođenjem naziva, obrazaca u zagradama i izraza nakon znaka jednakosti.

Primer funkcije za izračunavanje faktorijala:

```text
faktorijal(0) = 1
faktorijal(n) = n * faktorijal(n - 1)
```

Prvo pravilo predstavlja osnovni slučaj, dok se drugo koristi za rekurzivno izračunavanje. Obrazac `0` odgovara konkretnoj vrednosti, a obrazac `n` predstavlja promenljivu.

### Fibonačijevi brojevi

```text
fib(0) = 0
fib(1) = 1
fib(n) = fib(n - 1) + fib(n - 2)
```

Ovaj primer prikazuje funkciju sa dva osnovna slučaja i jednim rekurzivnim pravilom.

### Aritmetički izrazi

U telu funkcije mogu se koristiti aritmetičke operacije, promenljive i pozivi drugih funkcija.

```text
kvadrat(x) = x * x
zbir_kvadrata(a, b) = kvadrat(a) + kvadrat(b)
```

Parser vodi računa o prioritetu operatora, tako da množenje, deljenje i ostatak pri deljenju imaju prednost u odnosu na sabiranje i oduzimanje.

Detaljnija pravila zapisana su u fajlu [`docs/gramatika.txt`](docs/gramatika.txt), dok se dodatni primeri nalaze u direktorijumu [`examples`](examples).

## Arhitektura prevodioca

Prevodilac je podeljen na nekoliko faza koje se izvršavaju redom.

```text
       Izvorni kod
            |
            v
     Leksička analiza
            |
            v
          Tokeni
            |
            v
    Sintaksna analiza
            |
            v
           AST
            |
            v
    Semantička analiza
            |
            v
     Analiziran program
```

Interpretacija programa i generisanje JVM koda biće dodati u narednim fazama.

### Leksička analiza

Leksička analiza implementirana je u fajlu `lekser.py`. Njen zadatak je da izvorni kod podeli na tokene, kao što su identifikatori, brojevi, operatori i zagrade.

Prilikom analize preskaču se razmaci i komentari, a za svaki token čuvaju se njegova vrsta, zapis i položaj u izvornom kodu.

### Sintaksna analiza

Sintaksna analiza implementirana je u fajlu `parser.py`, korišćenjem rekurzivnog silaznog parsera.

Na osnovu prepoznatih tokena formira se apstraktno sintaksno stablo (AST), čija je struktura definisana u fajlu `ast_cvorovi.py`. U stablu se posebno predstavljaju definicije funkcija, obrasci, aritmetički izrazi i pozivi funkcija.

### Semantička analiza

Semantička analiza implementirana je u fajlu `semanticka.py`. Proverava se da li su funkcije i promenljive pravilno korišćene, da li broj argumenata odgovara definiciji funkcije i da li sva pravila iste funkcije imaju jednak broj obrazaca.

Pored toga, analizator prepoznaje ponovljene promenljive u obrascima i upozorava na nedostižna pravila ili slučajeve u kojima funkcija možda ne pokriva sve vrednosti argumenata.

## Obrada grešaka

Tokom obrade programa mogu se prijaviti različite vrste grešaka:

- **Leksičke greške** – nepoznati znakovi i nepravilno zapisani brojevi.
- **Sintaksne greške** – nepravilna struktura programa, poput nezatvorenih zagrada ili nedostajućih operanada.
- **Semantičke greške** – nedefinisane funkcije, pogrešan broj argumenata, nepoznate promenljive i druge nepravilnosti u njihovoj upotrebi.

Poruke o greškama sadrže položaj na kojem je problem prepoznat u izvornom kodu. Semantička analiza može prijaviti više grešaka tokom jedne provere, kao i upozorenja koja ne prekidaju obradu programa.

Primeri programa sa različitim vrstama grešaka nalaze se u direktorijumu [`examples`](examples).

## Struktura projekta

```text
funkcionalni-jezik/
├── src/
│   ├── main.py
│   ├── lekser.py
│   ├── tokeni.py
│   ├── parser.py
│   ├── ast_cvorovi.py
│   └── semanticka.py
│
├── tests/
│   ├── test_lex.py
│   ├── test_parse.py
│   └── test_semantika.py
│
├── examples/
│   ├── valid/
│   ├── lex_errors/
│   ├── parse_errors/
│   ├── semantic_errors/
│   └── semantic_warnings/
│
├── docs/
│   └── gramatika.txt
│
└── README.md
```

U direktorijumu `src` nalazi se kod prevodioca, `tests` sadrži automatske testove, a `examples` primere ispravnih i neispravnih programa. Gramatika jezika nalazi se u direktorijumu `docs`.

## Pokretanje

Za pokretanje projekta potreban je **Python 3**. Trenutno nisu potrebne dodatne biblioteke.

Iz glavnog direktorijuma projekta pokreće se komanda:

```bash
python3 src/main.py examples/valid/faktorijal.txt
```

Program učitava zadati fajl i izvršava leksičku, sintaksnu i semantičku analizu. Ukoliko nema grešaka, ispisuje se formirano apstraktno sintaksno stablo.

Trenutna verzija još ne izvršava funkcije, već proverava ispravnost programa i prikazuje njegovu strukturu.

## Testiranje

Za automatsko testiranje koristi se Python modul `unittest`.

Svi testovi pokreću se komandom:

```bash
python3 -m unittest discover -s tests -v
```

Rezultati testiranja trenutne verzije:

| Deo prevodioca | Broj testova |
|---|---:|
| Leksička analiza | 12 |
| Sintaksna analiza | 23 |
| Semantička analiza | 32 |
| **Ukupno** | **67** |

Svih 67 automatskih testova uspešno prolazi.

Pored automatskih testova, pripremljeni su primeri matematičkih funkcija, kao i primeri sa namerno napravljenim leksičkim, sintaksnim i semantičkim greškama.
