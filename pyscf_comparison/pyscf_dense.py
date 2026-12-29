"""Lowest eigenvalues of (A-B)(A+B) from the complete matrices A and B of PySCF (UKS), no iterative solver and no threshold.
Usage: molecule functional data_dir output.json"""
import json, sys, numpy as np
from pyscf.tdscf.uhf import get_ab
from pyscf_reference import ground_state
EV = 27.211386245988
name, func, data, out = sys.argv[1:]
mf = ground_state(name, func, data)
def dense(m):
    aa, ab, bb = m; na = aa.shape[0]*aa.shape[1]; nb = bb.shape[0]*bb.shape[1]
    ab = ab.reshape(na, nb); return np.block([[aa.reshape(na, na), ab], [ab.T, bb.reshape(nb, nb)]])
A, B = (dense(m) for m in get_ab(mf))
w = np.linalg.eigvalsh(A - B)
U = np.linalg.cholesky(A - B).T; w2, t = np.linalg.eigh(U @ (A + B) @ U.T)
r = mf.mol.intor_symmetric("int1e_r", comp=3)
C, n = mf.mo_coeff, mf.mo_occ
r_ia = np.concatenate([np.einsum("mi,xmn,na->xia", C[s][:, n[s] > 0], r, C[s][:, n[s] == 0]).reshape(3, -1) for s in (0, 1)], axis=1)
om = np.sqrt(np.maximum(w2, 1e-12)); f = 2/3*om*np.sum((r_ia @ U.T @ t / np.sqrt(om))**2, axis=0)
wa, xa = np.linalg.eigh(A); fa = 2/3*wa*np.sum((r_ia @ xa)**2, axis=0)
res = {"energy": mf.e_tot, "lowest eigenvalue A-B": w[0]*EV, "lowest eigenvalue A+B": np.linalg.eigvalsh(A + B)[0]*EV,
       "omega2_lowest": w2[0], "f_full": f[:12].tolist(), "f_tda": fa[:12].tolist(), "full": (np.sqrt(np.maximum(w2[:12], 0))*EV).tolist(), "tda": (np.linalg.eigvalsh(A)[:12]*EV).tolist()}
json.dump(res, open(out, "w"), indent=1); print(name, func, res)
