"""LEVEL 256: the screen of a small maze game, with a famous old bug inside.

  python3 level256.py 1       show the screen of level 1
  python3 level256.py 256     show the screen of level 256
  python3 level256.py test    count the fruit on the levels where things can go wrong
"""
import sys

LEFT_HALF = """
##############
#.......##....
#.#####.##.###
#o#####.##.###
#....##.##....
#.##.##.##.###
#.##.##.##.###
#.##....##.###
#.##.#####.###
#.##.#####.###
#.##..........
#.#####.######
#.#####.######
#.......###___
#######.###___
#######.###___
#.......###___
#.#########___
#.############
#....##....###
#.##.##.##.###
#.##.##.##.###
#.##....##....
#.#####.##.###
#.#####.##.###
#o##....##.###
#.##.#####.###
#.##.#####.###
#.............
##############
##############
"""

FRUIT = [0, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6] + [7] * 8          # one kind of fruit for each level
MEMORY = [n for kind in FRUIT for n in (128 + 4 * kind, kind)]   # each fruit: its picture, its colour
MEMORY += open(__file__, "rb").read()                            # what comes next in memory: this program


def byte(n):
    """One byte holds 0 to 255. After 255 comes 0. Before 0 comes 255."""
    return n % 256


def draw_fruit_row(level, draw):
    """One piece of fruit for each level, but never more than 7."""
    counter = level - 1                 # the game starts counting at 0
    fruit = byte(counter + 1)
    n = 0
    if fruit > 7:
        n = min(fruit, 19) - 7          # leave out the first ones
        fruit = 7
    place = 4
    while True:
        draw(MEMORY[2 * n], MEMORY[2 * n + 1], place)
        n = n + 1
        place = place + 2
        fruit = byte(fruit - 1)
        if fruit == 0:
            break


def where(place):
    """The screen is memory too: box 0 is at the bottom right. Two rows, then column after column."""
    if place < 64:
        return 34 + place // 32, 29 - place % 32
    return 2 + place % 32, 27 - (place - 64) // 32


def make_screen(level, stop_after=None):
    """The 36 rows of 28 boxes: [picture, colour] in each box. Also returns how many pieces of fruit were drawn."""
    screen = [[[32, 0] for _ in range(28)] for _ in range(36)]
    for r, half in enumerate(LEFT_HALF.split()):
        for c, box in enumerate((half + half[::-1]).replace("_", " ")):
            screen[r + 3][c] = [ord(box), 0]
    drawn = []

    def draw(picture, colour, place):
        if stop_after is None or len(drawn) < stop_after:
            for i, box in enumerate((place, place + 1, place + 32, place + 33)):
                r, c = where(box)
                if 0 <= c < 28:
                    screen[r][c] = [picture + i, colour]
        drawn.append(picture)

    draw_fruit_row(level, draw)
    return screen, drawn


def show(level):
    screen, drawn = make_screen(level)
    for row in screen:
        line = ""
        for picture, colour in row:
            letter = "@" if picture > 127 else chr(picture) if picture > 32 else " "
            line += "\033[%dm%s" % (90 + colour % 8 if letter not in "#.o" or colour else 34 if letter == "#" else 33, letter)
        print(line + "\033[0m")
    print("level", level, "drew", len(drawn), "pieces of fruit")


def test():
    for level in (1, 7, 8, 255, 256):
        drawn = len(make_screen(level)[1])
        print("level", level, "drew", drawn, "ok" if drawn == min(level, 7) else "WRONG, it should be %d" % min(level, 7))


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        test()
    else:
        show(int(sys.argv[1]) if sys.argv[1:] else 256)
