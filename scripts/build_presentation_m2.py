"""M2 slides from the recorded measurements; never writes the M1 deck."""

import json

from scripts.build_presentation import AUTHORS, GOLD, MUTED, ROOT, TEAL, WHITE, Page, export

OUT = ROOT / "presentation/m2"


def build_pages(summary: dict, extension: dict) -> list[Page]:
    pages = []
    p = Page("Crosswords: Strategy și if/elif, etapa M2", 25,
             "Suntem Nadolu Alex și Dalya Tobescu. La M1 am arătat prototipul și o primă "
             "măsurătoare. Pentru M2 am adăugat un tip nou de indiciu în ambele variante, "
             "încă două grile, și am refăcut măsurătorile în procese separate.")
    p.text(.8, 1.9, 11.6, 1.5,
           "Am adăugat un indiciu nou și am măsurat\ncât costă fiecare variantă", 32, TEAL, True)
    p.text(.8, 3.9, 11.5, .9, "Rezultate intermediare", 24)
    p.text(.8, 5.3, 11.5, .9, "\n".join(AUTHORS), 23, GOLD, True)
    pages.append(p)

    p = Page("Ce am adăugat față de M1", 35,
             "Jocul a rămas același. Am adăugat indiciul last, două grile și un benchmark "
             "care pornește procese separate. Rezultatele de la M1 le-am păstrat cum erau și "
             "nu le comparăm direct cu cele de acum, pentru că scenariile sunt diferite.")
    p.card(.6, 1.8, 5.95, 4.65, "La M1",
           "o singură grilă și trei indicii\nteste și demo în terminal\nprima măsurătoare, într-un proces", size=21)
    p.card(6.78, 1.8, 5.95, 4.65, "La M2",
           "indiciul last în ambele variante\nîncă două grile\nmăsurători în procese separate\ntimpul de construcție și memoria", GOLD, 21)
    pages.append(p)

    p = Page("Indiciul nou: ultima literă nerezolvată", 50,
             "Dacă jucătorul a scris liniuță, X, L în loc de CAL, indiciul last îi dă litera A, "
             "pentru că L e deja corectă. Litera primită rămâne blocată, iar indiciul nu "
             "folosește generatorul aleator. Am scris un test mic pentru last și l-am rulat "
             "pe codul de dinainte de M2: acolo ambele variante dau eroare. Pe codul actual trec.")
    p.text(.8, 1.85, 11.6, .9, "CAL:  - X L  →  - A L", 31, TEAL, True)
    p.text(.8, 3.0, 11.6, 1.4,
           "Indiciul caută ultima căsuță goală sau greșită din cuvânt.\n"
           "Aici L e deja corectă, așa că jocul completează A.", 22)
    p.card(.8, 4.6, 11.6, 2.1, "Același test, pe codul vechi și pe cel nou",
           "Înainte de M2, ambele variante resping last.\nDupă modificare, testul trece pe amândouă.", size=19)
    pages.append(p)

    p = Page("Unde intră indiciul nou", 45,
             "Game nu s-a schimbat. În varianta cu if/elif am adăugat o ramură, iar în Strategy "
             "o clasă LastLetterStrategy, pe care am pus-o în dicționar. Amândouă apelează "
             "aceeași funcție, last_cells, deci algoritmul este identic.")
    p.card(.6, 2.45, 2.6, 2.3, "Game", "stare, validare\nși RNG", size=19)
    p.arrow(3.3, 3.0, .55)
    p.arrow(3.3, 4.3, .55)
    p.card(4, 1.8, 4.1, 2.0, "ConditionalDispatcher", "first / random / word / last", size=18)
    p.card(4, 4.05, 4.1, 2.0, "StrategyDispatcher", "4 obiecte HintStrategy", GOLD, 18)
    p.arrow(8.25, 2.65, .55)
    p.arrow(8.25, 4.9, .55)
    p.card(8.95, 2.45, 3.75, 2.8, "policies.py", "aceleași funcții,\ninclusiv last_cells", size=21)
    pages.append(p)

    p = Page("Trei grile în loc de una", 40,
             "Pe lângă grila de la M1 avem un pătrat de 3 pe 3, în care fiecare literă face "
             "parte din două cuvinte, și o grilă cu PROGRAM pe verticală. Sunt tot grile mici. "
             "Le-am ales ca să avem intersecții și lungimi de cuvânt diferite.")
    p.grid(.85, 2.0, .7, ("CAR", "APA", "RAC"))
    p.text(.85, 4.5, 3.25, 1.0, "în square, fiecare\nliteră e în două cuvinte", 18, MUTED)
    p.text(4.5, 2, 7.7, 2.6,
           "demo: 5×5, 11 căsuțe, 4 definiții\n\n"
           "square: 3×3, 9 căsuțe, 6 definiții\n\n"
           "program: 7×7, 15 căsuțe, 5 definiții", 23)
    p.text(4.5, 5.3, 7.7, .8, "Ambele variante primesc aceleași grile și seed-uri.", 20, TEAL, True)
    pages.append(p)

    p = Page("Demo: last pe grila square", 70,
             "Rulăm comanda pe o singură linie. Primul indiciu pune R la finalul lui CAR, "
             "al doilea alege tot un R, pe coloana din stânga. Apoi scenariul completează "
             "restul grilei. Cu strategy ieșirea e identică, mai puțin prima linie. Dacă nu "
             "merge terminalul, arătăm grila de pe slide.")
    p.text(.7, 1.85, 11.8, .45, "Comanda se rulează pe o singură linie:", 18, MUTED)
    p.text(.7, 2.45, 11.8, .45,
           "python3 -m crosswords --variant conditional --puzzle square --seed 42 --demo",
           17, TEAL, True)
    p.text(.7, 3.4, 8.1, 1.85,
           "hint 1A last pune R la finalul lui CAR\nhint 1D random alege tot un R\napoi rulăm cu --variant strategy", 22)
    p.grid(9.4, 3.2, .8, ("CAR", "APA", "RAC"))
    p.text(.7, 5.9, 8.4, .45, "Cele două variante afișează aceiași pași.", 23, GOLD, True)
    pages.append(p)

    c = summary["config"]
    p = Page("Cum am măsurat", 65,
             f"Pentru fiecare caz pornim pe rând {c['workers']} procese Python noi. Fiecare proces "
             f"face {c['warmups']} perechi de încălzire, pe care le aruncăm, și apoi {c['repeats']} "
             "perechi măsurate, cu ordinea variantelor amestecată. În timer intră doar apelurile "
             "de indiciu. Calculăm mediana în fiecare proces și apoi mediana între procese, așa "
             "că nu tratăm fiecare joc ca pe o observație separată. Scenariul mixed combină "
             "indiciile, random le folosește doar pe cele aleatoare, iar repair pornește de la "
             "răspunsuri greșite.")
    p.card(.65, 1.85, 5.9, 4.65, "Timpul",
           f"{c['workers']} procese noi pentru fiecare caz\n"
           f"{c['warmups']} perechi de încălzire, apoi {c['repeats']} măsurate\n"
           f"{c['games']} de jocuri într-un lot\ncel puțin {c['min_ms']} ms măsurați pe eșantion\nordinea variantelor amestecată", size=20)
    p.card(6.8, 1.85, 5.9, 4.65, "Verificări",
           "scenariile mixed, random și repair\nstarea și RNG-ul comparate\nchecksum după fiecare lot\nmemoria, în alte procese\ntoate datele brute păstrate", GOLD, 20)
    pages.append(p)

    p = Page("Timpul unui apel de indiciu", 55,
             "Cifrele sunt în microsecunde pe apel. Raportul S/C este calculat pe perechi. "
             "În toate cele nouă cazuri Strategy a ieșit cu 4–5% mai lent. Diferența e mică "
             "și am văzut-o pe un singur calculator. Timpul include tot apelul de indiciu, "
             "nu doar alegerea politicii.")
    for x, w, text in ((.8, 4.6, "Grilă / scenariu"), (5.5, 2.0, "if/elif (µs)"),
                       (7.9, 2.3, "Strategy (µs)"), (10.6, 1.8, "Raport S/C")):
        p.text(x, 1.85, w, .4, text, 19, TEAL, True)
    for index, case in enumerate(summary["cases"]):
        y = 2.45 + index * .37
        m = case["timing"]["metrics"]
        values = (f"{case['puzzle']} / {case['workload']}",
                  f"{m['conditional']['median']/1000:.3f}",
                  f"{m['strategy']['median']/1000:.3f}",
                  f"{case['timing']['median_paired_strategy_over_conditional']:.3f}")
        for x, w, text in zip((.8, 5.5, 7.9, 10.6), (4.6, 2., 2.3, 1.8), values):
            p.text(x, y, w, .37, text, 18)
    p.text(.8, 6.25, 11.7, .5, "Q1–Q3 și toate eșantioanele sunt în results/m2/measurements.", 18, MUTED)
    pages.append(p)

    p = Page("Construcția jocului și memoria", 55,
             "Strategy creează pentru fiecare joc patru obiecte și un dicționar. De aici vin "
             "cei aproximativ 550 de octeți în plus. Construcția durează cu 2–3% mai mult. "
             "Memoria e măsurată cu tracemalloc, în procese diferite de cele cronometrate, "
             "și arată doar ce alocă Python. Nu am optimizat nicio variantă special pentru test.")
    p.text(.8, 1.85, 2.2, .4, "Grilă", 19, TEAL, True)
    p.text(3.4, 1.85, 4.5, .4, "Construcție: µs/joc (C / S)", 19, TEAL, True)
    p.text(8.3, 1.85, 4.1, .4, "Memorie: B/joc (C / S)", 19, TEAL, True)
    for index, case in enumerate(summary["construction"]):
        t, m = case["timing"]["metrics"], case["memory_retained"]["metrics"]
        p.text(.8, 2.65 + index * .75, 2.2, .5, case["puzzle"], 23)
        p.text(3.4, 2.65 + index * .75, 4.2, .5,
               f"{t['conditional']['median']/1000:.3f} / {t['strategy']['median']/1000:.3f}", 23)
        p.text(8.3, 2.65 + index * .75, 4.1, .5,
               f"{m['conditional']['median']:.1f} / {m['strategy']['median']:.1f}", 23)
    p.text(.8, 5.4, 11.7, .9,
           "C = condiționale, S = Strategy.\nMemoria reținută de Python pentru un lot de jocuri, împărțită la numărul lor.", 19, MUTED)
    pages.append(p)

    p = Page("Cât cod a cerut indiciul last", 45,
             "Diff-ul e făcut față de ultimul commit dinainte de M2. Funcția comună are cinci "
             "linii noi. În if/elif am adăugat trei linii, iar în Strategy șapte, pentru că a "
             "trebuit să scriem o clasă și s-o înregistrăm. Pentru extensia asta, Strategy a "
             "cerut mai mult cod. Nu am măsurat cât timp ne-a luat fiecare variantă.")
    labels = (("Comun: policies.py", "crosswords/policies.py"),
              ("if/elif: conditional.py", "crosswords/conditional.py"),
              ("Strategy: strategy.py", "crosswords/strategy.py"))
    for index, (label, name) in enumerate(labels):
        counts = extension["files"][name]
        p.text(.85, 2.0 + index * .8, 7.6, .55, label, 25)
        p.text(9.0, 2.0 + index * .8, 3.0, .55,
               f"+{counts['added']} / −{counts['removed']}", 25, GOLD, True)
    p.text(.85, 4.8, 11.6, 1.4,
           "Am numărat liniile din diff, inclusiv importurile.\n"
           "Avem o singură extensie, deci rezultatul spune puțin despre proiecte mari.", 22, MUTED)
    pages.append(p)

    p = Page("Ce am terminat și ce urmează la M3", 55,
             "Pentru M2 avem patru indicii, trei grile, testele de echivalență și măsurătorile, "
             "cu datele brute și comenzile de reproducere. Până la M3, în săptămâna 14, vrem să "
             "vedem cât de mult depind rezultatele de scenariu și să scriem articolul.")
    p.card(.65, 1.85, 5.9, 4.65, "M2, terminat",
           "patru indicii și trei grile\nteste de echivalență, cu erori și RNG\ndiff și test înainte/după\ntimp, construcție și memorie\ndate brute și comenzi", size=20)
    p.card(6.8, 1.85, 5.9, 4.65, "M3, săptămâna 14",
           "analiza finală și limitele ei\ncât depind rezultatele de scenariu\narticolul științific în PDF\nprezentarea finală", GOLD, 20)
    pages.append(p)

    p = Page("Ce am aflat până acum", 30,
             "Strategy ține fiecare indiciu în clasa lui, dar în proiectul nostru a cerut mai "
             "mult cod și a fost puțin mai lent. Cu patru indicii, varianta cu if/elif s-a "
             "extins la fel de ușor. Vedem la M3 dacă se schimbă ceva. Mulțumim.")
    p.text(.85, 1.95, 11.6, 1.3,
           "Strategy ține fiecare indiciu în clasa lui, dar la noi\na cerut mai mult cod și a fost puțin mai lent.", 26, TEAL, True)
    p.text(.85, 3.8, 11.6, 1.0,
           "Cu patru indicii, if/elif s-a extins la fel de ușor.\nAm măsurat pe un singur calculator și pe trei grile mici.", 22)
    p.text(.85, 5.5, 11.6, .9,
           "Date și protocol: results/m2/ și docs/M2_PROTOCOL.md\nSurse: Refactoring.Guru, pyperf, documentația tracemalloc.", 18, MUTED)
    pages.append(p)

    for index, page in enumerate(pages, 1):
        page.text(.55, .25, 12, .35, "SASPS  /  MILESTONE 2", 12, TEAL, True)
        page.text(.55, .78, 12.2, .7, page.title, 28, WHITE, True)
        page.text(.55, 7.13, 10.9, .25, "Crosswords  •  Rezultate intermediare  •  14.12.2026", 10, MUTED)
        page.text(12, 7.13, .75, .25, f"{index:02d} / {len(pages)}", 10, MUTED)
    return pages


def main() -> None:
    summary = json.loads((ROOT / "results/m2/measurements/summary.json").read_text())
    extension = json.loads((ROOT / "results/m2/extension.json").read_text())
    pages = build_pages(summary, extension)
    if len(pages) != 12 or sum(page.seconds for page in pages) != 570:
        raise ValueError("Expected 12 slides and 570 seconds.")
    export(pages, output_dir=OUT, milestone=2,
           results_source="results/m2/measurements/summary.json",
           code_metrics_source="results/m2/extension.json")
    print(OUT / "SASPS_M2_Crosswords.pptx")


if __name__ == "__main__":
    main()
