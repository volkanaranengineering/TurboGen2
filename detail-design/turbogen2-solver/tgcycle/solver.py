"""Steady matching of compressor, cooled turbine and exhaust.

Ported from refined/TG*/cycle_400.m and verify_envelope.m. Internal units follow
T-MATS (lbm, psia, degR, BTU). Results are reported in SI units.
"""
from math import sqrt

import numpy as np

from . import electrical, gas
from .machine import Ambient, Machine
from .maps import inside, interp1, interp2

T_STD, P_STD = 518.67, 14.695951
JOULE, GRAVITY = 778.169233, 32.174049
BTU_S_TO_W = 1.414853 * 745.6998715822702
LBM_TO_KG = 0.45359237


class NoMatch(ArithmeticError):
    """No balanced operating point was found inside the maps."""


def _cycle(m, amb, rpm, demand_W, Rline, PRt, fuel):
    """Gas path for one trial point. Returns three residuals and the state."""
    d, C, H = m.design, m.compressor, m.turbine
    T2 = amb.T_R
    P2 = Pa = amb.P_psia

    nc = rpm / sqrt(T2 / T_STD) / C["Nref_rpm"]
    look = lambda name: interp2(C["speed"], C["Rline"], C[name], nc, Rline)
    W = look("Wc_lbm_s") * (P2 / P_STD) / sqrt(T2 / T_STD)
    PRc, eta_c = look("PR"), look("eta") + m.d_eta_compressor
    h2 = gas.t2h(T2)
    P3 = P2 * PRc
    h3 = h2 + (gas.t2h(gas.sp2t(gas.pt2s(P2, T2), P3)) - h2) / eta_c

    # Cooling air bypasses the burner. The turbine map efficiency refers to the
    # flow after all of it has mixed back in, ahead of the first row.
    heat = fuel * d["LHV_BTU_lbm"] * d["burner_efficiency"]
    Wb = W * (1 - d["cooling_fraction"])
    T4 = gas.h2t((Wb * h3 + heat) / (Wb + fuel), fuel / Wb)
    Wg, far = W + fuel, fuel / W
    h4 = (W * h3 + heat) / Wg
    Tm = gas.h2t(h4, far)

    P4 = P3 * (1 - d["burner_dP"])
    P5 = P4 / max(PRt, 1.01)
    nt = rpm / sqrt(T4 / T_STD) / H["Nref_rpm"]
    eta_t = interp2(H["speed"], H["PR"], H["eta"], nt, PRt) + m.d_eta_turbine
    capacity = interp2(H["speed"], H["PR"], H["Wc_lbm_s"], nt, PRt)
    h5 = h4 - eta_t * (h4 - gas.t2h(gas.sp2t(gas.pt2s(P4, Tm, far), P5, far), far))
    T5 = gas.h2t(h5, far)

    P6 = P5 * (1 - d["duct_dP"])
    Ts = gas.sp2t(gas.pt2s(max(P6, Pa), T5, far), Pa, far)
    rho = Pa * 144 / (interp1(d["gas_R_FAR"], d["gas_R"], far) * Ts * JOULE)
    v = sqrt(max(0.0, 2 * (h5 - gas.t2h(Ts, far)) * GRAVITY * JOULE))
    Wn = d["exhaust_area_in2"] * rho * v / 144

    Pt = Wg * (h4 - h5) * BTU_S_TO_W
    Pc = W * (h3 - h2) * BTU_S_TO_W
    residual = np.array([Wg * sqrt(T4 / T_STD) / (P4 / P_STD) - capacity,
                         Wg - Wn, (Pt - Pc - demand_W) / 200000])
    state = dict(
        air_kg_s=W * LBM_TO_KG, fuel_kg_h=fuel * LBM_TO_KG * 3600,
        T3_K=gas.h2t(h3) / 1.8, T4_K=T4 / 1.8, mixed_K=Tm / 1.8, T5_K=T5 / 1.8,
        P3_kPa=P3 * 6.894757293, exhaust_head=P6 / Pa,
        PRc=PRc, etaC=eta_c, PRt=PRt, etaT=eta_t, Rline=Rline, C_Nc=nc, T_Nc=nt,
        Pt_kW=Pt / 1000, Pc_kW=Pc / 1000,
        map_inside=inside(C["Rline"], Rline) and inside(C["speed"], nc)
        and inside(H["speed"], nt) and inside(H["PR"], PRt))
    return residual, state


def solve(machine: Machine, ambient: Ambient, load_fraction=1.0, rpm=None):
    """Match one steady point and return its state with a `valid` flag.

    Raises NoMatch if the flow and power balance cannot be closed.
    """
    m, d = machine, machine.design
    if rpm is None:
        rpm = d["speed_rpm"] * m.speed_fraction(ambient)
    load_W = load_fraction * d["electrical_W"]
    e = electrical.trim(m.electrical, rpm, load_W)
    demand = e["shaft_W"] + m.shaft_drag_W(rpm)
    nc = rpm / sqrt(ambient.T_R / T_STD) / m.compressor["Nref_rpm"]

    def point(x):
        # x: compressor Rline, exhaust pressure head and fuel, both scaled
        PRc = interp2(m.compressor["speed"], m.compressor["Rline"], m.compressor["PR"], nc, x[0])
        PRt = PRc * (1 - d["burner_dP"]) * (1 - d["duct_dP"]) / (1 + 0.04 * x[1])
        return _cycle(m, ambient, rpm, demand, x[0], PRt, x[2] * d["fuel_scale_lbm_s"])

    x = np.array([2.0, 0.6, 1.0])
    r, state = point(x)
    err = abs(r).max()
    for _ in range(40):
        if err < 1e-10:
            break
        J = np.column_stack([(point(x + h)[0] - r) / 1e-6 for h in 1e-6 * np.eye(3)])
        try:
            step = np.linalg.solve(J, r)
        except np.linalg.LinAlgError:
            break
        for k in range(12):
            y = x - step / 2 ** k
            if 1 <= y[0] <= 3 and y[1] > 0.01 and y[2] > 0.01:
                r_new, s_new = point(y)
                if abs(r_new).max() < err:
                    x, r, state, err = y, r_new, s_new, abs(r_new).max()
                    break
        else:
            break
    if err > 1e-7:
        raise NoMatch(f"{m.name} at {ambient.altitude_ft:.0f} ft, {ambient.isa_offset_C:+.0f} C, "
                      f"{load_W / 1000:.0f} kW: residual {err:.1e} near Rline {x[0]:.2f}")

    tip = rpm / d["speed_rpm"] * d["max_tip_speed_m_s"]
    state.update(ft=ambient.altitude_ft, delta_C=ambient.isa_offset_C, rpm=rpm, DC_kW=load_W / 1000,
                 shaft_kW=e["shaft_W"] / 1000, torque_Nm=e["torque_Nm"], line_A=e["line_A"],
                 generator_loss_kW=e["generator_loss_W"] / 1000,
                 rectifier_loss_kW=e["rectifier_loss_W"] / 1000, tip_m_s=tip, residual=err,
                 SFC_g_kWh=state["fuel_kg_h"] / load_W * 1e6)
    state["valid"] = bool(state["map_inside"] and e["within_limits"] and state["exhaust_head"] > 1
                          and state["T4_K"] < d["T4_limit_K"] and tip <= 700)
    return state
