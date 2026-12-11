# Checkpoint 2026-12-11

Snapshot taken at the end of the colva reservation, **18:12 IST, 11 Dec 2026**.
All VOSS experiments were stopped and all four `voss-runtime` containers were
stopped. Raw run data remains on the HDD tier; the files here record what is
complete, what is partial and where to resume.

## Stopped state

- No `experiments.sweep` or `experiments.collect` process runs on any colva.
- `voss-runtime` is `Exited` on colva1, colva2, colva3 and colva4.
- No VOSS process uses CPU or memory on the hosts.
- No machine was rebooted; colva1 remains the lab jump host.

## Complete

| Spec / cell | Runs | Result |
|---|---:|---|
| **R04** | 480/480 | `results/R04`; figure in PR #162 |
| **R01 central K=2** | 80/80 | `results/R01`, VOSS 61.8%, first |
| **R01 central K=4** | 80/80 | `results/R01`, VOSS 68.8%, sixth |
| **R10 K=2 scarcity** | 80/80 | `results/R10-K2`, VOSS 12.9%, first |
| **R10 K=4 scarcity** | 80/80 | `results/R10-K4`, VOSS 21.1%, second |
| **R01 high-load K=2** | 80/80 | indexes below; summary only colva2 40 collected |
| **R07** | 950/950 manifests | summary pending |
| **R05** | 120/120 | `results/R05` |
| **R06** | 90/90 | `results/R06` |
| **R08** | 10/10 | `results/node-R08` |

R10 K=2 and K=4 are **post-hoc diagnostic cells**, not part of the
preregistered R01–R09 grid. They cannot support the paper's main claim.

## Partial

| Cell | Runs | Location |
|---|---:|---|
| **R01 high-load K=4** | **18/80** | colva4 `/mnt/hdd1/voss-runs/colva4/R01`; no index |

R01 high-load K=4 has 18 completed manifests. Resume both shards with the
cached runs skipped.

## Files here

- `R10K2-index.csv`, `R10K4-index.csv` — the 80-run indexes.
- `R01K2L63-index.csv` — the 80 high-load K=2 runs, merged from shard 0 and 1.
- `R01K4L63-partial.csv` — the 18 completed high-load K=4 runs.
- `R07-combined.csv` — the 950 unique R07 runs from colva2 and colva4.
- `R07-colva2.csv`, `R07-colva4.csv` — the per-node lists before merging.

## Raw data

| Data | Path |
|---|---|
| R01 central and R10 K=4 | colva1 `/mnt/hdd2/voss-runs/colva1/R01`, `R10` |
| R01 high-load K=2 | colva2 `/mnt/hdd2/voss-runs/colva2/R01` |
| R10 K=2 | colva3 `/mnt/hdd2/voss-runs/colva3/R10` |
| R01 high-load K=2/K=4 | colva4 `/mnt/hdd1/voss-runs/colva4/R01` |
| R07 | colva2 `/mnt/hdd2/voss-runs/colva2/R07`, colva4 `/mnt/hdd1/voss-runs/colva4/R07` |
| R04 | all four HDDs under `R04` |

## Resume

Start the container on the node, then run the same sweep. Every run with a
`manifest.json` is skipped.

```sh
podman start voss-runtime

# colva4: R01 high-load K=4, shard 1/2
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /work && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R01K4L63 \
   --shard 1/2 --jobs 8 --out /mnt/hdd1/voss-runs/colva4"

# colva3: R01 high-load K=4, shard 0/2
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /home/voss/voss-run && taskset -c 2-17 \
   env NPY_DISABLE_CPU_FEATURES='X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3' \
   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
   nice -n 10 .venv-podman/bin/python -m experiments.sweep R01K4L63 \
   --shard 0/2 --jobs 8 --out /mnt/hdd2/voss-runs/colva3"
```

Collect the R10 K=4 summary and the remaining R01/R07 summaries before the next
sweep:

```sh
podman exec -d -e HOME=/home/voss voss-runtime bash -lc \
  "cd /home/voss/voss-run && nice -n 15 .venv-podman/bin/python -m experiments.collect R10 \
   --runs /mnt/hdd2/voss-runs/colva1 --dst /mnt/hdd2/voss-runs/colva1/results-R10K4"
```

R10 K=4 and R10 K=2 summaries are already committed under `results/`. The
figures are `results/figures/holders.pdf` and `results/figures/scarcity.pdf`.
