"""Figure of the pull request: TDDFT spectra with PBE0 of rubrene and silicon nanocrystals, (a)-(c) with the matrices A and B, (d)-(f) in the
Tamm-Dancoff approximation, and (g)-(j) run times of SCF and TDDFT with PBE and PBE0. Usage: python3 make_figure.py [folder with <system>/<method>[_TDA]/run.out]"""
import re, sys, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans", "font.size": 9})
RUNS = sys.argv[1] if len(sys.argv) > 1 else "."
BROADENING = 0.1  # Gaussian standard deviation (eV)
SYSTEMS = [("rubrene", "Rubrene C$_{42}$H$_{28}$ (70 atoms)", (1.5, 3.5)), ("Si45H56", "Si$_{45}$H$_{56}$ (101 atoms)", (3.4, 5.1)),
           ("Si110H90", "Si$_{110}$H$_{90}$ (200 atoms)", (2.5, 4.5)), ("Si244H144", "Si$_{244}$H$_{144}$ (388 atoms)", None)]
ORB, ORB_PBE, AUX = "TZVP-MOLOPT-PBE0-GTH", "TZVP-MOLOPT-PBE-GTH", "admm-tzp"
METHODS = {"PBE": ("0.55", f"PBE\n{ORB_PBE}"), "PBE0_four_centre": ("tab:orange", f"PBE0, four-centre integrals\n{ORB}"),
           "PBE0_four_centre_ADMM": ("tab:blue", f"PBE0, four-centre integrals\n{ORB}, ADMM: {AUX}"), "PBE0_RI_RS": ("tab:red", f"PBE0, RI-RS (this pull request)\n{ORB}"),
           "PBE0_RI_RS_ADMM": ("tab:purple", f"PBE0, RI-RS (this pull request)\n{ORB}, ADMM: {AUX}")}
NOT_CALCULATED = {("Si110H90", "PBE0_four_centre"): "Not calculated: 1.6 TB of integrals", ("Si244H144", "PBE0_four_centre"): "Not calculated: more than 1.6 TB of integrals",
                  ("Si244H144", "PBE0_four_centre_ADMM"): "SCF 221.7 (40), TDDFT not calculated"}  # scf_env_do_scf 13300.5 s
LINES = {"PBE0_four_centre": (4.0, "-"), "PBE0_four_centre_ADMM": (2.2, "-"), "PBE0_RI_RS": (1.3, "--")}
WHITE = dict(facecolor="white", edgecolor="none", pad=0.6)  # the grid does not go through the text
FRAME = dict(frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
def read(system, method):
    """Run time of the TDDFT part (s), largest memory of one MPI process (GiB), states (eV, oscillator strength), iterations,
    run time (s) and steps of the SCF; None if the run is not complete."""
    try: t = open(f"{RUNS}/{system}/{method}/run.out", errors="replace").read()
    except FileNotFoundError: return None
    w = re.findall(r"\n tddfpt  +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", t); m = re.findall(r"Estimated peak process memory \[MiB\] +(\d+)", t)
    if not w or "PROGRAM ENDED" not in t: return None
    s = [(float(a), float(b)) for a, b in re.findall(r"TDDFPT\| +\d+ +([\d.]+)(?: +[-\d.E+]+){3} +([\d.E+-]+) *\n", t)]
    return float(w[-1]), float(m[-1]) / 1024 if m else np.nan, s, int(re.search(r"TDDFPT run converged in (\d+)", t)[1]), \
        float(re.findall(r"\n scf_env_do_scf  +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", t)[-1]), int(re.search(r"outer SCF loop converged in +\d+ iterations or +(\d+) steps", t)[1])
def step(top):
    """Tick distance 1, 2 or 5 times a power of ten with about four ticks."""
    p = 10.0 ** np.floor(np.log10(top / 4)); return p * min((1, 2, 5, 10), key=lambda x: abs(x * p - top / 4))
def exponent(largest):
    """Power of ten of the axis: the largest value is between 4 and 40, for several integer tick labels."""
    return int(np.floor(np.log10(largest / 4)))
def spectra(ax, system, title, window, suffix):
    w = np.linspace(*window, 801)
    y = {m: sum(f * np.exp(-(w - e)**2 / 2 / BROADENING**2) / BROADENING / np.sqrt(2 * np.pi) for e, f in r[2]) for m in LINES if (r := read(system, m + suffix))}
    if y:
        n = exponent(max(v.max() for v in y.values()))
        for m, v in y.items(): ax.plot(w, v / 10.0**n, color=METHODS[m][0], lw=LINES[m][0], ls=LINES[m][1], label=METHODS[m][1])
        top = (1.25 if "PBE0_four_centre" in y else 1.5) * max(v.max() for v in y.values()) / 10.0**n; ax.set_ylim(0, top); ax.yaxis.set_major_locator(MultipleLocator(max(1, step(top))))
        ax.set_ylabel("Oscillator strength\ndensity (" + (f"10$^{{{n}}}$ " if n else "") + "eV$^{-1}$)")
    if "PBE0_four_centre" not in y: ax.text(0.97, 0.95, "Four-centre without ADMM:\nnot calculated", transform=ax.transAxes, ha="right", va="top", fontsize=7, color="0.3", bbox=WHITE)
    ax.set(title=title, xlabel="Excitation energy (eV)", xlim=window); ax.xaxis.set_major_locator(MultipleLocator(1)); ax.xaxis.set_minor_locator(MultipleLocator(0.2))
def run_times(ax, system, title, labels):
    """For every method three bars: SCF, TDDFT in the Tamm-Dancoff approximation, TDDFT with ABBA; the name is in the bar or, for a short bar, next to it."""
    r = {m: (read(system, m + "_TDA"), read(system, m)) for m in METHODS}
    top = 1.45 * max(t for p in r.values() for x in p if x for t in (x[0], x[4])) / 60
    for k, (m, (color, label)) in enumerate(METHODS.items()):
        tda, abba = r[m]
        if not abba: ax.text(0.01 * top, k, NOT_CALCULATED.get((system, m), "Not calculated"), va="center", fontsize=7, color="0.3", bbox=WHITE); continue
        for name, seconds, n, dy in (("SCF", abba[4], abba[5], -0.27), ("TDA", tda[0], tda[3], 0.0), ("ABBA", abba[0], abba[3], 0.27)):
            t = seconds / 60; inside = t > 0.022 * top * len(name) + 0.03 * top; ax.barh(k + dy, t, 0.25, color=color)
            if inside: ax.text(0.012 * top, k + dy, name, va="center", fontsize=6.5, color="white" if color != "tab:orange" else "black")
            ax.text(t + 0.012 * top, k + dy, ("" if inside else name + " ") + f"{t:.1f} ({n})", va="center", fontsize=6.5, bbox=WHITE)
    ax.set(title=title, xlabel="Run time (min)", xlim=(0, top), ylim=(len(METHODS) - 0.5, -0.62)); ax.set_yticks(range(len(METHODS)), [l.replace(", ADMM: ", ",\nADMM: ") for _, l in METHODS.values()] if labels else [""] * len(METHODS), fontsize=7)
    ax.xaxis.set_major_locator(MultipleLocator(max(1, step(top))))
if __name__ == "__main__":
    fig = plt.figure(figsize=(7.2, 11.6)); top = fig.add_gridspec(2, 3, left=0.095, right=0.985, top=0.904, bottom=0.592, wspace=0.42, hspace=0.85); low = fig.add_gridspec(2, 2, left=0.315, right=0.985, top=0.49, bottom=0.04, wspace=0.08, hspace=0.32)
    a = [fig.add_subplot(top[i, j]) for i in range(2) for j in range(3)] + [fig.add_subplot(low[i, j]) for i in range(2) for j in range(2)]
    for j, (s, t, w) in enumerate(SYSTEMS[:3]): spectra(a[j], s, t, w, ""); spectra(a[3 + j], s, t, w, "_TDA")
    for j, (s, t, w) in enumerate(SYSTEMS): run_times(a[6 + j], s, t, j % 2 == 0)
    for i, (x, l) in enumerate(zip(a, "abcdefghij")):
        x.title.set_fontsize(9); x.set_axisbelow(True); x.grid(True, color="0.85", linewidth=0.5, axis="both" if i < 6 else "x")
        x.text(0.03 if i < 6 else 0.98, 0.96, f"({l})", transform=x.transAxes, va="top", ha="left" if i < 6 else "right", fontweight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1))
    h, l = a[0].get_legend_handles_labels()
    fig.legend(h, l, loc="upper center", ncol=3, fontsize=7.5, columnspacing=1.4, handlelength=1.8, **FRAME)
    for y, text in ((0.929, "Spectra, full TDDFT with the matrices A and B (ABBA), Gaussian broadening 0.1 eV"), (0.740, "Spectra, Tamm-Dancoff approximation (TDA), Gaussian broadening 0.1 eV"), (0.515, "Run times on one node: SCF and TDDFT for ten excited states (TDA or ABBA);\nin brackets: number of SCF steps or TDDFT iterations")): fig.text(0.53, y, text, ha="center", fontweight="bold", fontsize=9)
    fig.savefig("full_tddft_ri_rs.png", dpi=200)
    for s, *_ in SYSTEMS:
        for m in METHODS:
            for x in ("_TDA", ""):
                r = read(s, m + x)
                if r: print(f"{s:10s} {m + x:26s} TDDFT {r[0]:8.1f} s  memory {r[1]:6.2f} GiB  {r[3]:2d} iterations  SCF {r[4]:7.1f} s {r[5]:3d} steps  states " + " ".join(f"{e:.4f}" for e, f in r[2][:10]))
