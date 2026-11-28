"""
Devlog #11: Combined Cycle Gas Turbine (CCGT) Thermodynamic Energy Balance & Sensitivity Model.

Compares Simple Cycle Gas Turbine (Brayton) vs. Combined Cycle (Brayton + HRSG + Rankine)
across F-Class fleet, GE Vernova 9HA.02, and Siemens Energy SGT5-9000HL reference classes,
with LHV/HHV conversion, ambient temperature sensitivity, part-load curve, and CHP recovery.
"""

from dataclasses import dataclass

BOTAS_HHV_KCAL_SM3 = 9155.0
BOTAS_LHV_KCAL_SM3 = 8250.0
HHV_OVER_LHV = BOTAS_HHV_KCAL_SM3 / BOTAS_LHV_KCAL_SM3  # ~1.1097
LHV_KWH_PER_SM3 = 9.595  # 8250 kcal / 860 kcal/kWh
IPCC_CO2_T_PER_MWH_LHV = 0.202  # 56.1 kg CO2/GJ * 3.6 GJ/MWh = 0.20196 tCO2/MWh_th


@dataclass(frozen=True)
class TurbineClass:
    name: str
    eta_gt: float
    f_loss_gt: float
    eta_hrsg: float
    eta_st: float
    t_exh_c: float


CLASSES = [
    TurbineClass("F-Class Fleet", eta_gt=0.390, f_loss_gt=0.015, eta_hrsg=0.850, eta_st=0.400, t_exh_c=605.0),
    TurbineClass("GE Vernova 9HA.02", eta_gt=0.430, f_loss_gt=0.015, eta_hrsg=0.860, eta_st=0.420, t_exh_c=630.0),
    TurbineClass("Siemens SGT5-9000HL", eta_gt=0.435, f_loss_gt=0.015, eta_hrsg=0.870, eta_st=0.428, t_exh_c=670.0),
]


def compute_energy_balance(tc: TurbineClass) -> dict:
    """Compute 100% fuel LHV energy accounting and savings vs simple cycle."""
    exhaust_frac = 1.0 - tc.eta_gt - tc.f_loss_gt
    eta_st_contrib = exhaust_frac * tc.eta_hrsg * tc.eta_st
    eta_cc = tc.eta_gt + eta_st_contrib

    gt_elec_pct = tc.eta_gt * 100.0
    st_elec_pct = eta_st_contrib * 100.0
    gt_misc_loss_pct = tc.f_loss_gt * 100.0
    hrsg_stack_loss_pct = exhaust_frac * (1.0 - tc.eta_hrsg) * 100.0
    condenser_reject_pct = exhaust_frac * tc.eta_hrsg * (1.0 - tc.eta_st) * 100.0

    total_pct = gt_elec_pct + st_elec_pct + gt_misc_loss_pct + hrsg_stack_loss_pct + condenser_reject_pct
    assert abs(total_pct - 100.0) < 1e-9, f"Energy closure failed: {total_pct}"

    eta_gt_hhv = tc.eta_gt / HHV_OVER_LHV
    eta_cc_hhv = eta_cc / HHV_OVER_LHV
    rel_fuel_saving_pct = (1.0 - tc.eta_gt / eta_cc) * 100.0

    fuel_sc_mwh_th = 1000.0 / tc.eta_gt
    fuel_cc_mwh_th = 1000.0 / eta_cc
    fuel_saved_mwh_th = fuel_sc_mwh_th - fuel_cc_mwh_th
    sm3_saved = (fuel_saved_mwh_th * 1000.0) / LHV_KWH_PER_SM3
    co2_saved_t = fuel_saved_mwh_th * IPCC_CO2_T_PER_MWH_LHV

    return {
        "name": tc.name,
        "t_exh_c": tc.t_exh_c,
        "eta_gt_lhv": tc.eta_gt * 100.0,
        "eta_cc_lhv": eta_cc * 100.0,
        "eta_gt_hhv": eta_gt_hhv * 100.0,
        "eta_cc_hhv": eta_cc_hhv * 100.0,
        "rel_saving_pct": rel_fuel_saving_pct,
        "sm3_saved_per_1000mwh": sm3_saved,
        "co2_saved_per_1000mwh": co2_saved_t,
        "gt_elec_pct": gt_elec_pct,
        "st_elec_pct": st_elec_pct,
        "condenser_reject_pct": condenser_reject_pct,
        "hrsg_stack_loss_pct": hrsg_stack_loss_pct,
        "gt_misc_loss_pct": gt_misc_loss_pct,
    }


def ambient_sensitivity(base_eta_cc_pct: float) -> list[dict]:
    """Model ambient air temperature effect above ISO 15 C on GT power and CCGT efficiency."""
    rows = []
    for t_amb in (15, 25, 35, 45):
        dt = t_amb - 15
        rows.append({
            "t_amb": t_amb,
            "rel_power_pct": 100.0 - 0.65 * dt,
            "eta_cc_pct": base_eta_cc_pct - 0.09 * dt,
        })
    return rows


def part_load_sensitivity(base_eta_cc_pct: float) -> list[dict]:
    """Empirical CCGT net efficiency drop across 100% -> 50% load (1x1 heavy-duty baseline)."""
    return [
        {"load_pct": ld, "eta_cc_pct": base_eta_cc_pct + d}
        for ld, d in [(100, 0.0), (80, -2.6), (60, -6.6), (50, -9.6)]
    ]


def chp_utilization(balance: dict, recovery_frac: float = 0.65) -> dict:
    """Evaluate district/process heat recovery from condenser rejection (2nd Law residual)."""
    recovered_heat_pct = balance["condenser_reject_pct"] * recovery_frac
    return {
        "name": balance["name"],
        "elec_lhv_pct": balance["eta_cc_lhv"],
        "recovered_heat_pct": recovered_heat_pct,
        "total_util_lhv_pct": balance["eta_cc_lhv"] + recovered_heat_pct,
    }


def carnot_exergy_factor(t_hot_c: float, t_amb_c: float = 15.0) -> float:
    """Compute dimensionless Carnot exergy quality factor 1 - T_amb / T_hot."""
    return 1.0 - (t_amb_c + 273.15) / (t_hot_c + 273.15)
