"""NASA T-MATS gas property functions. Temperature in degR, enthalpy in BTU/lbm,
pressure in psia. `far` is the fuel-air ratio.

Ported from t2hc, h2tc, pt2sc and sp2tc in T-MATS v1.3.3 (D. K. Frederick, NASA
Glenn Research Center, Apache License 2.0). The inverse functions here use Newton
iteration on the same forward polynomials instead of the original secant loops.
"""
from bisect import bisect_right
from json import loads
from math import log
from pathlib import Path

_t = loads((Path(__file__).parent / "data" / "gas_tables.json").read_text())
_T = _t["TTTAB"]
_row = lambda kind, gas: list(zip(*(_t[c + kind + gas] for c in "ABCD")))
_H_AIR, _H_STOIC = _row("H", "AIR"), _row("H", "STOC")
_P_AIR, _P_STOIC = _row("P", "AIR"), _row("P", "STOC")


def _mix(far):
    """Moles of air and of stoichiometric products, 1/total moles, mole-mass ratio."""
    if far == 0:
        return 4.7642, 0.0, 0.2098988288, 0.0345194683
    moles = 4.7642 + far * 4.721362582
    return (4.7642 - far * 69.69056873, far * 74.411931335, 1 / moles,
            moles / (138.0148721 * (1 + far)))


def _poly(table, T):
    """Cubic value and slope on the segment that contains T."""
    i = max(bisect_right(_T, T) - 1, 0)
    d = T - _T[i]
    a, b, c, e = table[i]
    return ((e * d + c) * d + b) * d + a, (3 * e * d + 2 * c) * d + b


def _enthalpy(T, far):
    air, stoic, per_mole, mass = _mix(far)
    h, dh = _poly(_H_AIR, T)
    g, dg = _poly(_H_STOIC, T)
    z = per_mole * mass
    return (g * stoic + h * air) * z, (dg * stoic + dh * air) * z


def _entropy(P, T, far):
    air, stoic, per_mole, mass = _mix(far)
    h, dh = _poly(_P_AIR, T)
    g, dg = _poly(_P_STOIC, T)
    r = 1.98587 * mass
    phi = (g * stoic + h * air) * per_mole
    slope = (dg * stoic + dh * air) * per_mole * 0.5035576347 * r
    return (phi * 0.5035576347 - 23.0258509) * r - 0.1841304 - r * log(P / 14.696), slope


def _invert(f, target, guess):
    T = guess
    for _ in range(60):
        value, slope = f(T)
        step = (target - value) / slope
        T += step
        if abs(step) < 1e-10 * T:
            return T
    raise ArithmeticError(f"gas property inversion did not converge near {T:.1f} degR")


def t2h(T, far=0.0):
    return _enthalpy(T, far)[0]


def h2t(h, far=0.0):
    return _invert(lambda T: _enthalpy(T, far), h, 3.55 * h)


def pt2s(P, T, far=0.0):
    return _entropy(P, T, far)[0]


def sp2t(s, P, far=0.0):
    return _invert(lambda T: _entropy(P, T, far), s, 1000.0)
