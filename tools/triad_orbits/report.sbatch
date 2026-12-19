#!/bin/bash
#SBATCH --job-name=orb_report
#SBATCH --partition=secondary,scavenger
#SBATCH --requeue
#SBATCH --account=chackoge-ic
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --time=00:20:00
#SBATCH --output=report-%j.out
set -euo pipefail
module load python/3.13.2
/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana/venv/bin/python combine.py
module load R/4.5.1-tidyverse
Rscript plot.R
