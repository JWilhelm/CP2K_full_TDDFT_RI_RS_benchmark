#!/bin/bash
#SBATCH -A hpc-prf-rqsued --qos=nhr_medium_normal -p normal -N 1 --exclusive --mem=0 -t 03:00:00
#SBATCH -J tddft_pr_1node -o slurm-%x-%j.out
# Full TDDFT of indigo with RI-RS on few cores, then of rubrene with more threads and more ranks; folder <system>_<ranks>x<threads>
source environment.sh
run() { f=$T/scaling/$1_$2x$3; mkdir -p $f; cd $f; rm -f run.out; OMP_NUM_THREADS=$3 srun --exact --mem=0 --overlap -N 1 -n $2 -c $3 --cpu-bind=cores $B/cp2k.psmp -i $T/dyes/$1/ri_rs_ratio_5/run.inp -o run.out > run.err 2>&1; echo "$f exit $?"; rm -f *.wfn*; }
# each calculation alone on the node, so that no other one shares its memory bandwidth
for l in "8 1" "8 2" "8 4" "8 8" "16 4" "32 4" "48 4" "24 8"; do run rubrene $l; done
for l in "2 1" "1 2" "4 1" "1 4" "1 1"; do run indigo $l; done
