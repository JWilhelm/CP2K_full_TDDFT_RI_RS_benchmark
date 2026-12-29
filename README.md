# Full TDDFT and RI-RS exchange in CP2K: inputs, outputs and scripts

Calculations for the CP2K pull request that adds TDDFPT without the Tamm-Dancoff approximation (`TDDFPT%TAMM_DANCOFF .FALSE.`) and TDDFPT with RI-RS Hartree-Fock exchange (`DFT%XC%HF%RI_RS`). Every folder contains the input `run.inp` and the output `run.out`; the basis sets and pseudopotentials are in the `data` folder of CP2K.

## Four dyes

Naphthalene, indigo, Nile red and rubrene, not periodic, PBE0, TZVP-MOLOPT basis sets, GTH-PBE0 pseudopotentials, ten excited states. One node with 192 cores (AMD Turin), 24 MPI processes with 8 threads each. RI-RS: `AUTO_RI` with `RI_AO_RATIO 5`, optimised grid with default settings.

![Spectrum of rubrene, run time and memory of the four dyes](full_tddft_ri_rs.png)

(a) Absorption of rubrene: oscillator strengths broadened with Gaussians of 0.1 eV standard deviation. (b) Run time of the TDDFT part (routine `tddfpt` in the timing report). (c) Peak memory of one MPI process over the whole calculation, largest value of all processes.

- `dyes/<dye>/four_centre` and `dyes/<dye>/ri_rs`: full TDDFT with the pull request. The excitation energies with the two kinds of exchange integrals differ by less than 1 meV for all ten states of all four dyes.
- `tamm_dancoff_before_after`: Tamm-Dancoff calculations with four-centre integrals, each twice with the CP2K master before the pull request and twice with the pull request. Excitation energies are the same; run time and memory agree within 1 %.
- `run_times.txt`: run times in seconds, memory in MiB and the lowest three excitation energies in eV of all these runs (`collect.py`).

## Comparison with PySCF

H₂O, H₂CO, NH₂ and CH₃S (the last two are open-shell), eight excited states, DZVP-MOLOPT-SR basis sets, plane-wave cutoff 600 Ry. Pseudopotentials: GTH-PBE for PBE, GTH-PBE0 for PBE0 and HSE06, the same in both codes. RI-RS: `RI_AO_RATIO 5` and `RS_AO_RATIO 12`.

![Excitation energies of CP2K minus PySCF](pyscf_comparison/comparison_with_pyscf.png)

Each symbol is one excited state.

- `pyscf_comparison/runs`: all 80 CP2K calculations, `reference`: the PySCF results, `results.txt`: the deviation of every state (`show.py`).
- For NH₂ and CH₃S the reference comes from the complete matrices **A** and **B** (`pyscf_dense.py`), because the iterative solver of PySCF leaves out states close to zero.
- The lowest state of CH₃S lies at almost zero energy (below 0.02 eV) without the Tamm-Dancoff approximation. Its energy reacts strongly to small differences between the two codes; it is the isolated cross at 10 and 6 meV in the figure.
- **One state is missing in CP2K:** in the Tamm-Dancoff calculation of CH₃S with PBE and `NSTATES 8`, CP2K does not find the eighth state (8.62 eV) and gives the tenth (8.90 eV) instead. This state is not in the figure. The CP2K master before the pull request gives the same result (`extra/CH3S_PBE_tda_master`) and finds the state with `NSTATES 12` (`extra/CH3S_PBE_tda12_master`).
- The folders `admm_*` use the auxiliary density matrix method. `admm_exact_*` uses the orbital basis set also as the auxiliary basis set and has to give the results without ADMM, which it does. With the small auxiliary basis set `admm-dzp`, the excitation energies differ from PySCF (which has no ADMM here) by up to 0.46 eV, with four-centre integrals and with RI-RS; the two kinds of integrals agree within 8 meV.
- `extra/*_default` and `extra/*_default_ri8`: full TDDFT with RI-RS and PBE0 on the default grid, with `RI_AO_RATIO` 5 and 8. The largest deviation from PySCF is 21 meV with ratio 5 and 16 meV with ratio 8.

## Parallel scaling

Full TDDFT with PBE0 and RI-RS, the inputs of `dyes/indigo/ri_rs` and `dyes/rubrene/ri_rs`.

![Run time against the number of cores](parallel_scaling/parallel_scaling.png)

For a molecule of 70 atoms, more than about 128 cores bring no further gain.

## Run time of the new regression tests

Slowest of ten runs, 2 MPI processes with 2 threads each: `h2o_full_response.inp` 4.6 s, `13_RIRS_PBE0_H2O_3D_COULOMB_TDDFPT.inp` 2.9 s, `14_RIRS_PBE0_NH2_0D_UKS_ADMM_full_TDDFPT.inp` 4.6 s.
