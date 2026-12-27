"""Linear and bilinear table lookup. Queries are held at the table edge."""
from bisect import bisect_right


def _bracket(axis, v):
    v = min(max(v, axis[0]), axis[-1])
    i = min(bisect_right(axis, v) - 1, len(axis) - 2)
    return i, (v - axis[i]) / (axis[i + 1] - axis[i])


def interp1(axis, table, v):
    i, a = _bracket(axis, v)
    return (1 - a) * table[i] + a * table[i + 1]


def interp2(rows, cols, table, r, c):
    """table[row][col] at row coordinate r and column coordinate c."""
    i, a = _bracket(rows, r)
    j, b = _bracket(cols, c)
    return ((1 - a) * ((1 - b) * table[i][j] + b * table[i][j + 1])
            + a * ((1 - b) * table[i + 1][j] + b * table[i + 1][j + 1]))


def inside(axis, v):
    return axis[0] <= v <= axis[-1]
