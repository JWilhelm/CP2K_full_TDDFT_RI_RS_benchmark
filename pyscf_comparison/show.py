import re,sys,json,os
def read(path):
    """States (eV, f), wall time, number of Davidson iterations, abort text."""
    if not os.path.exists(path): return None
    t=open(path,errors='replace').read()
    st=[(float(m[1]),float(m[2])) for m in re.finditer(r"TDDFPT\| +\d+ +([\d.]+)(?: +[-\d.E+]+){3} +([\d.E+-]+) *\n",t)]
    ab=re.search(r"\[ABORT\](.*?)\n(.*?)\n(.*?)\n",t)
    w=re.search(r"\n CP2K  +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)",t)
    n=re.search(r"TDDFPT run (converged in|did NOT converge after) (\d+)",t)
    yy=[float(m[1]) for m in re.finditer(r"TDDFPT\| +\d+ +([\d.]+)\n",t)]
    e=re.search(r"ENERGY\| Total FORCE_EVAL.*?(-[\d.]+)\n",t)
    return dict(states=st,wall=float(w[1]) if w else None,iters=n and (n[1][:3],int(n[2])),abort=ab and ab[0][:260],yy=yy,energy=e and float(e[1]))
if __name__=="__main__":
    worst={}
    for c in [c for l in ("runs/cases.txt",) for c in open(l).read().split()]:
        r=read(f"runs/{c}/run.out"); sysname=c.split("/")[0]; kind=c.rsplit("_",1)[1]
        ref=json.load(open(f"reference/{sysname}.json")) if os.path.exists(f"reference/{sysname}.json") else None
        dense=json.load(open(f"reference/dense_{sysname}.json")) if os.path.exists(f"reference/dense_{sysname}.json") else None  # complete A and B
        if dense and "f_tda" in dense: ref={"energy":dense["energy"],"tda":{"E":dense["tda"],"f":dense["f_tda"]},"full":{"E":dense["full"],"f":dense["f_full"]}}
        if not r: continue
        if r["abort"] or not r["states"]: print(f"{c:44s} NO RESULT", re.sub(r"[\s*]+"," ",r["abort"] or "")); continue
        E=[s[0] for s in r["states"]]; f=[s[1] for s in r["states"]]
        if not ref: print(c,E); continue
        R=ref[kind]["E"]; F=ref[kind]["f"]
        if dense: R=dense[kind]  # the iterative solver of PySCF leaves out states close to zero and has one wrong state for linear CuCl2
        R=R[:len(E)]; F=F[:len(E)]
        dE=[1000*(a-b) for a,b in zip(E,R)]
        print(f"{c:44s} {r['iters'][0]}{r['iters'][1]:3d} {r['wall']:6.1f}s dE(meV) "+" ".join(f"{d:6.1f}" for d in dE)+f" | f sum {sum(f):.4f} {sum(F):.4f} | dSCF {1000*27.2114*(r['energy']-ref['energy']):.1f} meV")
