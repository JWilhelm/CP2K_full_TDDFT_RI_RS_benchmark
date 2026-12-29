#!/bin/bash
# one calculation with CP2K: folder; 2 MPI processes x 2 threads
cd $1 && $MPIRUN -np 2 --bind-to none $RUNTIME/cp2k.psmp -i run.inp -o run.out > run.err 2>&1; echo "$1 exit $?"
