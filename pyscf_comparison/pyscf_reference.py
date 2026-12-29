"""TDA and full TDDFT of PySCF with the GTH basis sets and pseudopotentials of CP2K. Usage: molecule functional data_dir output.json"""
import json, sys, re, numpy as np
from pyscf import gto, dft
from pyscf.data.nist import HARTREE2EV
from make_inputs import MOLECULES, ORB, POT
def entry(path, element, name):
    """Lines of one entry of a CP2K basis set or potential file."""
    lines, on = [], False
    for l in open(path):
        w = l.split()
        if not w or w[0].startswith("#"): continue
        if w[0][0].isalpha():
            if on: break
            on = w[0] == element and name in w[1:]
        if on: lines.append(l)
    return "".join(lines)
def ground_state(mol_name, func, data):
    """Converged PySCF ground state."""
    xyz, mult = MOLECULES[mol_name]
    elements = list(dict.fromkeys(l.split()[0] for l in xyz.splitlines()))
    basis, ecp = {}, {}
    for e in elements:
        b = entry(f"{data}/BASIS_MOLOPT", e, ORB(e))
        basis[e] = gto.basis.parse_cp2k.parse(b) if hasattr(gto.basis, "parse_cp2k") else gto.basis.parse(b)
        ecp[e] = gto.basis.parse_cp2k_pp.parse(entry(f"{data}/{POT(e, func)[0]}", e, POT(e, func)[1]))
    mol = gto.M(atom=xyz, basis=basis, pseudo=ecp, spin=mult - 1, verbose=3, cart=False)
    mf = (dft.RKS if mult == 1 else dft.UKS)(mol)
    mf.xc = func.lower(); mf.grids.level = 5; mf.conv_tol = 1e-11; mf.max_cycle = 200
    if mult > 1:  # lowest state: follow internal instabilities
        mf.kernel()
        for _ in range(4):
            mo, _, stable, _ = mf.stability(return_status=True)
            if stable: break
            mf.kernel(mf.make_rdm1(mo, mf.mo_occ))
    else: mf.kernel()
    return mf
if __name__ == "__main__":
    mol_name, func, data, out = sys.argv[1:]
    mult = MOLECULES[mol_name][1]; mf = ground_state(mol_name, func, data)
    res = {"energy": mf.e_tot, "converged": bool(mf.converged)}
    for name, td in (("tda", mf.TDA()), ("full", mf.TDDFT())):
        td.nstates = 14; td.conv_tol = 1e-8; td.max_cycle = 300; td.kernel()
        res[name] = {"E": (np.array(td.e)*HARTREE2EV).tolist(), "f": np.array(td.oscillator_strength()).tolist(),
                     "f_velocity": np.array(td.oscillator_strength(gauge="velocity")).tolist(), "converged": np.array(td.converged).tolist()}
        if name == "full":
            y2 = [float(sum(np.sum(np.abs(a)**2) for a in (y if isinstance(y, (tuple, list)) else [np.asarray(y)]))) * (2 if mult == 1 else 1) for x, y in td.xy]
            res[name]["YY"] = y2
    json.dump(res, open(out, "w"), indent=1); print(mol_name, func, res["energy"], res["full"]["E"][:4])
