"""How many ways do n bricks with 2 x 4 studs fit together? This program builds them all and counts.

    python3 count_bricks.py 3        (1, 24, 1560 ... with 4 bricks it needs a little patience)

A brick is (layer, x, y, turned). It covers 4 x 2 studs, or 2 x 4 when it is turned.
Two buildings are the same if you can turn one, flat on the table, so that it becomes the other."""
import sys


def size(turned):
    return (2, 4) if turned else (4, 2)


def touch(a, b):
    """Do a and b share a stud? One must lie exactly one layer above the other, and they must overlap."""
    (aw, ad), (bw, bd) = size(a[3]), size(b[3])
    return abs(a[0] - b[0]) == 1 and a[1] < b[1] + bw and b[1] < a[1] + aw and a[2] < b[2] + bd and b[2] < a[2] + ad


def bump(a, b):
    """Are a and b in the same place?"""
    (aw, ad), (bw, bd) = size(a[3]), size(b[3])
    return a[0] == b[0] and a[1] < b[1] + bw and b[1] < a[1] + aw and a[2] < b[2] + bd and b[2] < a[2] + ad


def quarter_turn(building):
    return [(z, -y - size(t)[1], x, 1 - t) for z, x, y, t in building]


def to_corner(building):
    """Move the building to the corner of the table, and list its bricks in order."""
    z0, x0, y0 = (min(b[i] for b in building) for i in range(3))
    return tuple(sorted((z - z0, x - x0, y - y0, t) for z, x, y, t in building))


def one_name(building):
    """Turn it four times and keep the smallest list: the same building always gets the same name."""
    names = []
    for _ in range(4):
        names.append(to_corner(building))
        building = quarter_turn(building)
    return min(names)


def places(brick):
    """Every place where one more brick can hold on to this one: 46 above and 46 below."""
    z, x, y, t = brick
    w, d = size(t)
    for up in (-1, 1):
        for turned in (0, 1):
            nw, nd = size(turned)
            for nx in range(x - nw + 1, x + w):
                for ny in range(y - nd + 1, y + d):
                    yield (z + up, nx, ny, turned)


def grow(buildings):
    """Add one brick to every building, in every place where it fits. A set keeps each name only once."""
    bigger = set()
    for building in buildings:
        for brick in building:
            for new in places(brick):
                if not any(bump(new, old) for old in building):
                    bigger.add(one_name(building + (new,)))
    return bigger


if __name__ == "__main__":
    buildings = {((0, 0, 0, 0),)}
    for n in range(1, (int(sys.argv[1]) if len(sys.argv) > 1 else 3) + 1):
        if n > 1:
            buildings = grow(buildings)
        print(n, "bricks:", len(buildings), "buildings")
