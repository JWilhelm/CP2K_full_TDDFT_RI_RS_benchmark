#!/bin/bash -l
#SBATCH -A hpc-prf-coopfst -p normal -N 1 --exclusive --mem=0 -t 03:00:00
#SBATCH -J tddft_fair -o logs/%x-%j.out
# TDDFT run times, each calculation alone on the node. Usage: sbatch timings.sbatch "<systems>" "<methods>" <longest time of one run in s>
D=/scratch/hpc-prf-dyncrys/eprop2d1_Jan/95_rirs_tddft_noctua; B=$D/runtime_n8
module --force purge; module load DefaultModules toolchain foss/2025b
S=/opt/software/pc2/SPACK/spack/opt/spack/linux-zen3
export LD_LIBRARY_PATH=$B:/scratch/hpc-prf-dyncrys/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_noctua_f2/libint_l7/install/lib:$S/libxc-7.1.2-blvek6q64thlh334bczaedil5wqw22ki/lib64:$LD_LIBRARY_PATH
export OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=512M OMP_PLACES=cores OMP_PROC_BIND=close CP2K_DATA_DIR=$B/data
unset SLURM_NTASKS_PER_NODE SLURM_TASKS_PER_NODE
ldd $B/cp2k.psmp | grep "not found"
for s in $1; do for m in $2; do cd $D/fair/$s/$m; rm -f run.out
OMP_NUM_THREADS=8 timeout $3 srun --mem=0 -N 1 -n 16 -c 8 --cpu-bind=cores $B/cp2k.psmp -i run.inp -o run.out > run.err 2>&1; echo "$s $m exit $? $(grep -a '^ CP2K  ' run.out | tail -1)"; rm -f *.wfn*; done; done; echo JOB_DONE
