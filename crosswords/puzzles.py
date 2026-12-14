from crosswords.puzzle import DEMO_PUZZLE, Entry, Puzzle


SQUARE_PUZZLE = Puzzle(
    rows=("CAR", "APA", "RAC"),
    entries=(
        Entry("1A", "Vehicul tras de boi (3)", ((0, 0), (0, 1), (0, 2))),
        Entry("2A", "Lichid indispensabil vietii, fara diacritice (3)", ((1, 0), (1, 1), (1, 2))),
        Entry("3A", "Crustaceu cu clesti (3)", ((2, 0), (2, 1), (2, 2))),
        Entry("1D", "Vehicul tras de boi (3)", ((0, 0), (1, 0), (2, 0))),
        Entry("2D", "Lichid indispensabil vietii, fara diacritice (3)", ((0, 1), (1, 1), (2, 1))),
        Entry("3D", "Crustaceu cu clesti (3)", ((0, 2), (1, 2), (2, 2))),
    ),
)

PROGRAM_PUZZLE = Puzzle(
    rows=("PAT####", "R######", "OM#####", "G######", "RAM####", "A######", "MARE###"),
    entries=(
        Entry("1A", "Mobila pentru dormit (3)", ((0, 0), (0, 1), (0, 2))),
        Entry("2A", "Fiinta umana (2)", ((2, 0), (2, 1))),
        Entry("3A", "Memorie cu acces aleator (3)", ((4, 0), (4, 1), (4, 2))),
        Entry("4A", "Intindere de apa sarata (4)", ((6, 0), (6, 1), (6, 2), (6, 3))),
        Entry("1D", "Ansamblu de instructiuni executate de calculator (7)",
              tuple((row, 0) for row in range(7))),
    ),
)

EXPERT_PUZZLE = Puzzle(
    rows=(
        "ACHALASIA",
        "CRENIDENS",
        "HEXANDRIC",
        "ANABOLITE",
        "LINOLENIN",
        "ADDLEHEAD",
        "SERINETTE",
        "INITIATOR",
        "ASCENDERS",
    ),
    entries=(
        Entry("1A", "Boala esofagiana caracterizata prin imposibilitatea de relaxare (9)", ((0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8))),
        Entry("2A", "Gen de peste marin din familia Sparidae (9)", ((1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8))),
        Entry("3A", "Care are exact sase stigmate sau organe staminale (9)", ((2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8))),
        Entry("4A", "Produs rezultat in urma unei reactii anabolice (9)", ((3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8))),
        Entry("5A", "Glicerida derivata din acidul linolenic (9)", ((4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8))),
        Entry("6A", "Persoana confuza sau lipsita de buna judecata (9)", ((5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (5, 6), (5, 7), (5, 8))),
        Entry("7A", "Instrument mecanic folosit pentru antrenarea pasarilor (9)", ((6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (6, 6), (6, 7), (6, 8))),
        Entry("8A", "Factor sau persoana care pune in miscare un proces (9)", ((7, 0), (7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6), (7, 7), (7, 8))),
        Entry("9A", "Tiraje care se ridica sau persoane care urca (9)", ((8, 0), (8, 1), (8, 2), (8, 3), (8, 4), (8, 5), (8, 6), (8, 7), (8, 8))),
        Entry("1D", "Aceeasi formatie citita de sus in jos (9)", tuple((row, 0) for row in range(9))),
        Entry("2D", "A doua formatie citita de sus in jos (9)", tuple((row, 1) for row in range(9))),
        Entry("3D", "A treia formatie citita de sus in jos (9)", tuple((row, 2) for row in range(9))),
        Entry("4D", "A patra formatie citita de sus in jos (9)", tuple((row, 3) for row in range(9))),
        Entry("5D", "A cincea formatie citita de sus in jos (9)", tuple((row, 4) for row in range(9))),
        Entry("6D", "A sasea formatie citita de sus in jos (9)", tuple((row, 5) for row in range(9))),
        Entry("7D", "A saptea formatie citita de sus in jos (9)", tuple((row, 6) for row in range(9))),
        Entry("8D", "A opta formatie citita de sus in jos (9)", tuple((row, 7) for row in range(9))),
        Entry("9D", "Ultima formatie citita de sus in jos (9)", tuple((row, 8) for row in range(9))),
    ),
)

PATTERN_PUZZLE = Puzzle(
    rows=(
        "#######",
        "###F#S#",
        "###A#T#",
        "###C#A#",
        "###A#T#",
        "BRIDGE#",
        "###E###",
    ),
    entries=(
        Entry(
            "1D",
            "A structural design pattern that provides a simplified interface to a complex subsystem.",
            ((1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3)),
        ),
        Entry(
            "2D",
            "A behavioral design pattern that allows an object to change its behavior when its internal state changes.",
            ((1, 5), (2, 5), (3, 5), (4, 5), (5, 5)),
        ),
        Entry(
            "3A",
            "A structural design pattern that separates abstraction from implementation, allowing both to evolve independently.",
            ((5, 0), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5)),
        ),
    ),
)

PUZZLES = {
    "demo": DEMO_PUZZLE,
    "square": SQUARE_PUZZLE,
    "program": PROGRAM_PUZZLE,
    "expert": EXPERT_PUZZLE,
    "patterns": PATTERN_PUZZLE,
}
