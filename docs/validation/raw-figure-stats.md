# Raw-log figure data note

Status: raw-log extraction for the two central-cell figures, 2026-12-24. Raw data were read in place and not modified.

## Data sources and seed(s)

Both figures use the central cell of R01/R02 (plan V12.2): 500 workers, `scenario.load.rate_mult = 4.4`,
`voss.keys.max_holders = 8`, `horizon_s = 100800`, `scenario.warmup_s = 14400`, held-out trace split
(`azure2019`, `churn_seti`), held-out sessions, links `ookla-fixed-2024q1`, populations `wup2025`, deadline
multiple 5, calibrated fleet (`node02-i7-12700-64g-nvme_nvme`, `node02-i7-12700-64g-nvme_hdd`,
`node04-i7-4790s-8g-hdd_hdd`), eight provisioning systems, and **seeds 1-10** (all ten seeds; none omitted).

The 80 raw run directories are the runs with that resolved configuration in:

- `colva1`: `/mnt/hdd2/voss-runs/colva1/R01/<run>` (40 runs: seeds 1, 3, 5, 7, 9 for all eight systems)
- `colva2`: `/mnt/hdd2/voss-runs/colva2/R01/<run>` (40 runs: seeds 2, 4, 6, 8, 10 for all eight systems)

Run IDs by system (seed=run directory name):

| System | Run IDs (seeds 1-10) |
|---|---|
| `voss` | 1=3147f027ca8501c8, 2=c68ba272a6cce5d2, 3=c77556fb9f24d9ec, 4=bcfc736cc95d1d35, 5=3e10a625ceebd587, 6=ba6ccd4a0e0e4f35, 7=5c31aba9563d76b7, 8=bc1a268bc98de7fd, 9=2c18915320e09e0c, 10=7e5d04f695d885aa |
| `hybrid_histogram` | 1=15356984b35eb752, 2=92908f14d3f34f8a, 3=dbe521f6e1047ba0, 4=4b2994d741d099c4, 5=9cf7c57f4aaa98b1, 6=d9f7eceae4843345, 7=2bc896ee226f5de2, 8=94f1c84847290962, 9=943088d71e76e795, 10=9f2b823808d6ebb6 |
| `on_demand` | 1=ca71903ae31999ad, 2=c3cef2b7dddd3f70, 3=dc59766165167318, 4=5905c66a9fd5ed8b, 5=5c852580a1e6fc21, 6=d9beff86b7b081f2, 7=1473008b48a17cef, 8=be291a00220c88d2, 9=79bd620ff94c8809, 10=39c5a74c467754e2 |
| `fixed_keepalive` | 1=abd3457db0a51cfd, 2=856de4864ca61399, 3=c79a244b76fb9dff, 4=a568dac776d72037, 5=ce1874b13fffae9d, 6=a5148e192ff4f939, 7=615e10f29f7de10f, 8=7ae4928b71d1b135, 9=2236f6ac0d257afd, 10=32802fae358026b3 |
| `prereleased_keys` | 1=60968a354418a2da, 2=0688cc121c7a5403, 3=cd4d9cf474150527, 4=993e6a656d4f0046, 5=218a76bc0dc16772, 6=2dc5ea99ad405634, 7=0454e1d8389ac5e4, 8=5e3bb2af37dfdc79, 9=92307619b8e33e0f, 10=44e992358fa6f642 |
| `eviction_aware` | 1=834793560492fb5c, 2=fdc38eebea09a8f5, 3=8c588b44299a2f47, 4=5e06a46ca5b65ba4, 5=10c9a9f9b73b6540, 6=aa5007c77eb65fc3, 7=10d561c53b3c4a0f, 8=fad86614a1daadcd, 9=13e30903b9cb1d68, 10=2a12df21461fee74 |
| `kpa` | 1=ba54a1619953a866, 2=9bf695cd3c84c593, 3=384e08c50cde1ca0, 4=92a2d57f865b3068, 5=ed5cfedf57bb8060, 6=58ba38f61732016e, 7=572247daf4528b33, 8=439251a69b8f8fe7, 9=17918745831403b4, 10=755b30e57eb53bbf |
| `greedy_dual` | 1=7fbead99e760ecb6, 2=f82a763359479b77, 3=8f34cd467b55bc2e, 4=5a7469b80e04b7dc, 5=fb715c758f1b1817, 6=2f0d41b62f007a03, 7=d09bf1f0772aa4d1, 8=f107ffbdeac0e2d2, 9=a1d3f46b570b6a2c, 10=107ae13ff1b91643 |

Comparison summary: `results/R02-46445480060/summary.parquet` (80 rows, identical run IDs and identical
`deadline_met`, `p50_s`, `p99_s`, `censored`, `episodes`, `episode_s`, `sync_invocations` to the central slice of
`results/R01/summary.parquet`).

Data volumes read for the final extraction (file sizes of the raw tables):

- invocations tables of the 80 central runs: 10,474,946,087 B (colva1) + 10,514,066,651 B (colva2) =
  20,989,012,738 B (about 21.0 GB);
- episode-series extraction re-read two invocations tables (525,982,199 B total) and two events tables
  (399,567,815 B total), both runs on colva1;
- `functions_heldout.parquet` (24,248 B) and the reference calibration bundle's `functions.yaml` for the slowdown
  denominator; manifests and small Parquet metadata only otherwise.

## Latency figure (`manuscript/figures/latency.pdf`)

- **Seeds:** 1-10, pooled across seeds (10 runs per system, 80 runs total; no seed omitted).
- **Filter:** synchronous invocations (`slo_class == 0`) with arrival time `t_arrive >= 14400.0` (after the 4 h
  warm-up) and before the end of the 100,800 s run; no adversary so no forged answers.
- **Response time:** `e2e` when `outcome == "ok"`, otherwise `deadline` (lost and rejected invocations enter at their
  deadline; the same rule as `metrics.latency_censored`). Non-ok outcomes (timeout, unfinished, abandoned, rejected)
  enter at their deadline; the same `outcome == "ok"` split is used for slowdown.
- **Slowdown:** `response_time / warm_run_s[fn]` with `warm_run_s` the reference warm run time at the function's
  mapped input size (`voss.world.workload.warm_estimate_s`; trace functions map to the nearest measured
  `(base function, size)` profile of the reference bundle, `voss/world/trace_load.py`; the 194 values are committed
  in `results/raw_figures/warm_run_s.json`). Same censoring as response time (`metrics.slowdown`).
- **Aggregation and bins:** each system's histogram counts are pooled over all synchronous invocations in seeds
  1-10. Response-time bins: 2,100 log-spaced bins from 1e-4 to 1e3 s (300 per decade); slowdown bins: 3,000
  log-spaced bins from 1e-2 to 1e8 (300 per decade). Underflow and overflow were zero for both metrics. Observed
  ranges: response time 0.01473-29.99996 s; slowdown 1.0048-29850.28. The figure plots the step CDF from these bins.
- **Counts and validation:** 5,265,576 synchronous invocations per system (42,124,608 total over the eight systems).
  Per-run `sync_invocations`, `censored`, `p50_s` and `p99_s` from the raw logs equal the R02 summary values exactly
  in all 80 runs (`results/raw_figures/latency_runs.parquet`).

Means over the ten seeds (raw per-run values; censored share is the share of synchronous invocations entered at their
deadline):

| System | Sync invocations (10 seeds) | Censored (%) | Median response (s) | Median slowdown |
|---|---:|---:|---:|---:|
| VOSS | 5,265,576 | 5.0 | 0.63 | 16.8 |
| Hybrid histogram | 5,265,576 | 2.0 | 0.62 | 10.0 |
| Fixed keep-alive | 5,265,576 | 2.1 | 0.63 | 10.9 |
| Greedy-dual | 5,265,576 | 2.0 | 0.63 | 10.6 |
| On demand | 5,265,576 | 2.6 | 0.69 | 10.9 |
| Eviction-aware | 5,265,576 | 3.8 | 0.73 | 15.4 |
| Provisioned keys | 5,265,576 | 6.9 | 0.69 | 13.6 |
| KPA | 5,265,576 | 9.1 | 0.67 | 17.5 |

## Episode figure (`manuscript/figures/episode.pdf`)

One illustrative episode, not aggregate evidence:

- **Seed / function / window:** seed 1, function `tr0005` (tenant key `034642b50882/tr0005`), window
  `[14400, 21600)` s = minutes 0-120 after the 4 h warm-up.
- **Runs:** `voss` run `3147f027ca8501c8` (colva1) and `hybrid_histogram` run `15356984b35eb752` (colva1), same
  arrivals (common random numbers across systems).
- **Key holders:** from `events.parquet` `key_release` (opens a holder on the worker) and `key_dropped` (closes it)
  for `034642b50882/tr0005`, same interval rule as `metrics._intervals`. In the window both systems have three
  session-end departures of holders, at `t = 15148.214`, `16856.201` and `19719.422` s (workers 69, 495, 388):
  VOSS starts at 7 holders and refills to 7-8 after each departure; hybrid histogram starts at 4, falls to 3, 2, 1
  and returns to 4 at `19752.825`, `19762.186`, `19763.958` s.
- **Waiting invocations:** time-weighted mean over each 60 s bin of synchronous invocations of `tr0005` with
  `t_arrive <= t < t_done` (arrived and not yet finished; intervals overlapping the window). Over the window:
  VOSS mean 26.1, maximum bin mean 70.4; hybrid histogram mean 5.2, maximum 47.9.
- **Missed deadlines per minute:** synchronous invocations of `tr0005` arriving in each 60 s bin that are not
  (`outcome == "ok"` and `e2e <= deadline`), the same miss rule as `metrics.classify` with no adversary. Window
  totals: VOSS 11,972 missed of 18,738 arrivals (63.9%); hybrid histogram 1,408 of 18,738 (7.5%).
- `events.parquet`, `invocations.parquet`; no `samples.parquet` column is per function, so per-function waiting is
  computed from invocation lifetimes rather than the global `samples.pending`.

## Aggregate episode statistics (all eight systems, seeds 1-10, raw logs)

Computed from all 80 central runs with the committed definition `metrics.episodes` (10 s arrival windows whose miss
share exceeds 50%, consecutive bad windows merged per function) and the same miss rule as above. `episodes / seed`
and `episode duration / seed` are means over the ten seeds; episode duration sums over functions, so intervals of
different functions can overlap and this sum is not wall-clock occupancy. `Missed inside episodes` is the share of
all missed synchronous invocations whose function and 10 s arrival window lie in an episode. `episodes` and
`episode_s` from the raw logs equal the R02 summary values exactly in all 80 runs.

| System | Episodes / seed | Episode duration / seed (s) | Mean episode length (s) | Missed deadlines (10 seeds) | Missed inside episodes (%) |
|---|---:|---:|---:|---:|---:|
| VOSS | 5240.9 | 131232 | 25.0 | 1,393,983 | 85.5 |
| Hybrid histogram | 4108.2 | 89478 | 21.8 | 690,169 | 76.1 |
| Fixed keep-alive | 4361.3 | 95299 | 21.9 | 777,592 | 76.2 |
| Greedy-dual | 4369.6 | 97129 | 22.2 | 745,025 | 76.5 |
| On demand | 4734.7 | 116440 | 24.6 | 919,411 | 75.4 |
| Eviction-aware | 5893.2 | 135855 | 23.1 | 1,184,370 | 61.3 |
| Provisioned keys | 4933.3 | 131027 | 26.6 | 1,394,775 | 84.5 |
| KPA | 5021.2 | 143209 | 28.5 | 1,594,913 | 87.5 |

## Caption inputs

- **Latency:** "Distribution of response time (a) and slowdown (response time over warm run time) (b) of synchronous
  invocations for eight provisioning systems (500 workers, load multiplier 4.4, holder budget 8, 4 h warm-up and
  24 h measured, held-out trace split, calibrated fleet; seeds 1-10 pooled). Invocations that were lost enter at
  their deadline."
- **Episode:** "Key holders, waiting synchronous invocations (minute mean) and missed deadlines per minute of
  function tr0005 over minutes 0-120 after the 4 h warm-up (seed 1, 500 workers, load multiplier 4.4, holder
  budget 8, held-out trace split), comparing VOSS and the best baseline (hybrid histogram); one illustrative
  episode. Triangles and dotted vertical lines mark key holders whose session ends."

## Reproduction

- Generator (writes both deterministic PDFs from the compact data):
  `uv run python -m experiments.analysis.raw_figures`
- Raw-log extractor: `experiments/analysis/raw_figure_extract.py` (`--manifest central_runs.csv --out ...`,
  then `--episode-meta results/raw_figures/metadata.json --out ...`).
- Compact committed inputs: `results/raw_figures/latency_hist.parquet`,
  `results/raw_figures/latency_runs.parquet`, `results/raw_figures/episode_runs.parquet`,
  `results/raw_figures/episode_bins.parquet`, `results/raw_figures/episode_holders.parquet`,
  `results/raw_figures/warm_run_s.json`, `results/raw_figures/metadata.json`.
- The PDFs start with `%PDF` and repeated generation gives identical SHA-256 hashes.
