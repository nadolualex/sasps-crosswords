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

PUZZLES = {"demo": DEMO_PUZZLE, "square": SQUARE_PUZZLE, "program": PROGRAM_PUZZLE}
