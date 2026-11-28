"""CLI verification & publication figure generator for ccgt-combined-cycle-sim."""

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ccgt_sim import (
    CLASSES,
    HHV_OVER_LHV,
    IPCC_CO2_T_PER_MWH_LHV,
    LHV_KWH_PER_SM3,
    ambient_sensitivity,
    carnot_exergy_factor,
    chp_utilization,
    compute_energy_balance,
    part_load_sensitivity,
)


def plot_efficiency_and_savings(balances: list[dict], out_path: str) -> None:
    plt.style.use("dark_background")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=160)
    fig.patch.set_facecolor("#0b101a")
    for ax in (ax1, ax2):
        ax.set_facecolor("#111827")
        ax.grid(axis="y", color="#263244", linestyle="--", linewidth=0.8, alpha=0.65)

    names = [b["name"].replace(" ", "\n") for b in balances]
    gt_vals = [b["gt_elec_pct"] for b in balances]
    st_vals = [b["st_elec_pct"] for b in balances]
    x = np.arange(len(names))

    ax1.bar(x, gt_vals, width=0.52, color="#f97316", label="Gaz Turbini (Brayton, LHV)")
    ax1.bar(x, st_vals, width=0.52, bottom=gt_vals, color="#38bdf8", label="+ HRSG & Buhar Turbini (Rankine)")
    for i, b in enumerate(balances):
        ax1.text(i, b["gt_elec_pct"] * 0.5, f"{b['gt_elec_pct']:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=10)
        ax1.text(i, b["eta_cc_lhv"] + 1.8, f"CCGT: {b['eta_cc_lhv']:.2f}% LHV\n(HHV: {b['eta_cc_hhv']:.1f}%)", ha="center", va="bottom", color="#e2e8f0", fontweight="bold", fontsize=9.5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(names, fontsize=9.5)
    ax1.set_ylim(0, 84)
    ax1.set_ylabel("Net Elektrik Verimi (%)", fontsize=10.5)
    ax1.set_title("Basit Cevrim vs. Kombine Cevrim Net Verim", fontsize=11.5, fontweight="bold", pad=12)
    ax1.legend(loc="upper left", fontsize=8.5, framealpha=0.55)

    sm3_k = [b["sm3_saved_per_1000mwh"] / 1000.0 for b in balances]
    co2_t = [b["co2_saved_per_1000mwh"] for b in balances]
    ax2.bar(x - 0.18, sm3_k, width=0.34, color="#34d399", label="Tasarruf Edilen Dogalgaz (bin Sm3 / 1000 MWh)")
    ax2.bar(x + 0.18, co2_t, width=0.34, color="#fbbf24", label="Azaltilan CO2 Emisyonu (ton / 1000 MWh)")
    for i, (s, c) in enumerate(zip(sm3_k, co2_t)):
        ax2.text(i - 0.18, s + 3.0, f"-{s:.1f}k", ha="center", va="bottom", color="#6ee7b7", fontweight="bold", fontsize=9)
        ax2.text(i + 0.18, c + 3.0, f"-{c:.0f}t", ha="center", va="bottom", color="#fde68a", fontweight="bold", fontsize=9)
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, fontsize=9.5)
    ax2.set_ylim(0, 210)
    ax2.set_ylabel("1.000 MWh Basina Tasarruf", fontsize=10.5)
    ax2.set_title("Ayni Elektrik Icin Yakit ve CO2 Kazanci (~1/3 Tasarruf)", fontsize=11.5, fontweight="bold", pad=12)
    ax2.legend(loc="upper right", fontsize=8.5, framealpha=0.35)

    fig.suptitle("CCGT Termodinamik Verim & Yakit Tasarrufu (ISO 15 C, %100 Yuk)", fontsize=13.5, fontweight="bold", color="#f8fafc", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def plot_partload_and_exergy(ge_balance: dict, out_path: str) -> None:
    plt.style.use("dark_background")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.8), dpi=160)
    fig.patch.set_facecolor("#0b101a")
    for ax in (ax1, ax2):
        ax.set_facecolor("#111827")
        ax.grid(True, color="#263244", linestyle="--", linewidth=0.8, alpha=0.65)

    pl = part_load_sensitivity(ge_balance["eta_cc_lhv"])
    loads = [r["load_pct"] for r in pl]
    etas = [r["eta_cc_pct"] for r in pl]
    ax1.plot(loads, etas, marker="o", linewidth=2.8, markersize=8, color="#38bdf8", label="Net LHV Verimi (%)")
    ax1.fill_between(loads, etas, 48, color="#38bdf8", alpha=0.14)
    for l_v, e_v in zip(loads, etas):
        ax1.text(l_v, e_v + 0.65, f"{e_v:.2f}%", ha="center", color="#f8fafc", fontweight="bold", fontsize=9.5)
    ax1.set_xlim(45, 106)
    ax1.set_ylim(48, 67)
    ax1.invert_xaxis()
    ax1.set_xlabel("Santral Yuk Orani (%)", fontsize=10.5)
    ax1.set_ylabel("Net LHV Verimi (%)", fontsize=10.5)
    ax1.set_title("GE 9HA.02 Kismi Yuk Hassasiyeti (%100 -> %50)", fontsize=11.5, fontweight="bold", pad=12)

    streams = [
        ("Kondenser\n(35 C)", 35.0, "#64748b"),
        ("Kondenser\n(40 C)", 40.0, "#ef4444"),
        ("Dusuk Sicaklik\nIsitma (70 C)", 70.0, "#fbbf24"),
        ("Klasik Sehir\nIsitma (100 C)", 100.0, "#34d399"),
    ]
    labels = [s[0] for s in streams]
    ex_vals = [carnot_exergy_factor(s[1], 15.0) * 100.0 for s in streams]
    cols = [s[2] for s in streams]
    bars = ax2.bar(np.arange(len(streams)), ex_vals, width=0.52, color=cols)
    for bar, v in zip(bars, ex_vals):
        ax2.text(bar.get_x() + bar.get_width() * 0.5, v + 0.7, f"{v:.2f}%", ha="center", color="white", fontweight="bold", fontsize=10)
    ax2.set_xticks(np.arange(len(streams)))
    ax2.set_xticklabels(labels, fontsize=9)
    ax2.set_ylim(0, 28)
    ax2.set_ylabel("Carnot Exergy Kalitesi (%)", fontsize=10.5)
    ax2.set_title("Termodinamik 2. Yasa: Kalan Isinin Exergy Kalitesi (T_ort = 15 C)", fontsize=11.5, fontweight="bold", pad=12)

    fig.suptitle("Saha Kosullari & Atik Isi Kalitesi Siniri (Neden Her Yerde Sehir Isitilamiyor?)", fontsize=13.5, fontweight="bold", color="#f8fafc", y=0.98)
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out_path, dpi=160)
    plt.close(fig)


def main() -> None:
    balances = [compute_energy_balance(tc) for tc in CLASSES]

    ge = next(b for b in balances if "9HA.02" in b["name"])
    si = next(b for b in balances if "SGT5-9000HL" in b["name"])
    assert 61.0 <= ge["eta_cc_lhv"] <= 64.5
    assert 63.0 <= si["eta_cc_lhv"] <= 65.0
    for b in balances:
        assert 30.0 <= b["rel_saving_pct"] <= 40.0
    assert 0.075 < carnot_exergy_factor(40.0, 15.0) < 0.085
    assert 0.22 < carnot_exergy_factor(100.0, 15.0) < 0.235

    os.makedirs("docs", exist_ok=True)
    plot_efficiency_and_savings(balances, "docs/ccgt_efficiency_and_savings.png")
    plot_partload_and_exergy(ge, "docs/ccgt_partload_and_exergy.png")

    print("=== DEVLOG #11: CCGT THERMODYNAMIC SENSITIVITY & ENERGY BALANCE ===")
    print(f"BOTAS HHV/LHV ratio = {HHV_OVER_LHV:.4f} | LHV = {LHV_KWH_PER_SM3:.3f} kWh/Sm3 | IPCC CO2 = {IPCC_CO2_T_PER_MWH_LHV:.3f} t/MWh_th\n")

    for b in balances:
        tot_el = b["gt_elec_pct"] + b["st_elec_pct"]
        closure = tot_el + b["condenser_reject_pct"] + b["hrsg_stack_loss_pct"] + b["gt_misc_loss_pct"]
        chp = chp_utilization(b, 0.65)
        print(
            f"{b['name']:<22} | SC={b['eta_gt_lhv']:.2f}% | CC={b['eta_cc_lhv']:.2f}% LHV "
            f"({b['eta_cc_hhv']:.2f}% HHV) | Save={b['rel_saving_pct']:.2f}% (-{b['sm3_saved_per_1000mwh']:,.0f} Sm3) | "
            f"Cond={b['condenser_reject_pct']:.2f}% | CHP={chp['total_util_lhv_pct']:.2f}% | Closure={closure:.2f}%"
        )

    print("\nAmbient sensitivity (GE 9HA.02):", ambient_sensitivity(ge["eta_cc_lhv"]))
    print("Part-load sensitivity (GE 9HA.02):", part_load_sensitivity(ge["eta_cc_lhv"]))
    print("\n[OK] Generated docs/ccgt_efficiency_and_savings.png and docs/ccgt_partload_and_exergy.png")
    print("ALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
