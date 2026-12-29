"""Deviation of the excitation energies of CP2K from PySCF for every state of every calculation without ADMM."""
import json, os, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from show import read
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9})
MOLECULES = [("H2O", "H$_2$O"), ("H2CO", "H$_2$CO"), ("NH2", "NH$_2$"), ("CH3S", "CH$_3$S")]
def reference(case, kind):
    dense = f"reference/dense_{case}.json"
    return json.load(open(dense))[kind] if os.path.exists(dense) else json.load(open(f"reference/{case}.json"))[kind]["E"]
fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
largest = {}
for a, exchange, functionals, title in ((ax[0], "four_centre", ("PBE", "PBE0", "HSE06"), "Four-centre integrals"), (ax[1], "ri_rs", ("PBE0", "HSE06"), "RI-RS")):
    labels = []
    for m, name in MOLECULES:
        for f in functionals:
            x = len(labels); labels.append(f"{name}, {f}")
            for kind, marker, color in (("tda", "o", "tab:blue"), ("full", "x", "tab:red")):
                states = read(f"runs/{m}_{f}/no_admm_{exchange}_{kind}/run.out")["states"]
                d = [1000 * (s[0] - r) for s, r in zip(states, reference(f"{m}_{f}", kind))]
                if (m, f, kind) == ("CH3S", "PBE", "tda"): d = d[:7]  # state 8 is missing in CP2K, see README.md
                largest.setdefault((exchange, kind), []).extend(abs(v) for v in d)
                a.plot([x] * len(d), d, marker, color=color, ms=6 if marker == "o" else 4.5, mfc="none", mew=1, ls="", label={"tda": "Tamm-Dancoff", "full": "full TDDFT"}[kind] if x == 0 else None)
    a.set_xticks(range(len(labels)), labels, rotation=60, ha="right", rotation_mode="anchor", fontsize=8); a.set_title(title, fontsize=9)
    a.yaxis.set_major_locator(MultipleLocator(10)); a.yaxis.set_minor_locator(MultipleLocator(2)); a.set_ylim(-10, 30); a.set_axisbelow(True)
    a.grid(True, color="0.85", linewidth=0.5); a.grid(True, which="minor", axis="y", color="0.93", linewidth=0.4)
ax[0].set_ylabel("Excitation energy,\nCP2K $-$ PySCF (meV)"); ax[0].legend(loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
for a, l in zip(ax, "ab"): a.text(0.03, 0.96, f"({l})", transform=a.transAxes, va="top")
fig.tight_layout(); fig.savefig("comparison_with_pyscf.png", dpi=200)
for k, v in largest.items(): print(k, len(v), "states, largest deviation", round(max(v), 1), "meV")
