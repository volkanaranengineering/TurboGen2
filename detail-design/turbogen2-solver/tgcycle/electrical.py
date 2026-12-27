"""Alternator, rectifier and cable at steady state."""
from math import pi, sqrt

from .maps import inside, interp2


def chain(p, rpm, torque):
    omega = rpm * pi / 30
    shaft = torque * omega
    eta_g = interp2(p["gen_T"], p["gen_N"], p["gen_eta"], torque, rpm)
    ac = eta_g * shaft
    v = p["Ke_LLpeak_V_rpm"] * rpm / sqrt(6)
    i = ac / max(3 * v * p["power_factor"], 1)
    eta_r = interp2(p["rect_I"], p["rect_V"], p["rect_eta"], i, v)
    return dict(torque_Nm=torque, shaft_W=shaft, ac_W=ac, dc_W=eta_r * ac, line_A=i,
                generator_loss_W=shaft - ac, rectifier_loss_W=(1 - eta_r) * ac,
                map_inside=inside(p["gen_N"], rpm) and inside(p["gen_T"], torque)
                and inside(p["rect_V"], v) and inside(p["rect_I"], i))


def trim(p, rpm, load_W):
    """Shaft torque that delivers load_W to the bus, and the resulting state."""
    amps = load_W / p["Vref"]
    source = load_W + p["Rline_ohm"] * amps ** 2
    lo, hi = 0.0, p["rated_Nm"]
    if chain(p, rpm, hi)["dc_W"] < source:
        raise ValueError(f"{load_W / 1000:.0f} kW needs more than rated torque at {rpm:.0f} rpm")
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if chain(p, rpm, mid)["dc_W"] < source else (lo, mid)
    e = chain(p, rpm, (lo + hi) / 2)
    e["within_limits"] = (e["map_inside"] and e["line_A"] <= p["Iac_max_A"]
                          and amps <= p["Iload_max_A"] and source / p["Vref"] <= p["Igen_max_A"] * (1 + p["Rline_ohm"] * amps / p["Vref"])
                          and e["shaft_W"] <= p["rated_W"]
                          and p["Ke_LLpeak_V_rpm"] * rpm <= p["modulation_limit"] * p["Vref"])
    return e
