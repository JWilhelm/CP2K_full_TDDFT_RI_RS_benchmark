"""Run time of the TDDFT part (full TDDFT, RI-RS) against the number of cores."""
import re, sys, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
sys.path.insert(0, ".."); from collect import read
plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9})
CURVES = {"indigo (30 atoms), 1 MPI process, 1, 2, 4 threads": ("tab:blue", "o-", [(1, "indigo_1x1"), (2, "indigo_1x2"), (4, "indigo_1x4")]),
          "indigo (30 atoms), 1, 2, 4 MPI processes, 1 thread": ("tab:cyan", "s-", [(1, "indigo_1x1"), (2, "indigo_2x1"), (4, "indigo_4x1")]),
          "rubrene (70 atoms), 8 MPI processes, 1 to 8 threads": ("tab:red", "o-", [(8, "rubrene_8x1"), (16, "rubrene_8x2"), (32, "rubrene_8x4"), (64, "rubrene_8x8")]),
          "rubrene (70 atoms), 16, 32, 48 MPI processes, 4 threads": ("tab:orange", "s-", [(64, "rubrene_16x4"), (128, "rubrene_32x4"), (192, "rubrene_48x4")]),
          "rubrene (70 atoms), 1, 2, 4 nodes, 24 MPI processes per node": ("0.3", "^-", [(192, "rubrene_1_nodes"), (384, "rubrene_2_nodes"), (768, "rubrene_4_nodes")])}
fig, a = plt.subplots(figsize=(5.2, 4.4))
for label, (color, style, points) in CURVES.items():
    a.plot([c for c, d in points], [read(f"{d}/run.out")["tddfpt"] for c, d in points], style, color=color, ms=5, label=label)
a.plot([1, 768], [446, 446 / 768], ":", color="0.6", lw=1, label="half the time with twice the cores"); a.set_xscale("log"); a.set_yscale("log"); a.set_xlim(0.8, 1000); a.set_ylim(20, 6000)
a.xaxis.set_major_locator(FixedLocator([1, 2, 5, 10, 20, 50, 100, 200, 500])); a.yaxis.set_major_locator(FixedLocator([20, 50, 100, 200, 500, 1000]))
for x in (a.xaxis, a.yaxis): x.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}")); x.set_minor_locator(NullLocator())
a.set(xlabel="Number of cores", ylabel="Run time of the TDDFT part (s)"); a.set_axisbelow(True); a.grid(True, color="0.85", linewidth=0.5)
a.legend(fontsize=7.5, loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1); fig.tight_layout(); fig.savefig("parallel_scaling.png", dpi=200)
