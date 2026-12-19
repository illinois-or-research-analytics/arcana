#!/bin/bash
#SBATCH --job-name=orb2x3
#SBATCH --partition=secondary,scavenger
#SBATCH --requeue
#SBATCH --account=chackoge-ic
#SBATCH --nodes=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=01:30:00
#SBATCH --array=0-17
#SBATCH --output=logs/%A_%a.out
set -euo pipefail
module load gcc/13.3.0 python/3.13.2
P=/projects/illinois/eng/cs/chackoge/illinoiscomputes
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
read -r cond rep dir < <(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" networks.txt)
$P/arcana/venv/bin/python run_network.py $cond $rep $P/arcana/$dir $SLURM_ARRAY_TASK_ID
