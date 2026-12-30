"""Ten lowest excited states with PBE0: deviation of ADMM and RI-RS from the exact four-centre integrals (states_deviation_abba.png, states_deviation_tamm_dancoff.png), and the
excitation energies and oscillator strengths of all states as tables (states.md). Usage: python3 make_figure_states.py [folder with <system>/<method>[_TDA]/run.out]"""
import numpy as np
from make_figure import FRAME, LINES, METHODS, SYSTEMS, plt, read
from matplotlib.ticker import MultipleLocator
STATES = np.arange(1, 11)
DARK = 1.0E-4  # states with a smaller oscillator strength are dark: no relative deviation
EXACT = "PBE0_four_centre"
EQUATIONS = (("", "ABBA", "states_deviation_abba"), ("_TDA", "Tamm-Dancoff approximation", "states_deviation_tamm_dancoff"))
runs = {(s, m, x): np.array(r[2][:10]) for s, *_ in SYSTEMS for m in LINES for x, *_ in EQUATIONS if (r := read(s, m + x))}
for x, equation, name in EQUATIONS:
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 4.8), sharex=True); fig.subplots_adjust(left=0.115, right=0.985, top=0.81, bottom=0.095, wspace=0.2, hspace=0.12)
    for (system, title, _), column in zip(SYSTEMS[:2], axes.T):
        column[0].set_title(title, fontsize=9)
        if (system, EXACT, x) in runs:
            energy, strength = runs[system, EXACT, x].T; bright = strength > DARK
            for m, label in (("PBE0_four_centre_ADMM", "four-centre integrals with ADMM (admm-tzp)"), ("PBE0_RI_RS", "RI-RS (this pull request)")):
                e, f = runs[system, m, x].T; rirs = m == "PBE0_RI_RS"
                style = dict(marker="o", ls="none", ms=4 if rirs else 8, color=METHODS[m][0], mfc=METHODS[m][0] if rirs else "none", mew=1.3, label=label)
                column[0].plot(STATES, 1000 * (e - energy), **style); column[1].plot(STATES[bright], 100 * (f / strength - 1)[bright], **style)
                print(system, equation, m, "largest |dE| (meV) %.2f, largest |df/f| (%%) of the bright states %.2f" % (1000 * abs(e - energy).max(), 100 * abs(f / strength - 1)[bright].max()))
        column[0].set_ylim(-18, 6); column[0].yaxis.set_major_locator(MultipleLocator(5)); column[1].set(xlabel="Excited state", xlim=(0.4, 10.6)); column[1].set_xticks(STATES)
        column[1].set_ylim(-25, 25); column[1].yaxis.set_major_locator(MultipleLocator(10))
    axes[0, 0].set_ylabel("Deviation of the\nexcitation energy (meV)"); axes[1, 0].set_ylabel("Relative deviation of the\noscillator strength $f$ (%)")
    for ax in axes[1]: ax.text(0.5, 0.03, "Only states with $f$ > 10$^{-4}$ (four-centre)", transform=ax.transAxes, ha="center", fontsize=9)
    for ax, l in zip(axes.flat, "abcd"):
        ax.axhline(0, color="black", lw=0.8, zorder=1); ax.set_axisbelow(True); ax.grid(True, color="0.85", linewidth=0.5)
        ax.text(0.015, 0.96, f"({l})", transform=ax.transAxes, va="top", fontweight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1))
    h, l = axes[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="upper center", ncol=2, fontsize=8, **FRAME)
    fig.text(0.53, 0.88, f"{equation}, PBE0, TZVP-MOLOPT-PBE0-GTH:\ndeviation from the four-centre integrals without ADMM", ha="center", fontweight="bold", fontsize=9)
    fig.savefig(name + ".png", dpi=200); plt.close(fig)
table = []
for x, equation, *_ in EQUATIONS:
    for system, title, _ in SYSTEMS[:3]:
        table += [f"\n**{title.replace('$', '').replace('_{', '<sub>').replace('}', '</sub>')}, {equation}**\n", "| State | " + " | ".join(f"{q}, {t}" for q in ("*E* (eV)", "*f*") for t in ("four-centre", "ADMM", "RI-RS")) + " |", "|" + "---|" * 7]
        value = lambda m, i, k, digits: f"{runs[system, m, x][i, k]:.{digits}f}" if (system, m, x) in runs else "–"
        table += [f"| {i + 1} | " + " | ".join([value(m, i, 0, 3) for m in LINES] + [value(m, i, 1, 4) for m in LINES]) + " |" for i in range(10)]
open("states.md", "w").write("\n".join(table) + "\n")
