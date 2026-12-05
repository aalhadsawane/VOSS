# Checkpoint 2026-12-05

Snapshot taken before the colva reservation ends at **18:00 IST, 5 Dec 2026**.
All VOSS workload was stopped and the `voss-runtime` containers were stopped on
all four colvas.

## Completed and committed

| Spec | Runs | Result | Raw data |
|---|---:|---|---|
| **R04** | 480/480 | `results/R04` | colva1/2/3/4 HDD `R04/` |
| **R01 K=2 cell** | 80/80 | `results/checkpoint-2026-12-05/R01K2-index.csv` | colva1 HDD `R01/` |
| **R01 K=4 cell** | 80/80 | `results/checkpoint-2026-12-05/R01K4-index.csv` | colva1 HDD `R01/` |

R04 is collected: **VOSS 71.0%**, fixed-timeout **85.8%**, hedged **70.7%**,
consecutive ejection **50.0%**.

R01 K=2 is VOSS **49.3%**, eviction-aware **52.9%**. The K=4 cell finished but
its summary has not been collected; the 80 manifests are complete.

## Partial

| Spec | Runs | Raw data |
|---|---:|---|
| **R10 K=2** | **51/80** | colva3 HDD `R10/` |
| **R07** | **725/890** | colva2 HDD `R07/` (359) + colva4 HDD `R07/` (366) |

R10 and R07 are partial and must **not** be reported as complete results.

## Files here

- `R01.csv` — all 160 completed R01 runs (K=2 and K=4), with result hashes.
- `R01K2-index.csv`, `R01K4-index.csv` — the sweep indexes for the two cells.
- `R10.csv` — the 51 completed R10 runs.
- `R07-colva2.csv`, `R07-colva4.csv` — the 725 completed R07 runs.
- `R01K2.yaml`, `R01K4.yaml`, `R10K2.yaml` — the exact specs used.

## Resume

The run data is on the HDD tier. Nothing is on the SSD.

```sh
# colva1: R01 cells
podman start voss-runtime
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /home/voss/voss-run && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R01K4 \
   --jobs 8 --out /mnt/hdd2/voss-runs/colva1"

# colva2: R07 shard 0/2
podman start voss-runtime
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /home/voss/voss-run && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R07 \
   --shard 0/2 --jobs 8 --out /mnt/hdd2/voss-runs/colva2"

# colva3: R10 K=2
podman start voss-runtime
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /home/voss/voss-run && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R10K2 \
   --jobs 8 --out /mnt/hdd2/voss-runs/colva3"

# colva4: R07 shard 1/2
podman start voss-runtime
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /work && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R07 \
   --shard 1/2 --jobs 8 --out /mnt/hdd1/voss-runs/colva4"
```

Before restarting, confirm the containers are still present with `podman ps -a`.
The stopped containers consume no CPU or memory.

## Not in git

Raw run directories (Parquet logs, manifests) are not committed. They remain on
the HDD tier at the paths above. The checkpoint CSVs list every completed run
and its result hash. Use `experiments.collect` to regenerate summaries from the
raw data.

## Stop state

- All `experiments.sweep` processes were stopped with SIGTERM.
- All four `voss-runtime` containers were stopped.
- No VOSS process runs on the host.
- No machine was rebooted; colva1 remains the lab jump host.
