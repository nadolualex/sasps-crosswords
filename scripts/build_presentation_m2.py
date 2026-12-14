"""M2 slides from the recorded measurements; never writes the M1 deck."""

import json

from scripts.build_presentation import AUTHORS, GOLD, MUTED, ROOT, TEAL, WHITE, Page, export

OUT = ROOT / "presentation/m2"


def build_pages(summary: dict, extension: dict, second_summary: dict | None = None) -> list[Page]:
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
           "indiciul last în ambele variante\ngrile mai mari, incluzând o grilă 7×7\ninterfață web cu căsuțe evidențiate\nmăsurători pe două calculatoare", GOLD, 18)
    pages.append(p)

    p = Page("Noul indiciu: last", 50,
             "Politica last selectează ultima căsuță nerezolvată dintr-o intrare. "
             "Dacă litera este goală sau greșită, o completează cu soluția corectă. "
             "Litera devenită vizibilă este blocată, iar indiciul nu consumă numere aleatorii.")
    p.text(.8, 1.85, 11.6, .9, "CAL  •  răspuns parțial:  - X L  →  - A L", 29, TEAL, True)
    p.text(.8, 3.0, 11.6, 1.5,
           "1. Săriți peste literele deja corecte.\n"
           "2. Completați ultima căsuță goală sau greșită.\n"
           "3. Pe un cuvânt rezolvat, last nu schimbă nimic.", 22)
    p.card(.8, 5.05, 11.6, 1.65, "Comportament comun",
           "Implementarea este echivalentă în if/elif și în Strategy.", size=19)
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

    p = Page("Interfața web și grila pattern", 40,
             "Am trecut după demonstrațiile în terminal și o interfață web cu căsuțe "
             "vizibile și căsuțe negre. La selectarea unei definiții, cuvântul corespunzător "
             "se evidențiază în galben. Grila redusă conține FACADE vertical, STATE vertical "
             "și BRIDGE orizontal, cu intersecții reale.")
    p.grid(.85, 2.0, .7, ("CAR", "APA", "RAC"))
    p.text(4.5, 2, 7.7, 2.6,
           "demo: 5×5, 11 căsuțe, 4 definiții\n\n"
           "pattern: 7×7, cu FACADE / STATE / BRIDGE\n\n"
           "interfață: API HTTP + pagină HTML/JavaScript", 23)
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
             "în rularea veche de referință. Timpul include tot apelul de indiciu, "
             "nu doar alegerea politicii. Rulările nu sunt comparate ca un before/after.")
    p.text(.7, 1.55, 5.75, .55,
           "MACBOOK M4 • macOS 26.6.2 • Python 3.13.2\nRULAREA 1",
           14, GOLD, True)
    p.text(6.75, 1.55, 5.75, .55,
           "MACBOOK PRO M1 PRO • macOS 14.7.1 • Python 3.12.1\nRULAREA 2",
           14, TEAL, True)
    p.text(.7, 2.15, 5.75, .35, "grilă/scenariu  C (µs/apel)  S (µs/apel)", 15, MUTED)
    p.text(6.75, 2.15, 5.75, .35, "grilă/scenariu  C (µs/apel)  S (µs/apel)", 15, MUTED)
    if second_summary:
        for index, (old_case, new_case) in enumerate(zip(summary["cases"], second_summary["cases"])):
            y = 2.55 + index * .34
            old_timing = old_case["timing"]
            old_m = old_timing["metrics"]
            new_timing = new_case["timing"]
            new_m = new_timing["metrics"]
            p.text(.7, y, 5.75, .32,
                   f"{old_case['puzzle']}/{old_case['workload']}  "
                   f"{old_m['conditional']['median']/1000:.3f}  "
                   f"{old_m['strategy']['median']/1000:.3f}", 15)
            p.text(6.75, y, 5.75, .32,
                   f"{new_case['puzzle']}/{new_case['workload']}  "
                   f"{new_m['conditional']['median']/1000:.3f}  "
                   f"{new_m['strategy']['median']/1000:.3f}", 15)
    p.text(.7, 5.75, 11.8, .85,
           "C = varianta cu if/elif • S = varianta Strategy\n"
           "Valorile sunt microsecunde pentru un singur apel de hint.",
           14, MUTED)
    pages.append(p)

    p = Page("Construcția jocului și memoria", 55,
             "Strategy creează pentru fiecare joc patru obiecte și un dicționar. De aici vin "
             "cei aproximativ 550 de octeți în plus. Construcția durează cu 2–3% mai mult. "
             "Memoria e măsurată cu tracemalloc, în procese diferite de cele cronometrate, "
             "și arată doar ce alocă Python. Am repetat măsurarea pe calculatorul actual și "
             "păstrăm replicile în results/m2-this-pc.")
    p.text(.7, 1.45, 5.75, .55,
           "MACBOOK M4 • macOS 26.6.2 • Python 3.13.2\nRULAREA ANTERIOARĂ",
           14, GOLD, True)
    p.text(6.75, 1.45, 5.75, .55,
           "MACBOOK PRO M1 PRO • macOS 14.7.1 • Python 3.12.1\nRULAREA 2",
           14, TEAL, True)
    p.text(.7, 2.05, 5.75, .35,
           "grilă  construcție C/S (µs/joc)  memorie C/S (B/joc)", 14, MUTED)
    p.text(6.75, 2.05, 5.75, .35,
           "grilă  construcție C/S (µs/joc)  memorie C/S (B/joc)", 14, MUTED)
    common_puzzles = ("demo", "square", "program")
    for index, puzzle_name in enumerate(common_puzzles):
        y = 2.48 + index * .72
        old_case = next(case for case in summary["construction"] if case["puzzle"] == puzzle_name)
        old_t = old_case["timing"]["metrics"]
        old_m = old_case["memory_retained"]["metrics"]
        p.text(.7, y, 5.75, .55,
               f"{puzzle_name}\n"
               f"{old_t['conditional']['median']/1000:.3f} / {old_t['strategy']['median']/1000:.3f}  •  "
               f"{old_m['conditional']['median']:.1f} / {old_m['strategy']['median']:.1f}", 14)
    if second_summary:
        for index, puzzle_name in enumerate((*common_puzzles, "patterns")):
            y = 2.48 + index * .72
            new_case = next(case for case in second_summary["construction"] if case["puzzle"] == puzzle_name)
            new_t = new_case["timing"]["metrics"]
            new_m = new_case["memory_retained"]["metrics"]
            p.text(6.75, y, 5.75, .55,
                   f"{puzzle_name}\n"
                   f"{new_t['conditional']['median']/1000:.3f} / {new_t['strategy']['median']/1000:.3f}  •  "
                   f"{new_m['conditional']['median']:.1f} / {new_m['strategy']['median']:.1f}", 14)
    p.text(.7, 5.55, 11.8, .8,
           "µs/joc = microsecunde necesare pentru construirea unei instanțe;\n"
           "B/joc = bytes Python reținuți, măsurați cu tracemalloc, împărțiți la 256 jocuri; C = if/elif, S = Strategy.",
           16, MUTED)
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
           "patru indicii și grile noi\ninterfață web cu highlight\nteste de echivalență, cu erori și RNG\ndiff și test înainte/după\ntimp, construcție și memorie\ndate brute și comenzi", size=20)
    p.card(6.8, 1.85, 5.9, 4.65, "M3, săptămâna 14",
           "mai multe grile și scenarii\nmai multe repetări pe două mașini\nanaliza construcției, memoriei și mentenanței\nîmbunătățirea interfeței și a UX-ului\nscalabilitatea cu mai multe politici\nprezentarea finală", GOLD, 18)
    pages.append(p)

    for index, page in enumerate(pages, 1):
        page.text(.55, .25, 12, .35, "SASPS  /  MILESTONE 2", 12, TEAL, True)
        page.text(.55, .78, 12.2, .7, page.title, 28, WHITE, True)
    return pages


def main() -> None:
    summary = json.loads((ROOT / "results/m2/measurements/summary.json").read_text())
    extension = json.loads((ROOT / "results/m2/extension.json").read_text())
    second_path = ROOT / "results/m2-this-pc/summary.json"
    second_summary = json.loads(second_path.read_text()) if second_path.exists() else None
    pages = build_pages(summary, extension, second_summary)
    if len(pages) != 11 or sum(page.seconds for page in pages) != 540:
        raise ValueError("Expected 11 slides and 540 seconds.")
    export(pages, output_dir=OUT, milestone=2,
           results_source="results/m2/measurements/summary.json",
           code_metrics_source="results/m2/extension.json")
    print(OUT / "SASPS_M2_Crosswords.pptx")


if __name__ == "__main__":
    main()
