"""Figure of the pull request: spectra of rubrene, run time of the TDDFT step and memory for four dyes."""
import re, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from collect import read
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9})
BROADENING = 0.1  # Gaussian standard deviation (eV)
DYES = [("naphthalene", 18), ("indigo", 30), ("Nile red", 42), ("rubrene", 70)]  # name, number of atoms
def lines(path):
    t = open(path, errors="replace").read()
    s = [(float(m[1]), float(m[2])) for m in re.finditer(r"TDDFPT\| +\d+ +([\d.]+)(?: +[-\d.E+]+){3} +([\d.E+-]+) *\n", t)]
    return np.array(s).T
def runs(dye): return (f"tamm_dancoff_before_after/{dye.replace("Nile ", "nile_")}_master_1/run.out", f"dyes/{dye.replace("Nile ", "nile_")}/four_centre/run.out", f"dyes/{dye.replace("Nile ", "nile_")}/ri_rs/run.out")
STYLE = [("0.55", "Tamm-Dancoff, four-centre\n(current CP2K master)"), ("tab:blue", "full TDDFT, four-centre\n(this pull request)"), ("tab:red", "full TDDFT, RI-RS\n(this pull request)")]
fig, ax = plt.subplots(1, 3, figsize=(9.0, 3.1), gridspec_kw={"width_ratios": [1.15, 1, 1]})
w = np.linspace(1.5, 3.5, 801)
for i, (p, (c, l)) in enumerate(zip(runs("rubrene"), STYLE)):
    E, f = lines(p); s = sum(a * np.exp(-(w - e)**2 / 2 / BROADENING**2) / BROADENING / np.sqrt(2 * np.pi) for e, a in zip(E, f))
    ax[0].plot(w, s, color=c, lw=[1.4, 3.4, 1.4][i], ls=["-", "-", "--"][i], zorder=[3, 2, 4][i], label=l)
ax[0].set(xlabel="Excitation energy (eV)", ylabel="Absorption of rubrene,\noscillator strength per eV", xlim=(1.5, 3.5)); ax[0].xaxis.set_major_locator(MultipleLocator(1)); ax[0].xaxis.set_minor_locator(MultipleLocator(0.1)); ax[0].yaxis.set_major_locator(MultipleLocator(1)); ax[0].yaxis.set_minor_locator(MultipleLocator(0.1)); ax[0].set_ylim(0, 1.2)
for a, key, scale, label in ((ax[1], "tddfpt", 1, "Run time of the TDDFT part (s)"), (ax[2], "mem", 1/1024, "Peak memory per MPI process (GiB)")):
    for k, (c, l) in enumerate(STYLE):
        a.bar(np.arange(4) + 0.27 * (k - 1), [read(runs(d)[k])[key] * scale for d, n in DYES], 0.25, color=c)
    a.set_xticks(range(4), [f"{d.capitalize() if d[0].islower() else d}\n({n} atoms)" for d, n in DYES], fontsize=7.5); a.set(ylabel=label)
ax[1].yaxis.set_major_locator(MultipleLocator(100)); ax[1].yaxis.set_minor_locator(MultipleLocator(20)); ax[2].yaxis.set_major_locator(MultipleLocator(1)); ax[2].yaxis.set_minor_locator(MultipleLocator(0.2)); ax[2].set_ylim(0, 5)
for a, l in zip(ax, "abc"):
    a.set_axisbelow(True); a.grid(True, color="0.85", linewidth=0.5); a.grid(True, which="minor", axis="y", color="0.93", linewidth=0.4); a.text(0.03, 0.97, f"({l})", transform=a.transAxes, va="top", bbox=dict(facecolor="white", edgecolor="none", pad=1))
h, l = ax[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.tight_layout(rect=(0, 0, 1, 0.84)); fig.savefig("full_tddft_ri_rs.png", dpi=200)
