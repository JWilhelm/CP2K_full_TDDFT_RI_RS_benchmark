# Full TDDFT and RI-RS exchange in CP2K: inputs, outputs and scripts

Calculations for the CP2K pull request that adds full TDDFT with the matrices **A** and **B** (`TDDFPT%TAMM_DANCOFF_OR_ABBA ABBA`) and TDDFT with RI-RS Hartree-Fock exchange (`DFT%XC%HF%RI_RS`). Every folder contains the input `run.inp` and the output `run.out`; the basis sets and pseudopotentials are in the `data` folder of CP2K.

## Rubrene and silicon nanocrystals

Rubrene C₄₂H₂₈, Si₄₅H₅₆, Si₁₁₀H₉₀ and Si₂₄₄H₁₄₄, not periodic, ten excited states. Orbital basis sets: TZVP-MOLOPT-PBE-GTH for PBE and TZVP-MOLOPT-PBE0-GTH for PBE0; ADMM basis set: admm-tzp; pseudopotentials GTH-PBE and GTH-PBE0. One node with 128 cores (AMD Milan), 16 MPI processes with 8 threads each, each calculation alone on the node.

![Spectra and run times](full_tddft_ri_rs.png)

(a)-(f) Absorption spectra with PBE0: oscillator strengths broadened with Gaussians of 0.1 eV standard deviation. (g)-(j) Run times of the SCF (routine `scf_env_do_scf` in the timing report; with RI-RS it contains the preparation of the grid) and of the TDDFT part (routine `tddfpt`) in the Tamm-Dancoff approximation (TDA) and with `ABBA`; in brackets the number of SCF steps or TDDFT iterations.

- `large_systems/<system>/<method>`: full TDDFT; `large_systems/<system>/<method>_TDA`: Tamm-Dancoff approximation.
- For Si₁₁₀H₉₀, the four-centre integrals without ADMM need about 1.6 TB of memory; the node has 240 GB.
- The calculations were done with a version of the pull request before the last changes of the code. These changes concern the readability of the code.

### Excitation energies and oscillator strengths

Deviation from the four-centre integrals without ADMM, full TDDFT:

![Deviation of ADMM and RI-RS, full TDDFT](states_deviation_abba.png)

The same in the Tamm-Dancoff approximation:

![Deviation of ADMM and RI-RS, Tamm-Dancoff approximation](states_deviation_tamm_dancoff.png)

The relative deviation of the oscillator strength *f* is shown for states with *f* > 10⁻⁴.
@@STATES@@

## Comparison with PySCF
@@PYSCFSECTION@@
