"""Excitation energies of small molecules with CP2K: Tamm-Dancoff and full linear response, one folder per case."""
import os, sys
MOLECULES = {  # geometry in Angstrom, multiplicity
 "H2O":   ("O 0 0 0\nH 0 -0.757136 0.580545\nH 0 0.757136 0.580545", 1),
 "H2CO":  ("C 0 0 -0.5296\nO 0 0 0.6741\nH 0 0.9359 -1.1097\nH 0 -0.9359 -1.1097", 1),
 "NH2":   ("N 0 0 0.14\nH 0 0.80 -0.49\nH 0 -0.80 -0.49", 2),
 "CH3S":  ("S 0 0 1.0\nC 0 0 -0.8\nH 1.03 0 -1.15\nH -0.515 0.892 -1.15\nH -0.515 -0.892 -1.15", 2),
}
Q = {"H": 1, "C": 4, "N": 5, "O": 6, "S": 6}
ORB = lambda e: f"DZVP-MOLOPT-SR-GTH-q{Q[e]}"
AUX = lambda e: f"admm-dzp-q{Q[e]}"
# pseudopotentials: GTH-PBE for PBE, GTH-PBE0 for the hybrid functionals
POT = lambda e, func: ("GTH_POTENTIALS", f"GTH-PBE-q{Q[e]}") if func == "PBE" else ("POTENTIAL_UZH", f"GTH-PBE0-q{Q[e]}")
PBE = "&PBE\nSCALE_X {}\n&END PBE\n"
FUNCTIONALS = {
 "PBE":   (PBE.format("1.0"), None),
 "PBE0":  (PBE.format("0.75"), "POTENTIAL_TYPE COULOMB"),
 "HSE06": (PBE.format("0.0") + "&XWPBE\nSCALE_X -0.25\nSCALE_X0 1.0\nOMEGA 0.11\n&END XWPBE\n", "POTENTIAL_TYPE SHORTRANGE\nOMEGA 0.11"),
}
FOUR = "&SCREENING\nEPS_SCHWARZ 1.0E-10\n&END SCREENING\n&MEMORY\nMAX_MEMORY 3000\n&END MEMORY\n"
RIRS = "&RI_RS\n&AUTO_RI\nRI_AO_RATIO 5\n&END AUTO_RI\n&GRID_OPTIMIZATION\nRS_AO_RATIO 12\n&END GRID_OPTIMIZATION\n&END RI_RS\n"
def text(mol, func, admm, exchange, tda, states, form="LENGTH", extra="", dft_extra=""):
    xyz, mult = MOLECULES[mol]; semi, pot = FUNCTIONALS[func]
    kinds = "".join(f"&KIND {e}\nBASIS_SET ORB {ORB(e)}\nBASIS_SET AUX_FIT {ORB(e) if admm == 'admm_exact' else AUX(e)}\nPOTENTIAL {POT(e, func)[1]}\n&END KIND\n"
                    for e in dict.fromkeys(l.split()[0] for l in xyz.splitlines()))
    aux = "&AUXILIARY_DENSITY_MATRIX_METHOD\nADMM_PURIFICATION_METHOD NONE\nMETHOD BASIS_PROJECTION\nEXCH_CORRECTION_FUNC PBEX\n&END AUXILIARY_DENSITY_MATRIX_METHOD\n" if admm != "no_admm" else ""
    hf = f"&HF\nFRACTION 0.25\n&INTERACTION_POTENTIAL\n{pot}\n&END INTERACTION_POTENTIAL\n{FOUR if exchange == 'four_centre' else RIRS}&END HF\n" if pot else ""
    return f"""&GLOBAL
PROJECT tddfpt
RUN_TYPE ENERGY
PRINT_LEVEL MEDIUM
&END GLOBAL
&FORCE_EVAL
METHOD QS
&DFT
BASIS_SET_FILE_NAME BASIS_MOLOPT
BASIS_SET_FILE_NAME BASIS_ADMM_UZH
POTENTIAL_FILE_NAME {POT("H", func)[0]}
MULTIPLICITY {mult}
UKS {"T" if mult > 1 else "F"}
{aux}{dft_extra}&MGRID
CUTOFF 600
REL_CUTOFF 60
&END MGRID
&QS
EPS_DEFAULT 1.0E-14
MIN_PAIR_LIST_RADIUS -1
&END QS
&POISSON
PERIODIC NONE
PSOLVER ANALYTIC
&END POISSON
&SCF
EPS_SCF 1.0E-7
MAX_SCF 30
&OT
PRECONDITIONER FULL_ALL
MINIMIZER CG
&END OT
&OUTER_SCF
EPS_SCF 1.0E-7
MAX_SCF 20
&END OUTER_SCF
&PRINT
&RESTART OFF
&END RESTART
&END PRINT
&END SCF
&XC
&XC_FUNCTIONAL
{semi}&END XC_FUNCTIONAL
{hf}&END XC
&END DFT
&PROPERTIES
&TDDFPT
NSTATES {states}
CONVERGENCE [eV] 1.0E-5
MAX_ITER 60
TAMM_DANCOFF_OR_ABBA {"TAMM_DANCOFF" if tda else "ABBA"}
{extra}&DIPOLE_MOMENTS
DIPOLE_FORM {form}
&END DIPOLE_MOMENTS
&END TDDFPT
&END PROPERTIES
&SUBSYS
&CELL
ABC 12 12 12
PERIODIC NONE
&END CELL
&COORD
{xyz}
&END COORD
&TOPOLOGY
&CENTER_COORDINATES
&END CENTER_COORDINATES
&END TOPOLOGY
{kinds}&END SUBSYS
&END FORCE_EVAL
"""
if __name__ == "__main__":
    cases = []
    for mol in sys.argv[2:] or MOLECULES:
        for func in FUNCTIONALS:
            variants = [("no_admm", "four_centre")]
            if func != "PBE":
                variants += [("no_admm", "ri_rs"), ("admm", "four_centre"), ("admm", "ri_rs")]
                if mol in ("H2O", "NH2"): variants += [("admm_exact", "four_centre")]
            for admm, ex in variants:
                for tda in (True, False):
                    cases.append((f"{mol}_{func}/{admm}_{ex}_{'tda' if tda else 'full'}", text(mol, func, admm, ex, tda, 8)))
    for d, t in cases:
        os.makedirs(f"{sys.argv[1]}/{d}", exist_ok=True); open(f"{sys.argv[1]}/{d}/run.inp", "w").write(t)
    open(f"{sys.argv[1]}/cases{'_'.join([''] + sys.argv[2:])}.txt", "w").write("".join(d + "\n" for d, t in cases))
    print(len(cases), "cases")
