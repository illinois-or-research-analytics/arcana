#!/bin/bash
#SBATCH --partition=secondary,scavenger
#SBATCH --requeue
#SBATCH --account=chackoge-ic
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:15:00
#SBATCH --output=triads-%j.out
set -euo pipefail
module load python/3.13.2
/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/venv/bin/python triads.py > triad_table.md
module load R/4.5.1-tidyverse
Rscript triads.R
