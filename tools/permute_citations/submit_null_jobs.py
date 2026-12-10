"""Write and submit one Slurm job per network (4 conditions x 3 replicates): permute (one seed per network), check invariants, count graphlets for the nodes of the
observed analysis (high-bin nodes + low-bin samples), delete the permuted edge list. Run on the cluster from the arcana directory, inside its venv."""
import os, subprocess, pandas as pd
A = "/projects/illinois/eng/cs/chackoge/illinoiscomputes/arcana"
NET = {"B1": [f"benchmark_1_v4/r{i}" for i in range(3)],
       "B2": ["benchmark_2_alphahi_thetahi/run", "benchmark_2_alphahi_thetahi/run_r1", "benchmark_2_alphahi_thetahi/run_r2"],
       "B3": [f"benchmark_3_alphar_thetahi/r{i}" for i in range(3)], "B4": [f"benchmark_4_alphahi_thetalo/r{i}" for i in range(3)]}
def obs(k, i):
    return {"B1": f"{A}/graphlet3/bench1v4_r{i}_hub_graphlets4.csv",
            "B2": f"{A}/benchmark_2_alphahi_thetahi/graphlet/bench2{'' if i == 0 else f'_r{i}'}_graphlets4.csv",
            "B3": f"{A}/benchmark_3_alphar_thetahi/graphlet/bench_r{i}_graphlets4.csv",
            "B4": f"{A}/benchmark_4_alphahi_thetalo/graphlet/bench_r{i}_graphlets4.csv"}[k]
os.chdir(f"{A}/null_model"); seed = 201
for k, dirs in NET.items():
    for i, d in enumerate(dirs):
        a = pd.read_csv(obs(k, i), usecols=["node_id"]).node_id; b = pd.read_csv(f"{A}/lowbins_by_type/{k}_r{i}_sample.csv", usecols=["node_id"]).node_id
        ids = sorted(set(a) | set(b)); open(f"ids_{k}_r{i}.txt", "w").write("\n".join(map(str, ids)) + "\n")
        tag = f"null_{k}_r{i}_s{seed}"
        open(f"job_{k}_r{i}.sbatch", "w").write(f"""#!/bin/bash
#SBATCH --job-name=null_{k}r{i}
#SBATCH --partition=secondary
#SBATCH --account=chackoge-ic
#SBATCH --nodes=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=48G
#SBATCH --time=03:00:00
#SBATCH --output=null_{k}_r{i}-%j.out
module load gcc/13.3.0 python/3.13.2
cd {A}/null_model
OBS={A}/{d}/output
./permute_citations $OBS/edgelist.csv $OBS/nodelist.csv {tag}_edgelist.csv {seed}
{A}/venv/bin/python check_permutation.py $OBS/edgelist.csv $OBS/nodelist.csv {tag}_edgelist.csv
{A}/venv/bin/python graphlet_null_nodes.py {tag}_edgelist.csv $OBS/nodelist.csv ids_{k}_r{i}.txt {tag}_graphlets_full.csv.gz && rm -f {tag}_edgelist.csv
""")
        print(k, i, seed, len(ids), subprocess.run(["sbatch", "--parsable", f"job_{k}_r{i}.sbatch"], capture_output=True, text=True).stdout.strip(), flush=True)
        seed += 1
