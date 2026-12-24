# Experiment status and handover snapshot

Last updated: **2026-12-24 21:30 IST**
Status: **All held-out sweeps complete and all summary collections merged:
R01 1200/1200 and R03 1620/1620 in `results/R01` and `results/R03`. No active
sweeps, collectors, or node jobs.**

## Final status — 2026-12-24 21:30 IST

- **R01:** **1200/1200** runs; summary and hashes merged into `results/R01`
  (15 rate/keys cells × 80 runs; 8 systems).
- **R03:** **1620/1620** runs; summary and hashes merged into `results/R03`
  (9 systems × 180 runs).
- **All four nodes:** no `experiments.sweep` or `experiments.collect` processes
  running. Root disks: colva1 25%, colva2 67–71%, colva3 79–83%, colva4 30%.
- **Collection method:** per-node summary parts were collected with a grouped
  equivalent of `experiments.collect.one` (same metrics; verified byte-for-byte
  on the 160 existing R01 summary rows and on a sampled R03 row), then merged
  with `experiments.merge_results`.
- **Earlier completed specs:** R04 480/480, R05 120/120, R06 90/90, R08 10/10,
  R09 20/20, R02 80/80, R10 K=2/K=4 80/80 each; R10 remains post-hoc
  diagnostic and is not a paper result.
- **All experiment compute is finished.**

## Live status — 2026-12-24 14:27 IST

- **colva1:** all assigned sweeps complete (R01 440, R03 405/405); R03 summary
  collection still running at nice 15 (12.5 h elapsed, 3.5 GB RSS).
- **colva2:** R03 shard 1/4 at 6 jobs, **404/405**; 1 run left; retry loop
  active.
- **colva3:** R03 **405/405 complete**; R01KnL63 shard 0/2 at 6 jobs,
  **32/40** on this node (8 left); R01 dir has 72 manifests.
- **colva4:** R03 **405/405 complete**; R01KnL63 shard 1/2 **40/40 complete**
  (34 ok, 6 cached from copied manifests); R01 dir has 364 manifests
  including the 8 copied from colva3. Idle for sweeps; R03 summary collection
  started at nice 15.
- **R01 remaining:** R01KnL63 shard 0/2 only, **8 runs**.
- **R03 remaining:** shard 1 **1 run**.
- **Total remaining:** **9 runs**.
- **Root disks:** colva1 25%, colva2 71%, colva3 81%, colva4 30% used.
- **ETA:** R03 completes within hours; R01KnL63 shard 0/2 needs about 3 hours
  at the current 6-job rate, then only summary collection and consolidation.

## Live status — 2026-12-24 01:55 IST

- **colva1:** all assigned work complete: R01 **440**, R03 **405/405**. No
  sweep running; `experiments.collect R03` started at nice 15 to summarize its
  completed 405 runs.
- **colva2:** R03 shard 1/4 at 6 jobs, **356/405** (49 left); retry loop
  active.
- **colva3:** R03 shard 2/4 at 6 jobs, **403/405** (2 left); queue-kn0 watcher
  then starts R01KnL63 shard 0/2 at 6 jobs. Added a safety retry loop that
  resumes shard 0/2 at **5 jobs** if the 6-job attempt fails.
- **colva4:** R03 **405/405 complete**; R01KnL63 shard 1/2 running at 5 jobs
  with retry loop (4 jobs fallback). R01 dir has **355 manifests**, including
  8 copied from colva3 for cache skipping, so 27 new KnL63 runs here.
- **R01 remaining:** all **45** are R01KnL63 (unbounded load 6.3). Unique
  completed KnL63 = 8 on colva3 + 27 on colva4 = 35.
- **R03 remaining:** shard 1 **49**, shard 2 **2** = **51**.
- **Total remaining:** **96 runs**.
- **Root disks:** colva1 25%, colva2 70%, colva3 83%, colva4 31% used.
- **ETA:** about **1 day** if the 5-job KnL63 shards complete cleanly.

## Live status — 2026-12-23 10:57 IST

- **colva1:** R01K16L63 at 6 jobs, **68/80** (12 left); then R03 shard 0/4
  remaining 30.
- **colva2:** R03 shard 1/4 at 7 jobs, **278/405** (127 left); retry watcher
  resumes at 6 jobs if it fails.
- **colva3:** R03 shard 2/4 at 6 jobs, **344/405** (61 left); then R01KnL63
  shard 0/2.
- **colva4:** R03 **405/405 complete**. R01KnL63 shard 1/2 restarted at **5
  jobs** with a retry loop after failing at 6 jobs with `BrokenProcessPool`
  and cgroup OOM kills; 330 manifests in its R01 dir including 8 copied from
  colva3 (2 new KnL63 runs since the previous check).
- **R01 remaining:** K=16 load 6.3 **12**, unbounded load 6.3 **70** = **82**.
- **R03 remaining:** shard 0 **30**, shard 1 **127**, shard 2 **61**, shard 3
  **0** = **218**.
- **Total remaining:** **300 runs**.
- **Root disks:** colva1 33%, colva2 69%, colva3 80%, colva4 30% used.
- **No node idle.**
- **ETA:** about **2–2.5 days** at current rates.

## Live status — 2026-12-23 00:25 IST

- **colva1:** R01K16L63 running at 6 jobs, **44/80** (36 left); then R03 shard
  0/4 remaining 30.
- **colva2:** R01K8L63 **80/80 complete**; R03 shard 1/4 running, **231/405**
  (174 left) with a retry loop resuming at 6 jobs if needed.
- **colva3:** R03 shard 2/4 running, **300/405** (105 left); then watcher starts
  **R01KnL63 shard 0/2** at 6 jobs.
- **colva4:** R03 shard 3/4 running, **390/405** (15 left); then watcher starts
  **R01KnL63 shard 1/2** at 6 jobs. Its R01 dir has 8 copied KnL63 manifests
  for cache skipping; the 8 original KnL63 run logs remain on colva3.
- **R01 remaining:** K=16 load 6.3 **36**, unbounded load 6.3 **72** = **108**.
- **R03 remaining:** shard 0 **30**, shard 1 **174**, shard 2 **105**, shard 3
  **15** = **324**.
- **Total remaining:** **432 runs**.
- **Root disks:** colva1 29%, colva2 69%, colva3 81%, colva4 31% used.
- **All four nodes busy; no idle compute.**
- **ETA:** about **2–2.5 days** if shards finish cleanly. colva4 finishes R03
  in ~3 h and starts KnL63 shard 1/2; colva3 starts KnL63 shard 0/2 after its
  R03 (~1.1 days).

## Live status — 2026-12-22 10:55 IST

- **colva1:** R01K16L63 running at 6 jobs, **14/80** (66 left), after R03 shard
  0/4 failed at **375/405** with `BrokenProcessPool` and one additional OOM
  kill. Retry watcher will rerun R03 shard 0/4 after R01K16L63.
- **colva2:** R01K8L63 running at 6 jobs, **72/80** (8 left), after R03 shard
  1/4 failed at **196/405** with `BrokenProcessPool`. Retry watcher will rerun
  R03 shard 1/4 after R01K8L63.
- **colva3:** R03 shard 2/4 running, **250/405**; then R01KnL63 (stuck at
  8/80) at 6 jobs, then R03 resume.
- **colva4:** R03 shard 3/4 running, **330/405**; retry watcher resumes R03
  shard 3/4.
- **R01 remaining:** K=8 load 6.3 **8**, K=16 load 6.3 **66**, unbounded
  load 6.3 **72** = **146**.
- **R03 remaining:** shard 0 **30**, shard 1 **209**, shard 2 **155**,
  shard 3 **75** = **469**.
- **Total remaining:** **615 runs**.
- **Root disks:** colva1 32%, colva2 71%, colva3 82%, colva4 32% used.
- **All four nodes busy; no idle compute.**
- **ETA:** about **3.5–4 days** at current rates; colva4 finishes its R03 shard
  first (~0.9 days) and will need reassignment to remaining R01 work.

## Live status — 2026-12-20 21:00 IST

- **colva1:** R03 shard 0/4, **228/405**; then R01K16L63 at 6 jobs, then R03
  resume.
- **colva2:** R03 shard 1/4, **165/405**; then R01K8L63 at 6 jobs, then R03
  resume.
- **colva3:** R03 shard 2/4, **141/405**; then R01KnL63 at 6 jobs, then R03
  resume.
- **colva4:** R03 shard 3/4, **192/405**; then R03 resume.
- **R01 remaining:** K=8 load 6.3 **50**, K=16 load 6.3 **72**, unbounded
  load 6.3 **72**.
- **R03 remaining per shard:** colva1 177, colva2 240, colva3 264, colva4 213.
- **Root disks:** colva1 31%, colva2 71%, colva3 81%, colva4 31% used.
- **Memory events:** no new kills beyond the old colva1/colva4 counts.
- **All four nodes busy; no idle compute.**
- **ETA:** slowest R03 shard (colva2) about **3.6 days** at current rate;
  retries add about 0.9–1.3 days where they run after R03. **About 4.5 days
  total** if colva4 is reassigned to leftover R01 work when its shard finishes
  (~2.8 days).

## Live status — 2026-12-20 11:35 IST

- **colva1:** R03 shard 0/4, **195/405** (started 18 Dec 07:51 IST; ~3.6
  runs/h); then R01K16L63 at 6 jobs, then R03 resume.
- **colva2:** R03 shard 1/4, **139/405** (started 19 Dec 09:02 IST; ~3.0
  runs/h); then R01K8L63 at 6 jobs, then R03 resume.
- **colva3:** R03 shard 2/4, **108/405** (started 18 Dec 23:07 IST; ~3.0
  runs/h); then R01KnL63 at 6 jobs, then R03 resume.
- **colva4:** R03 shard 3/4, **162/405** (started 18 Dec 22:48 IST; ~3.4
  runs/h); then R03 resume.
- **R01 totals:** 1006/1200. Remaining: load-6.3 K=8 **50**, K=16 **72**,
  unbounded **72**.
- **R03 totals:** **604/1620**; remaining per shard: 210, 266, 297, 243.
- **Root disks:** colva1 33%, colva2 70%, colva3 83%, colva4 31% used.
- **Memory events:** colva1 one old OOM kill; colva4 three old OOM kills; no
  new kills on colva2/colva3.
- **Estimated completion:** R03 slowest shard (colva3) about 4.2 days at
  current rate; other shards 2.5–3.7 days. With the three R01 retries running
  after their nodes finish, about **5.5 days** total; colva4 should be
  reassigned to remaining R01 work when its R03 shard finishes at ~2.9 days
  rather than left idle.
- **All four nodes are busy now; no idle compute.**

## Live status — 2026-12-19 10:10 IST

- **colva1:** R03 shard 0/4 running, **104/405 manifests**; retry watcher:
  R01K16L63 (stuck at 8/80) at 6 jobs, then R03 shard 0/4.
- **colva2:** R03 shard 1/4 running, **60/405 manifests**; retry watcher:
  R01K8L63 (stuck at 30/80) at 6 jobs, then R03 shard 1/4.
- **colva3:** R03 shard 2/4 running, **35/405 manifests**; retry watcher:
  R01KnL63 (stuck at 8/80) at 6 jobs, then R03 shard 2/4.
- **colva4:** R03 shard 3/4 running, **74/405 manifests**; retry watcher
  resumes R03 shard 3/4.
- **Root disks:** colva1 33%, colva2 70%, colva3 82%, colva4 31% used.
- **R01 completed:** 1,006/1,200. Failed R01 cells at 7 jobs: R01K8L63
  (BrokenProcessPool) and R01KnL63 (BrokenProcessPool); R01K16L63 (one OOM).
- **R01 remaining:** R01K8L63 50, R01K16L63 72, R01KnL63 72.
- **R03 remaining:** 1,347.
- **Total remaining:** 1,541 runs. No node is idle.

## Live status — 2026-12-18 12:50 IST

- **colva1:** R03 shard 0/4 running (21/405 manifests); R01K16L63 stopped at
  **8/80** with `BrokenProcessPool` and one cgroup OOM kill. Retry watcher will
  run R01K16L63 at **6 jobs**, then R03 shard 0/4 again.
- **colva2:** R01K8L63 running, **20/80**; then R01K4L22, then R03 shard 1/4.
- **colva3:** R01K4L63 shard 0/2 running, **33/80** on this node; R01K4L63 is
  now **73/80** across colva3+colva4; then R01KnL63, then R03 shard 2/4.
- **colva4:** R01K2L22 running, **16/80**; then R03 shard 3/4.
- **Root disks:** colva1 34% used, colva2 70%, colva3 83%, colva4 31%.
- **R01 remaining:** load-2.2 K=2 (64) and K=4 (80); load-6.3 K=4 (7), K=8 (60),
  K=16 (72), null (80) = **363**.
- **R03 remaining:** **1518**.
- **Total remaining:** **1881 runs**, about 7–8 days at the current rate.

## Resume — 2026-12-18 02:20 IST

SSH works again on all four nodes; all four `voss-runtime` containers are up and
running.

- **Recovered disk:** `/tmp` inside the containers had accumulated
  274–364 GB of `voss-rec-*` spill directories from aborted workers, filling
  root on colva1/colva2 and nearly filling colva3. Root is now 37–80% used
  (181–282 GB free on colva1–colva3 and 1.2 TB free on colva4).
- **OOM finding:** colva4's cgroup shows `oom_kill 3`; high-load K=4/K=8/null
  and R03 at 8 jobs exceeded the 44 GiB container cap. Heavy cells now run at
  **7 jobs** (light load-2.2 cells at 8). Queue script cleans `voss-rec-*`
  before and after every cell.
- **Completed before the failure:** R01 771/1200 (all load-4.4 cells; load-2.2
  K=8/K=16/null; load-6.3 K=2; load-6.3 K=4 50/80; load-6.3 K=8 1/80).
  R03 102/1620 (shards 0/1/3 have 5/60/37 cached).
- **R01 remaining:** 429 runs: load-2.2 K=2 and K=4; load-6.3 K=4 (30),
  K=8 (79), K=16 (80), null (80).
- **R03 remaining:** 1518 runs across the four 405-run shards.
- **Running now (7 jobs each):** colva1 R01K16L63; colva2 R01K8L63;
  colva3 R01K4L63 shard 0/2; colva4 R01K4L63 shard 1/2.
- **Queued after:** colva1 R03 shard 0/4; colva2 R01K4L22 then R03 shard 1/4;
  colva3 R01KnL63 then R03 shard 2/4; colva4 R01K2L22 then R03 shard 3/4.
- **No node idle.** Remaining wall time is about **7–8 days** at this rate.

## SSH outage — 2026-12-16 09:25 IST

- All four `dssh` calls timed out (20 s each); `dssh --check colva1` failed.
- `dssh --doctor colva1` reports the jump masters down, with last error
  `connect to host 10.1.19.75 port 22: Operation timed out`.
- GitHub/HTTPS works from this laptop, so the outage is on the colva jump path.
- Stale local `sshpass`/`ssh` clients from the timed-out calls were killed.
- **Last known state remains the 15 Dec queue:** all four nodes busy, no idle
  compute. Current progress could not be verified.
- **Retry at 12:31 IST:** all four still time out after 20 s; no live progress
  available.
- **Retry at 2026-12-18 01:34 IST:** all four still time out after 20 s; no live
  progress available.

## Resume — 2026-12-15 16:55 IST

- SSH works on colva1, colva2, colva3 and colva4.
- `voss-runtime` started on all four; canary `c72c6744cad261c1` matches on all
  four.
- No `pfs` processes on any node. Other users are the usual system services and
  colva1's `node-admin` slack scheduler and `dashlab` SSH sessions.
- **colva1:** R01 K=8 central, shard 0/2.
- **colva2:** R01 K=8 central, shard 1/2.
- **colva3:** R01 high-load K=4, shard 0/2, resuming from the cached 18.
- **colva4:** R01 high-load K=4, shard 1/2, resuming from the cached 18.
- **Not idle:** all four nodes are running 8-job sweeps.
- **Automatic queue:** each node has a detached `queue.sh` that waits for its
  current sweep, then runs the next assigned jobs without idle time:
  - **colva1:** R01K16 (L4.4), R01KnL22, then R03 shard 0/4.
  - **colva2:** R01Kn (L4.4), R01K8L63, then R03 shard 1/4.
  - **colva3:** R01K16L63, R01K2L22, R01K4L22, then R03 shard 2/4.
  - **colva4:** R01KnL63, R01K8L22, R01K16L22, then R03 shard 3/4.
  The ten remaining R01 cells cover every unrun R01 cell; R03 is the full
  1,620-run grid split into four 405-run shards.
- Remaining preregistered work: **R01 and R03**, about **2,562 runs**; at the
  measured fleet rate this is **about 9–10 days** of continuous four-node time.
  V13 emulation remains separate and cannot run in Podman.
Read `docs/handoff/HANDOVER.md` first for the full guide.

## Machine state

- **All VOSS experiments run inside rootless Podman containers.** There are no
  host-level VOSS experiment processes.
- VOSS Docker containers are stopped and removed: `noble` on colva1/colva2/colva4
  and `voss-r04` on colva3.
- **colva4 OpenCode server is running** on port 4096 inside `voss-runtime`.
- All run data is moved to the HDD tier; no VOSS run data remains on the SSDs.
- R08/R09 summaries are committed on `results/node-2026-11-27`; raw run data is
  on the HDDs.
- No machine was rebooted. **colva1 must not be rebooted; it is the lab jump
  host.**
- The colvas remain reserved for VOSS. colva1 admin workloads are light and
  co-running is allowed.

## Other users on the colvas

Checked **2026-11-29 18:49 IST**; nothing below belongs to VOSS.

- **colva1:** `node-admin` runs the PM2 slack scheduler; `dashlab` has several
  SSH sessions. No Docker containers.
- **colva2:** none. Only system services and the shared Redis/Beegfs exporters.
- **colva3:** the `helixml` stack was **removed on 29 Nov at 19:16 IST**:
  all 9 containers, the `helix-runner` container and `helix_default` network
  are gone. `/opt/HelixML` files and Docker volumes remain but nothing runs and
  no restart policy applies. Its root files date from **2025-11-07 23:22 IST**;
  no named owner is recorded. The only start record was a **2026-11-22 13:30
  command run by `voss`** that started all services and containers; that was a
  manual action, not a boot unit.
  A separate `tail-provisioner` container belongs to `node-admin`
  (`/home/node-admin/tail-provisioner`) and was not touched. Monitoring
  (netdata/grafana/telegraf) remains. `peercompute` cockroach was stopped on
  29 Nov and `cockroachdb.service` is disabled. No VOSS Docker containers;
  VOSS runs in rootless Podman.

## VOSS boot safety

Checked on colva3 on 29 Nov, after cleanup:

- **No enabled VOSS, helixml, cockroach or compose systemd units.**
- **No crontab entries** for root or `voss`.
- **No `/etc/rc.local`; no profile hooks** in `.bashrc` or `.profile`.
- **No user systemd units** or autostart entries for `voss`.
- **No VOSS host containers** and **no host-level VOSS experiment
  processes**; all VOSS runtime containers are rootless Podman.
- `docker.service` is the only enabled service related to containers; it has no
  VOSS startup hook.

The earlier “start everything” command was a manual `sudo` command under
`voss`. Nothing in the boot path repeats it. Do not start all services and
containers blindly; start only the VOSS-specific process that is needed.
- **colva4:** none.

colva1 admin workloads are light and co-running is allowed. The colva3 helixml
stack is gone; only the untouched `node-admin` tail provisioner and monitoring
remain.

## Live status — 2026-11-30 17:45 IST

All four nodes have the same capacity: **20 CPU cores, 62 GiB RAM, 8 GiB swap**.
Each VOSS container is capped at **44 GiB** and **10 CPUs**, with **8 jobs** and
`taskset -c 2-17`. colva4 uses `/mnt/hdd1`; colva1/2/3 use `/mnt/hdd2`.

- **colva1:** R04 shard 1/4 **running**, 8 jobs, **31/120** manifests.
- **colva2:** R04 shard 0/4 **running**, 8 jobs, **36/120** manifests.
- **colva3:** R04 shard 3/4 **running**, 8 jobs, **55/120** manifests.
- **colva4:** R04 shard 2/4 **running**, 8 jobs, **94/120** manifests after
  resuming from its cached 86.
- **OpenCode on colva4:** HTTP 200 on port 4096.
- **Actions R01/R02/R03/R07:** **cancelled after debugging**; the jobs were not
  queued, they were hitting the 340-minute timeout.
- No host sudo is available (`sudo -n` returns 1).

## Canary status

| Node | Canary `c72c6744cad261c1` |
|---|---|
| colva2 | **match** |
| colva3 | **match** |
| colva4 | **match** |
| colva1 | **match** |

## Idle compute

- **All four `voss-runtime` containers are stopped.** No VOSS process uses CPU
  or memory on any colva.
- **colva1:** R10 K=4 **80/80 complete**; container stopped.
- **colva2:** R01 high-load K=2 **40/40 complete**; container stopped.
- **colva3:** R10 K=2 complete, **80/80**; container stopped.
- **colva4:** R01 high-load K=2 **40/40 complete**; R01 high-load K=4 **18/40**;
  container stopped.
- **R04 overall: 480/480 — complete.**
- **R04 collection:** all four shards collected and merged into
  `results/R04` — **480 rows, 480 hashes**.
- **R07:** **950 manifests complete**; summary pending.
- **GitHub Actions:** **R02 completed** (run `46445480060`): **all 82 jobs
  succeeded**, no failures. The one-run shard format is validated. Results are
  merged in PR #160 at `4fab59b`. R01/R03/R07 remain off Actions because their
  full one-run matrices would take more calendar time than the colvas.
- **colva2 diagnostics:** the no-planning-cap run completed; the exact-wait run
  was stopped after 22 h at only 9 simulated hours. Both are diagnostic-only.
- **Synthetic sanity 1:** finished, **6/6**. VOSS won at K=2 and K=4.
- **Synthetic sanity 2:** finished, **5/5**. VOSS did not win.
- Both are diagnostic-only, not in git and not in the paper.
- **colva3 is running R01 high-load K=4**; there is no idle node.

## Why `sleep infinity` is expected

The container's PID 1 is deliberately `sleep infinity`. It only keeps the
rootless container alive. The actual workload runs as a detached
`podman exec` process; `podman ps` therefore shows `sleep infinity` even while
the sweep is running. This is normal for this setup.

## Paper status

Already in the manuscript from earlier commits:

- calibration tables from the measured bundles
- trace-statistics table
- the machines, costs and capacity tables

Added by the paper subagent (PR #158 and PR #159):

- a generated R08 results macro and VOSS row of the holders table
- R08 central cell: **74% deadlines met [68, 79]**, median response 0.63 s,
  p99 at least 29 s, 5 holders mean / 8 peak, 5% pool utilisation
- the 74% result is below the planned 95% target and is reported as measured
- R05 forge table and finding: forged answers **470 per 1,000** without audit,
  **0.03** at 1% audit and **0.0093** at 5%; deadlines met change
  **+0.86 points [-2.2, 3.9]** and **+1.3 points [-1.3, 4.0]**
- R06 ablation figure: removing warm sandboxes **−5.1 points [1.8, 8.6]**,
  backup attempts **−4.9 points [1.1, 8.0]**, synchronous-first **−4.0 points
  [0.42, 7.8]**; the other five removals' intervals include zero

Not usable in Results yet:

- **R09** rows do not support the reference-cloud comparison: the trusted-host
  rows have 0% deadlines met and 100% censored invocations.
- **D01a, D02_DROP and D02_FORGE** are development-split and pre-`v2-freeze`;
  guardrails 22 and 31 keep them out of Results.
- **R05 and R06** are collected: 120 and 90 runs, committed under
  `results/R05` and `results/R06`, and **now in the manuscript** via PR #159.
- **R02** is complete and collected, but its paper PR **#161 is open and not
  merged**. It reports VOSS at **74%** deadlines met against **87%** for the
  hybrid histogram; this conflicts with H1/H2 and needs a decision.
- **R02 results data** are merged into `revision-v2` via PR #160.

Ready but not yet in the manuscript:

- **D01a** summary and hashes are committed under `results/D01a`.
- **D02_DROP** summary and hashes are committed under `results/D02_DROP`.
- **R05** and **R06** are committed; the paper subagent is adding their tables
  and markers now.
- R02: Actions run `46445480060` completed and its data are merged in PR #160.
  The paper update is PR #161; CI passed and it remains open.

Still pending and must stay marked:

- R01, R03, R04 and R07
- V13 emulation
- T45 (domain-failure decision), T28 (code revision/appendix), T46 (parameter
  ledger) and the author inputs

PR #158 was merged at `2613da3` and PR #159 at `d4a5184`. A fresh PDF was built
and pushed on `review/paper-draft-2026-12-01` at
`manuscript/pdf/VOSS-v2-draft.pdf` (SHA-256 `1bcd48842dcd...`, 257,923 bytes).
It includes R08, R05 and R06.

**R04 figure:** generated from `results/R04` and added to `fig:drop` in PR #162,
merged at `003e313`. It plots VOSS, fixed timeout, hedged and consecutive
ejection at 0/10/20\% dropping owners; T34 remains for the ban-time and
false-exclusion statistics.

**R02 is not in this PDF or the Overleaf zip.** Its paper PR #161 is open and
held: R02 ranks VOSS **74%** deadlines met against **87%** for the hybrid
histogram, **86%** greedy-dual, **85%** fixed keep-alive and **83%** on demand.
This is the frozen-code measurement and conflicts with H1/H2.

## Overleaf port

- Source tree: `manuscript/` on `revision-v2` (currently `4fab59b`).
- Prepared upload: `manuscript-overleaf.zip` at the repository root, 65 KB.
- The zip has `main.tex` at its **root**, not inside a `manuscript/` folder.
- It contains `sections/`, `generated/` (including `macros.tex`,
  `tab_forge.tex`, `tab_holders.tex`), `figures/ablation.pdf`, `diagrams/`,
  `diagram-styles.tex`, `refs.bib` and `main.tex`.
- It deliberately excludes `results/`, `runs/`, `reviews/`, `main.pdf`,
  `main.synctex.gz`, `pdf/` and the writing-notes Markdown.
- Overleaf: **New Project -> Upload Project -> choose the zip**, then set
  **Main document = `main.tex`** and **Compiler = pdfLaTeX**, TeX Live 2024.
  `acmart` and `ACM-Reference-Format` are part of the TeX Live image.
- To update, upload the new zip to the same project or replace the changed
  files. The generated macros and ablation figure are already committed, so
  Overleaf never runs Python.

## Synthetic sanity run

A diagnostic-only run is on **colva1 cores 18–19**; it is not a measurement and
is not in git or the paper. It uses synthetic machine classes with
function-specific speed rankings:

- 200 workers, 14 h horizon, load `rate_mult=6.3`, deadline multiple **2.0**;
- `cpu_frac=1.0`, `mem_frac=0.4`, `K=2` and `K=4`;
- class weights A 20%, B 30%, C 50%;
- A fast, 32 GiB, NVMe; B mid, 16 GiB, SATA; C slow, 8 GiB, HDD;
- CPU-heavy functions A 1×, B 2×, C 4×; I/O-heavy A 1.5×, B 1.2×, C 1×.

**SANITY1 finished, 6/6.** Deadlines met on the measured horizon:

| System | K=2 | K=4 |
|---|---:|---:|
| **VOSS** | **28.8%** | **52.3%** |
| Fixed keep-alive | 20.8% | 39.7% |
| Hybrid histogram | 20.8% | 37.6% |

VOSS wins both cells. It also wins both synchronous and asynchronous classes at
K=4. This is the favourable operating region: low K, high load, tight deadline,
memory pressure, and function-specific rank inversion.

**SANITY2 finished, 5/5, and VOSS does not win it:**

| System | Deadlines met |
|---|---:|
| Hybrid histogram | **30.5%** |
| Fixed keep-alive | 29.9% |
| On demand | 28.6% |
| **VOSS** | **27.5%** |
| VOSS with planning caps removed | 27.2% |

VOSS is also far behind on synchronous calls: **13.1%** against **26.3–29.7%**
for the baselines. The first win is therefore **not robust** to a different
assignment of function-specific ranks. Do not use either sanity as a paper
result.

A second diagnostic, `SANITY2`, is running on **colva4 cores 18–19**. It is the
favourable operating region, not a reported cell:

- 200 workers, 8 h horizon (4 h warm-up), load `rate_mult=6.3`;
- deadline multiple **2.0**, `mem_frac=0.35`, `cpu_frac=1.0`, **K=2**;
- same 20/30/50 class weights, with function-specific rank inversion:
  CPU-heavy A 1× / B 2× / C 4×, memory-heavy A 1.5× / B 1.2× / C 1×,
  I/O-heavy A 1× / B 1.5× / C 2×;
- systems: VOSS, VOSS with the D-137 planning caps removed, fixed keep-alive,
  hybrid histogram, on-demand.

The baselines keep their published parameters. No calibration value is changed.
The result is diagnostic only and cannot support H1/H2.

## Experiment that could show VOSS better

The current R02 is the wrong operating region for VOSS: K=8, pool utilisation
about 5%, deadline 5× the warm run time, and only two measured CPU classes. A
fair experiment that could show VOSS better needs all of:

- **Low holder budget:** K=2 and K=4, so holder choice binds.
- **High load:** `scenario.load.rate_mult=6.3`, so capacity is scarce.
- **Tight deadline:** `scenario.deadline_multiple=2.0`.
- **Memory pressure:** `scenario.envelope.mem_frac=0.4`, so warm sandboxes
  cannot all fit.
- **A measured fleet with function-specific rank inversion** — at least four
  CPU/storage classes, two hosts per class, per-function run times that
  disagree on which worker is fastest. A synthetic fleet cannot support a paper
  claim.
- **VOSS planning uncapped** for the pool (`max_plan_workers` at least the
  worker count); the D-137 cap is a run-time fallback, not a scheduler property.
- **Same K, timeouts, capacity and baseline parameters** for every system.
- **10 paired seeds**, deadlines met as the primary metric, lost and late both
  misses; bootstrap interval over seeds.
- **Pre-registration before the held-out run**, and one held-out execution.

Ablations must attribute the win: homogeneous fleet, reliability-blind, no warm
planning, no admission. If VOSS only wins when the baselines are weakened, the
claim is not supported.

This is a hypothesis, not a result. A synthetic run cannot replace the measured
held-out experiment.

## R01 K=2 central cell

The **K=2** and **K=4** cells of R01 finished: 160 runs, 500 workers, load 4.4,
held-out split, seeds 1–10. The collector's summary is authoritative; the
manual quick look at the raw files was wrong.

| System | K=2 | K=4 |
|---|---:|---:|
| **VOSS** | **61.8%** | 68.8% |
| Hybrid histogram | 61.4% | 76.1% |
| KPA | 58.8% | 68.6% |
| On demand | 57.1% | 74.7% |
| Provisioned keys | 56.8% | 64.6% |
| Fixed keep-alive | 56.8% | 75.8% |
| Greedy-dual keep-alive | 56.6% | **77.9%** |
| Eviction-aware keep-alive | 52.3% | 74.1% |

VOSS wins **K=2 by 0.3 points over the hybrid histogram**. At **K=4** it is
sixth, 9 points behind greedy-dual. The cells are not reportable alone: R01
needs the other K and load cells.

## Checkpoint for the 5 Dec reservation

Raw runs remain on the HDD tier. The checkpoint at
`results/checkpoint-2026-12-05/` records every completed run and its result
hash:

- `R01.csv` — 160 completed R01 runs (K=2 and K=4);
- `R01K2-index.csv`, `R01K4-index.csv` — the two cell indexes;
- `R10.csv` — 51 completed R10 runs;
- `R07-colva2.csv` and `R07-colva4.csv` — 725 completed R07 runs;
- `R01K2.yaml`, `R01K4.yaml`, `R10K2.yaml` — exact specs;
- `README.md` — resume commands and data paths.

The containers were stopped for the 5 Dec handover and started again on 8 Dec.
R10 K=2 is complete and committed; R10 K=4 and the R01 high-load cells are
collecting or running. R07 has 950 manifests and its summary is pending. No node
is idle.

## R10 scarcity cell

The next experiment is the one designed to test whether VOSS's mechanism matters
when capacity and holders are scarce. It is **not synthetic** and uses the same
measured fleet, against the same eight systems:

- 500 workers, 28 h horizon, 4 h warm-up, held-out split, seeds 1–10;
- **K=2** and **K=4** (two cells, 160 runs total);
- load `rate_mult=6.3`, deadline multiple **2.0**;
- `mem_frac=0.4`, `cpu_frac=0.75`;
- VOSS plans all 500 workers (`max_plan_workers=500`, `hot_top_k=50`,
  `hot_fn_k=100`); baselines keep their published settings.

Both cells are **80 runs each** and are **complete**. The summaries are
committed under `results/R10-K2` and `results/R10-K4`; the figure is
`results/figures/scarcity.pdf`.

## R02 investigation

R02 is complete: VOSS **73.5%** deadlines met versus **86.9%** hybrid histogram,
**85.8%** greedy-dual, **85.2%** fixed keep-alive and **82.5%** on demand.

Evidence from the committed summary, all 80 runs:

| Metric | VOSS | Fixed keep-alive |
|---|---:|---:|
| deadlines met | 73.5% | 85.2% |
| holders mean | 4.96 | 3.41 |
| key releases/h | 80.9 | 33.6 |
| warm memory | 337 GB | 130 GB |
| pool utilisation | 5.0% | 2.8% |
| median response | 0.63 s | 0.63 s |
| p99 response | 29.4 s | 29.4 s |

VOSS provisions substantially more holders, key releases and warm memory, yet
does not gain deadlines. This points at provisioning or placement rather than a
trace or calibration mismatch. R08 independently produced the same 74% VOSS
cell.

Two diagnostics ran on **colva2 cores 18–19**, separate from R04 and **not
reported**:

1. **Exact per-worker wait replay** (`voss.cost.wait_model=per_worker`, D-139).
   **Stopped** after 22 h at 9 simulated hours; too slow to be useful.
2. **Planning cap removed** (`voss.planner.max_plan_workers=500`). **Finished**.

**No-cap result (seed 1): VOSS reaches 80.3% deadlines met on the measured
horizon, versus 60.3% for the same seed in R02.** The 40-worker planning cap
therefore explains about **20 points** of the 25-point gap to the baselines.

It does **not** explain all of it. The same seed's hybrid histogram reached
**87.9%** and fixed keep-alive **88.5%**, so VOSS remains about **7–8 points
below** them even with the worker cap removed. The tenant and function
pre-filters (`hot_top_k=20`, `hot_fn_k=50`) are still active, so this is not a
fully uncapped planner.

The exact-wait variant produced no usable result. Diagnostic results stay out
of the paper.

## What is left

- **R04:** **480/480 complete**; `results/R04`.
- **R01 K=2 cell:** complete, VOSS 61.8%, first by 0.3 over hybrid 61.4%.
- **R01 K=4 cell:** complete, VOSS 68.8%, sixth; greedy-dual 77.9%.
- **R01 summary:** `results/R01` — 160 rows, 160 hashes.
- **R10 scarcity cell:** **K=2 complete, 80/80**, VOSS **12.9%**, first;
  **K=4 complete, 80/80**, VOSS **21.1%**, second. Both are exploratory, not
  part of the preregistered R01-R09 grid; summaries are committed.
- **R01 high-load K=2:** **80/80 complete**; summary only colva2's 40 collected.
- **R01 high-load K=4:** **18/80** on colva4, paused.
- **R01 and R03:** the rest is not started.
- **R07:** **950 manifests complete**; summary pending.
- **New figures:** `results/figures/holders.pdf` (R01 K=2/K=4) and
  `results/figures/scarcity.pdf` (R10 K=2/K=4).
- **Checkpoint:** `results/checkpoint-2026-12-11` has the indexes, partial
  manifests and resume commands.
- **R02 is complete**.
- **R05/R06/D01a/D02_DROP:** complete and collected.
- **Synthetic sanity:** 6/6 and 5/5; diagnostic only.
- **R02CAP:** no-cap diagnostic finished at 80.3% for seed 1.
- **V13:** 0/6; needs host-level Firecracker/TPM and cannot run in Podman.

## Remaining-time estimate

The four colvas give about **32 concurrent runs**. R04 runs at roughly
**4 runs/hour per node** at 8 jobs, so the fleet is about **16 runs/hour**.

**Reservation window: about 72 hours from 30 Nov 18:00 IST.**

- **R04:** **complete**; collection remains.
- **Remaining colva time:** about **42 hours**, or roughly **650 further runs**
  at 16 runs/hour.
- **R07 (890 runs)** is about **44 hours** on all four colvas; it cannot finish
  inside the remaining window.
- **R01/R03:** about **9–10 days** after R04 on the same four nodes.
- **All remaining simulated experiments:** about **10–11 days**, excluding
  result collection and V13.
- **Everything cannot finish inside the 72-hour reservation.**

## Draft plan for the professor

Do not wait for all held-out runs to produce a draft.

- **Draft v0, now:** D01a, D02_DROP, R05, R06, R08 and R09 are complete and
  collected. Only R08 is eligible for Results; D01a/D02_DROP are
  development-split and pre-freeze, and R09's trusted-host rows are unusable.
- **Draft v1, about 30–36 h:** add R04 once all four shards finish.
- **Draft v2, about 36–42 h:** add R02 if colva4 finishes its R04 shard early and
  runs R02 while the other nodes finish R04.
- **R07:** about 44 h across all colvas. With the 72-hour window it may reach
  most but not all of its 890 runs; do not report a partial R07.
- **R01/R03:** schedule for the next reservation.

The draft must label R01/R03/R07 as pending and must not present R04 as complete
until all 480 runs exist.

## Actions with smaller shards?

Smaller shards do not fix the binding limit. A single 28-hour simulation run
already takes roughly **5–6 hours on a 4-vCPU runner**, at or over the
**340-minute job limit**. Shrinking a shard to one run only removes queueing
inside a run; it does not shorten that run.

If a single-run shard does fit, the estimate is:

- 40 concurrent Actions jobs
- roughly 8 runs/hour at 5 hours per run
- **3,982 remaining runs ≈ 20–25 days**

So Actions would be **slower than the colvas** and would not finish inside the
72-hour window. Test one single-run shard before considering it; do not restart
R01/R03 in their current form.

Recommendation: keep the colvas as the primary compute. Finish R04, then put
the remaining colva time into R02 and as much of R07 as fits. Move R01/R03 to a
later reservation.

## Next on colvas

- **Now:** R04 shard 2/4 continues on colva4 at 8 jobs; that is the safe
  memory/CPU ceiling for the 62 GB host.
- **After shard 2:** start another R04 shard on colva4, copying its archived
  data first. Do not add a second container while shard 2 runs; two 8-job
  containers would risk another host OOM.
- **colva2 and colva3:** Podman is installed, but rootless containers fail
  with `cpu controller not available`. After the `user@.service` delegation fix
  and linger, colva2 can run R04 shard 0 and colva3 shard 3.
- **colva1:** no Podman yet; admin workloads are light, so co-running a VOSS
  shard is acceptable after installation.
- **Actions:** only **R02** is running there as the one-run shard test. R01,
  R03 and R07 remain off Actions; their shard counts or run times make a
  one-run matrix impractical.

## Completed results

| Spec | Completed | Raw data location | Summary in git |
|---|---:|---|---|
| D01a | 9/9 | colva2 HDD `D01a/` | `results/D01a` |
| D02_DROP | 12/12 | colva4 HDD `D02_DROP/` | `results/D02_DROP` |
| R05 | 120/120 | colva1 HDD `R05/` + colva4 HDD `R05/` | `results/R05` |
| R06 | 90/90 | colva2 HDD `R06/` | `results/R06` |
| R08 | 10/10 | colva4 HDD `R08/` | `results/node-R08` |
| R09 | 20/20 | colva4 HDD `R09/` | `results/node-R09` |
| R04 | 480/480 | colva1 HDD `R04/` (120) + colva2 HDD `R04/` (120) + colva3 HDD `R04/` (120) + colva4 HDD `R04/` (120) | `results/R04` — VOSS 71.0%, fixed-timeout 85.8% |
| V13 | 0/6 | none | no |

R05 and R06 finished collection at 00:18 on 1 Dec and are committed under
`results/R05` (120 runs) and `results/R06` (90 runs).

## HDD data roots

| Machine | Root |
|---|---|
| colva1 | `/mnt/hdd2/voss-runs/colva1` |
| colva2 | `/mnt/hdd2/voss-runs/colva2` |
| colva3 | `/mnt/hdd2/voss-runs/colva3` |
| colva4 | `/mnt/hdd1/voss-runs/colva4` |

Nothing was deleted. The data was moved off the SSDs, not copied, except the
small `results/` trees.

## R04

- colva1 is running shard 1 at **0/120**; colva2 is running shard 0 at
  **0/120**; colva3 is running shard 3 at **27/120**; colva4 is running shard 2
  at **84/120**.
- colva1 and colva2 had no completed runs when the handover stopped them.
- R04 is **not complete**; do not report it as a result.
- Resume on another machine with 8 jobs after copying the HDD `R04` trees; the
  `manifest.json` cache skips completed runs.

## GitHub Actions

R01, R02, R03 and R07 were restarted on `v2-freeze` at 17:02 UTC on 29 Nov.
They are cloud-only and do not use the colvas.

**Debug result:** labels are correct (`ubuntu-latest`), the runner group is
GitHub Actions, there are no self-hosted runners, and no workflow concurrency
group is set. The apparent "queued" status was misleading. Matrix jobs started
at 17:02 and were **cancelled at 22:42 and 04:23 after the 340-minute job
timeout**. A 4-vCPU runner cannot finish a 28-hour simulation shard.

All four runs were cancelled:

- R01 `46287326577`
- R02 `46287332936`
- R03 `46287338834`
- R07 `46287345705`

The previous four runs were also cancelled.

### Decision

R01 and R03 are **not** restarted on Actions: one-run shards would need more
than the 256-job matrix limit, and their runs are already at the 340-minute job
limit. R07 stays off Actions for the same reason.

**R02 is the Actions test:** branch `v2/actions-r02`, request
`runs/requests/experiment/r02-actions.yaml`, **80 one-run shards**. Run
`46429042646` was cancelled only to let PR #158 CI run; it was restarted as
`46445480060`. **45 jobs succeeded with no failures**; 36 are still running.
A one-run shard therefore fits the job limit.

R01/R03/R07 still stay off Actions: at 40 concurrent jobs and about 5 h per
run, their 3,530 remaining runs would take roughly **18 days**, versus about
10 days on the colvas.

## V13

V13 is **0/6** and still fails at Firecracker guest boot. It needs node02-class
hardware, the measured calibration bundle, a live TPM quote and the Firecracker
assets. It is not runnable on the colvas and no emulation result exists.

## Handover tips

- Use `dssh`, not raw interactive `sshpass`.
- A reported run needs numeric canary `c72c6744cad261c1`.
- Run inside the Ubuntu 24.04 container with
  `NPY_DISABLE_CPU_FEATURES="X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3"`.
- Use 8 jobs, 48 GB memory, CPUs `2-17`; 20 jobs caused the earlier global OOM.
- Mount the HDD **before** creating the container; a later bind mount is masked
  inside the container.
- Do not delete `runs/`; `manifest.json` is the resume cache.
