import re,glob,os
def read(p):
    t=open(p,errors='replace').read(); w=re.search(r"\n CP2K  +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)",t)
    def tm(n):
        m=re.search(r"\n "+n+r" +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)",t); return float(m[1]) if m else None
    m=re.search(r"Estimated peak process memory \[MiB\] +(\d+)",t)
    it=re.search(r"TDDFPT run (?:converged in|did NOT converge after) (\d+)",t)
    E=[float(x[1]) for x in re.finditer(r"TDDFPT\| +\d+ +([\d.]+)(?: +[-\d.E+]+){3} +[\d.E+-]+ *\n",t)]
    return dict(wall=w and float(w[1]),mem=m and int(m[1]),it=it and int(it[1]),E=E,tddfpt=tm("tddfpt"),solver=tm("full_response_davidson_solver") or tm("tddfpt_davidson_solver"),hfx=tm("tddfpt_apply_hfx") or tm("tddft_hfx_matrix"))
if __name__=="__main__":
    for d in ("dyes/*/*","tamm_dancoff_before_after/*","parallel_scaling/*"):
        for p in sorted(glob.glob(d+"/run.out")):
            r=read(p); print(f"{os.path.dirname(p):58s} wall {r['wall']} tddfpt {r['tddfpt']} solver {r['solver']} hfx {r['hfx']} MiB {r['mem']} it {r['it']} E {r['E'][:3]}")
    for m in ("naphthalene","indigo","nile_red","rubrene"):
        a=read(f"dyes/{m}/four_centre/run.out")['E']; b=read(f"dyes/{m}/ri_rs/run.out")['E']; print(m,"RI-RS - four-centre meV",[round(1000*(y-x),2) for x,y in zip(a,b)])
