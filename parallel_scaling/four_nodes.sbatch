#!/bin/bash
#SBATCH -A hpc-prf-rqsued --qos=nhr_medium_normal -p normal -N 4 --exclusive --mem=0 -t 00:40:00
#SBATCH -J tddft_pr_4nodes -o slurm-%x-%j.out
# Two tests of the benchmark set on 1, 2 and 4 nodes, 24 ranks x 8 threads per node; folder scaling/<test>_<nodes>_nodes
source environment.sh; export OMP_NUM_THREADS=8
for t in TDDFT_PBE0_rubrene_TZVP TDDFT_HSE06_ADMM_H2O64_TZVP_Gamma; do for n in 4 2 1; do f=$T/scaling/${t}_${n}_nodes; mkdir -p $f; cd $f; rm -f run.out
  srun -N $n --ntasks-per-node=24 -c 8 --cpu-bind=cores $B/cp2k.psmp -i $P/../benchmark_set/tests/$t/run.inp -o run.out > run.err 2>&1; echo "$f exit $?"; rm -f *.wfn*; done; done
