# Exciton descriptors of unrestricted TDDFPT calculations

Inputs, outputs and figure script of the CP2K pull request "TDDFPT: exciton descriptors of unrestricted calculations"
(PBE, TZVP-MOLOPT basis sets, Tamm-Dancoff approximation).

![figure](exciton_descriptors_uks.png)

- `indigo_rks`, `indigo_uks`: indigo without and with `UKS`, panel (a)
- `phenalenyl`: phenalenyl radical with `UKS`, panel (b)
- `time_F`, `time_T`: phenalenyl radical with `EXCITON_DESCRIPTORS` off and on, three runs each on 16 cores, panel (c); the figure shows the slowest run
- `spinflip`: spin-flip TDDFPT with `EXCITON_DESCRIPTORS`; `before.out`: descriptors computed with virtual orbitals of the wrong spin, `after.out`: error message
- `nh2_mpi_processes`: NH₂ radical (the regression test) on 1, 2, 3, 4, 6, 9, 12, 16, 30 and 64 MPI processes, always the same result
- `make_figure.py`: draws the figure from the outputs
