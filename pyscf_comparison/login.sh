#!/bin/bash -l
# the same as run.sbatch on a login node with 28 cores: PySCF 3 x 4 threads, CP2K 4 x 4 cores
module load lang/Python/3.12.3-GCCcore-13.3.0 > /dev/null 2>&1; PY=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/39_gw_p44/0002_pyscf_reference/venv/bin/python
P=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/95_rirs_tddft_timings/pull_request; export CP2K_DATA_DIR=$P/source/data PY
( for m in H2O H2CO NH2 CH3S; do for f in PBE PBE0 HSE06; do echo $m $f; done; done | OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 xargs -P 3 -n 2 bash -c 'nice -n 10 $PY pyscf_reference.py $0 $1 $CP2K_DATA_DIR reference/$0_$1.json > reference/$0_$1.log 2>&1'; echo PYSCF_DONE ) &
( module purge > /dev/null 2>&1; source $P/timings/environment.sh; unset OMP_PLACES OMP_PROC_BIND
  export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,sm OMP_NUM_THREADS=2 MPIRUN=$E/OpenMPI/5.0.8-GCC-14.3.0/bin/mpirun RUNTIME=$P/round5/runtime_pr LD_LIBRARY_PATH=$P/round5/runtime_pr:$LD_LIBRARY_PATH
  sed 's#^#runs/#' runs/cases.txt | nice -n 10 xargs -P 4 -n 1 bash one.sh; echo CP2K_DONE ) &
wait
