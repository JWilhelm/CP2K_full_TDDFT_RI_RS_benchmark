# Full TDDFT and RI-RS exchange in CP2K: inputs, outputs and scripts

Calculations for the CP2K pull request that adds full TDDFT with the matrices **A** and **B** (`TDDFPT%TAMM_DANCOFF_OR_ABBA ABBA`) and TDDFT with RI-RS Hartree-Fock exchange (`DFT%XC%HF%RI_RS`). Every folder contains the input `run.inp` and the output `run.out`; the basis sets and pseudopotentials are in the `data` folder of CP2K.

## Rubrene and silicon nanocrystals

Rubrene C₄₂H₂₈, Si₄₅H₅₆, Si₁₁₀H₉₀ and Si₂₄₄H₁₄₄, not periodic, ten excited states. Orbital basis sets: TZVP-MOLOPT-PBE-GTH for PBE and TZVP-MOLOPT-PBE0-GTH for PBE0; ADMM basis set: admm-tzp; pseudopotentials GTH-PBE and GTH-PBE0. One node with 128 cores (AMD Milan), 16 MPI processes with 8 threads each, each calculation alone on the node.

![Spectra and run times](full_tddft_ri_rs.png)

(a)-(f) Absorption spectra with PBE0: oscillator strengths broadened with Gaussians of 0.1 eV standard deviation. (g)-(j) Run times of the SCF (routine `scf_env_do_scf` in the timing report; with RI-RS it contains the preparation of the grid) and of the TDDFT part (routine `tddfpt`) in the Tamm-Dancoff approximation (TDA) and with `ABBA`; in brackets the number of SCF steps or TDDFT iterations.

- `large_systems/<system>/<method>`: full TDDFT; `large_systems/<system>/<method>_TDA`: Tamm-Dancoff approximation.
- `large_systems/Si244H144/PBE0_four_centre_ADMM_SCF`: only the SCF, with four-centre integrals and ADMM; the TDDFT part was not calculated.
- RI-RS with ADMM (`PBE0_RI_RS_ADMM`): the exchange is computed in the smaller basis set admm-tzp, but the projection between the two basis sets and the exchange correction are additional work. Here, this saves time only in the SCF of the two largest systems.
- Largest memory of one MPI process for Si₂₄₄H₁₄₄ with `ABBA` (`Estimated peak process memory` in the output): PBE 4.6 GiB, PBE0 with RI-RS 8.0 GiB, with RI-RS and ADMM 9.4 GiB.
- For Si₁₁₀H₉₀, the four-centre integrals without ADMM need about 1.6 TB of memory; the node has 240 GB.
- The calculations were done with a version of the pull request before the last changes of the code. These changes concern the readability of the code.

### Excitation energies and oscillator strengths

Deviation from the four-centre integrals without ADMM, full TDDFT:

![Deviation of ADMM and RI-RS, full TDDFT](states_deviation_abba.png)

The same in the Tamm-Dancoff approximation:

![Deviation of ADMM and RI-RS, Tamm-Dancoff approximation](states_deviation_tamm_dancoff.png)

The relative deviation of the oscillator strength *f* is shown for states with *f* > 10⁻⁴.

#### Rubrene C<sub>42</sub>H<sub>28</sub> (70 atoms), ABBA

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | 2.025 | 2.024 | 2.025 | 0.1335 | 0.1335 | 0.1335 |
| 2 | 2.658 | 2.657 | 2.658 | 0.0000 | 0.0000 | 0.0000 |
| 3 | 2.741 | 2.740 | 2.741 | 0.0001 | 0.0001 | 0.0001 |
| 4 | 2.892 | 2.891 | 2.892 | 0.0042 | 0.0042 | 0.0042 |
| 5 | 2.907 | 2.906 | 2.907 | 0.0000 | 0.0000 | 0.0000 |
| 6 | 2.952 | 2.953 | 2.952 | 0.0325 | 0.0325 | 0.0325 |
| 7 | 3.008 | 3.009 | 3.008 | 0.0000 | 0.0000 | 0.0000 |
| 8 | 3.041 | 3.040 | 3.041 | 0.0000 | 0.0000 | 0.0000 |
| 9 | 3.138 | 3.137 | 3.138 | 0.0000 | 0.0000 | 0.0000 |
| 10 | 3.393 | 3.392 | 3.393 | 0.0000 | 0.0000 | 0.0000 |

#### Si<sub>45</sub>H<sub>56</sub> (101 atoms), ABBA

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | 4.110 | 4.099 | 4.110 | 0.0049 | 0.0048 | 0.0049 |
| 2 | 4.134 | 4.122 | 4.134 | 0.0120 | 0.0120 | 0.0120 |
| 3 | 4.137 | 4.126 | 4.138 | 0.0045 | 0.0044 | 0.0045 |
| 4 | 4.156 | 4.143 | 4.156 | 0.0041 | 0.0035 | 0.0041 |
| 5 | 4.205 | 4.191 | 4.205 | 0.0004 | 0.0005 | 0.0004 |
| 6 | 4.217 | 4.203 | 4.216 | 0.0006 | 0.0006 | 0.0006 |
| 7 | 4.246 | 4.235 | 4.246 | 0.0004 | 0.0004 | 0.0004 |
| 8 | 4.247 | 4.235 | 4.247 | 0.0015 | 0.0016 | 0.0015 |
| 9 | 4.257 | 4.246 | 4.257 | 0.0001 | 0.0001 | 0.0001 |
| 10 | 4.264 | 4.253 | 4.264 | 0.0105 | 0.0101 | 0.0106 |

#### Si<sub>110</sub>H<sub>90</sub> (200 atoms), ABBA

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | – | 3.349 | 3.361 | – | 0.0000 | 0.0000 |
| 2 | – | 3.355 | 3.366 | – | 0.0000 | 0.0000 |
| 3 | – | 3.355 | 3.366 | – | 0.0000 | 0.0000 |
| 4 | – | 3.371 | 3.384 | – | 0.0000 | 0.0000 |
| 5 | – | 3.393 | 3.404 | – | 0.0000 | 0.0000 |
| 6 | – | 3.393 | 3.405 | – | 0.0000 | 0.0000 |
| 7 | – | 3.409 | 3.422 | – | 0.0000 | 0.0000 |
| 8 | – | 3.410 | 3.422 | – | 0.0000 | 0.0000 |
| 9 | – | 3.441 | 3.452 | – | 0.0000 | 0.0000 |
| 10 | – | 3.445 | 3.456 | – | 0.0007 | 0.0008 |

#### Rubrene C<sub>42</sub>H<sub>28</sub> (70 atoms), Tamm-Dancoff approximation

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | 2.294 | 2.293 | 2.294 | 0.2275 | 0.2277 | 0.2275 |
| 2 | 2.660 | 2.659 | 2.660 | 0.0000 | 0.0000 | 0.0000 |
| 3 | 2.743 | 2.742 | 2.743 | 0.0001 | 0.0001 | 0.0001 |
| 4 | 2.897 | 2.896 | 2.897 | 0.0030 | 0.0030 | 0.0030 |
| 5 | 2.910 | 2.909 | 2.910 | 0.0000 | 0.0000 | 0.0000 |
| 6 | 2.966 | 2.966 | 2.966 | 0.0337 | 0.0337 | 0.0337 |
| 7 | 3.013 | 3.013 | 3.013 | 0.0000 | 0.0000 | 0.0000 |
| 8 | 3.043 | 3.042 | 3.043 | 0.0000 | 0.0000 | 0.0000 |
| 9 | 3.139 | 3.139 | 3.140 | 0.0000 | 0.0000 | 0.0000 |
| 10 | 3.414 | 3.413 | 3.414 | 0.0000 | 0.0000 | 0.0000 |

#### Si<sub>45</sub>H<sub>56</sub> (101 atoms), Tamm-Dancoff approximation

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | 4.118 | 4.107 | 4.118 | 0.0053 | 0.0052 | 0.0053 |
| 2 | 4.142 | 4.130 | 4.142 | 0.0128 | 0.0128 | 0.0128 |
| 3 | 4.144 | 4.133 | 4.145 | 0.0047 | 0.0046 | 0.0047 |
| 4 | 4.164 | 4.152 | 4.164 | 0.0050 | 0.0043 | 0.0050 |
| 5 | 4.211 | 4.197 | 4.211 | 0.0004 | 0.0004 | 0.0004 |
| 6 | 4.225 | 4.211 | 4.225 | 0.0006 | 0.0006 | 0.0006 |
| 7 | 4.251 | 4.239 | 4.251 | 0.0002 | 0.0002 | 0.0002 |
| 8 | 4.254 | 4.242 | 4.254 | 0.0019 | 0.0020 | 0.0019 |
| 9 | 4.264 | 4.254 | 4.264 | 0.0008 | 0.0009 | 0.0008 |
| 10 | 4.273 | 4.262 | 4.273 | 0.0106 | 0.0100 | 0.0107 |

#### Si<sub>110</sub>H<sub>90</sub> (200 atoms), Tamm-Dancoff approximation

| State | *E* (eV), four-centre | *E* (eV), ADMM | *E* (eV), RI-RS | *f*, four-centre | *f*, ADMM | *f*, RI-RS |
|---|---|---|---|---|---|---|
| 1 | – | 3.354 | 3.366 | – | 0.0000 | 0.0000 |
| 2 | – | 3.360 | 3.371 | – | 0.0000 | 0.0000 |
| 3 | – | 3.360 | 3.371 | – | 0.0000 | 0.0000 |
| 4 | – | 3.376 | 3.388 | – | 0.0000 | 0.0000 |
| 5 | – | 3.397 | 3.408 | – | 0.0000 | 0.0000 |
| 6 | – | 3.397 | 3.408 | – | 0.0000 | 0.0000 |
| 7 | – | 3.416 | 3.428 | – | 0.0000 | 0.0000 |
| 8 | – | 3.416 | 3.428 | – | 0.0000 | 0.0000 |
| 9 | – | 3.449 | 3.460 | – | 0.0009 | 0.0010 |
| 10 | – | 3.449 | 3.461 | – | 0.0009 | 0.0009 |

## Comparison with PySCF

H₂O, H₂CO, NH₂ and CH₃S (the last two are open-shell), eight excited states, DZVP-MOLOPT-SR basis sets, plane-wave cutoff 600 Ry. Pseudopotentials: GTH-PBE for PBE, GTH-PBE0 for PBE0 and HSE06, the same in both codes. RI-RS: `RI_AO_RATIO 5` and `RS_AO_RATIO 12`.

![Excitation energies of CP2K minus PySCF](pyscf_comparison/comparison_with_pyscf.png)

Each symbol is one excited state.

- `pyscf_comparison/runs`: all 80 CP2K calculations, `reference`: the PySCF results, `results.txt`: the deviation of every state (`show.py`).
- For NH₂ and CH₃S the reference comes from the complete matrices **A** and **B** (`pyscf_dense.py`), because the iterative solver of PySCF leaves out states close to zero.
- The lowest state of CH₃S lies at almost zero energy (below 0.02 eV) without the Tamm-Dancoff approximation. Its energy reacts strongly to small differences between the two codes; it is the isolated cross at 10 and 6 meV in the figure.
- **One state is missing in CP2K:** in the Tamm-Dancoff calculation of CH₃S with PBE and `NSTATES 8`, CP2K does not find the eighth state (8.62 eV) and gives the tenth (8.90 eV) instead. This state is not in the figure. The CP2K version before the pull request gives the same result (`extra/CH3S_PBE_tda_master`) and finds the state with `NSTATES 12` (`extra/CH3S_PBE_tda12_master`).
- The folders `admm_*` use the auxiliary density matrix method. `admm_exact_*` uses the orbital basis set also as the auxiliary basis set and has to give the results without ADMM, which it does. With the small auxiliary basis set `admm-dzp`, the excitation energies differ from PySCF (which has no ADMM here) by up to 0.46 eV, with four-centre integrals and with RI-RS; the two kinds of integrals agree within 8 meV.
- `extra/*_default` and `extra/*_default_ri8`: full TDDFT with RI-RS and PBE0 on the default grid, with `RI_AO_RATIO` 5 and 8. The largest deviation from PySCF is 21 meV with ratio 5 and 16 meV with ratio 8.

## Parallel scaling

Full TDDFT with PBE0 and RI-RS of indigo and rubrene, inputs `parallel_scaling/indigo.inp` and `rubrene.inp`, one to four nodes with 192 cores (AMD Turin). These runs and `tamm_dancoff_before_after` were done with the first version of the pull request, as were the calculations in `pyscf_comparison/extra` (keyword `TAMM_DANCOFF .FALSE.` instead of `TAMM_DANCOFF_OR_ABBA ABBA`).

`tamm_dancoff_before_after`: Tamm-Dancoff calculations of naphthalene, indigo, Nile red and rubrene with four-centre integrals, each twice with the CP2K version before the pull request and twice with the pull request. The excitation energies are the same; run time and memory agree within 1 %.

![Run time against the number of cores](parallel_scaling/parallel_scaling.png)

For a molecule of 70 atoms, more than about 128 cores bring no further gain.

## Run time of the new regression tests

Slowest of ten runs, 2 MPI processes with 2 threads each: `h2o_full_response.inp` 3.3 s, `13_RIRS_PBE0_H2O_3D_COULOMB_TDDFPT.inp` 1.1 s, `14_RIRS_PBE0_NH2_UKS_ADMM_ABBA.inp` 3.2 s.

The folder `exciton_descriptors_uks` belongs to another pull request (exciton descriptors of open-shell calculations) and has its own README.
