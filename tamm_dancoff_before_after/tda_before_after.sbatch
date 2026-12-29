#!/bin/bash
#SBATCH -A hpc-prf-rqsued --qos=nhr_medium_normal -p normal -N 1 --exclusive --mem=0 -t 00:50:00
#SBATCH -J tddft_pr_before_after -o slurm-%x-%j.out
# Tamm-Dancoff TDDFT with four-centre exchange, current CP2K master and pull request in turn, 24 ranks x 8 threads
source environment.sh; export OMP_NUM_THREADS=8; L=$LD_LIBRARY_PATH
for m in naphthalene indigo nile_red rubrene; do for i in 1 2; do for v in master:master/runtime_master pull_request:round4/runtime_pr; do
  R=$P/${v#*:}; f=$T/before_after/${m}_${v%:*}_$i; mkdir -p $f; cd $f; sed 's/TAMM_DANCOFF .FALSE.//' $T/dyes/$m/four_centre/run.inp > run.inp
  LD_LIBRARY_PATH=$R:$L srun --ntasks-per-node=24 -c 8 --cpu-bind=cores $R/cp2k.psmp -i run.inp -o run.out > run.err 2>&1; echo "$f exit $?"; rm -f *.wfn* *.tdwfn*
done; done; done
