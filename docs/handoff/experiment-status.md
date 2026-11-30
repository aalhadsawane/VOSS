# Experiment status and handover snapshot

Last updated: **2026-11-30 16:55 IST**
Status: **stopped and archived for machine handover.**
Read `docs/handoff/HANDOVER.md` first for the full guide.

## Machine state

- **All VOSS experiments run inside rootless Podman containers.** There are no
  host-level VOSS experiment processes.
- VOSS Docker containers are stopped and removed: `noble` on colva1/colva2/colva4
  and `voss-r04` on colva3.
- Remote opencode servers and the colva4 tmux session are stopped.
- All run data is moved to the HDD tier; no VOSS run data remains on the SSDs.
- R08/R09 summaries are committed on `results/node-2026-11-27`; raw run data is
  on the HDDs.
- No machine was rebooted. **colva1 must not be rebooted; it is the lab jump
  host.**
- **No colva reservation is needed from now on.** The machines can be handed to
  the other user.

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

Ask the owners to stop the colva1 and colva3 workloads before starting a
compute-heavy VOSS run.

## Live status — 2026-11-30 16:55 IST

- **Podman runtime `voss-runtime`: Up 20 hours.**
- **OpenCode server: HTTP 200 on port 4096.**
- **R04 shard 2/4: running, 8 jobs, 76/120 manifests.**
- Host memory: **36 GiB used of 62 GiB**, container hard limit **44 GiB**.
- **Canary: `c72c6744cad261c1` matches.**
- **Actions R01/R02/R03/R07: all four queued**, waiting on GitHub runner
  capacity. They have not started.
- No host sudo is available (`sudo -n` returns 1).

R04 total across nodes is **103/480**: 76 new runs on colva4, 27 archived on
colva3. The other shards remain archived.

## Idle compute

- **colva4:** busy with R04 shard 2 at 8 jobs; no spare VOSS capacity.
- **colva2:** **idle** — no Podman, Docker API denied to `voss`.
- **colva3:** **idle** — no Podman, Docker API denied to `voss`.
- **colva1:** **idle for VOSS** — reserved for its admin workloads.
- **GitHub Actions:** **idle** — R01/R02/R03/R07 are queued, no runner assigned.

After Podman is installed on colva2 and colva3, use those three colvas:
colva2 for R04 shards 0/1, colva3 for R04 shard 3, colva4 for shard 2.

## What is left

- **R04:** 391 runs remain (480 total, 89 complete).
- **R01, R02, R03, R07:** not started; queued on Actions.
- **R05/R06/D01a/D02_DROP:** complete runs, summary collection pending.
- **V13:** 0/6; needs host-level Firecracker/TPM and cannot run in Podman.

## Next on colvas

- **Now:** R04 shard 2/4 continues on colva4 at 8 jobs; that is the safe
  memory/CPU ceiling for the 62 GB host.
- **After shard 2:** start another R04 shard on colva4, copying its archived
  data first. Do not add a second container while shard 2 runs; two 8-job
  containers would risk another host OOM.
- **colva2 and colva3:** idle for VOSS because they have no Podman and their
  Docker API is not accessible to `voss` without sudo. They cannot be used
  without an admin installing Podman or granting Docker access.
- **Actions:** R01/R02/R03/R07 can technically run on colva4, but it is already
  saturated by R04 and colva2/3 are unavailable. Keep them on Actions; colva
  runs are not a substitute for the 4-vCPU Actions fleet.

## Completed results

| Spec | Completed | Raw data location | Summary in git |
|---|---:|---|---|
| D01a | 9/9 | colva2 HDD `D01a/` | no; collect later |
| D02_DROP | 12/12 | colva4 HDD `D02_DROP/` | no; collect later |
| R05 | 120/120 | colva1 HDD `R05/` + colva4 HDD `R05/` | no; collect later |
| R06 | 90/90 | colva2 HDD `R06/` | no; collect later |
| R08 | 10/10 | colva4 HDD `R08/` | `results/node-R08` |
| R09 | 20/20 | colva4 HDD `R09/` | `results/node-R09` |
| R04 | 103/480 | colva3 HDD `R04/` (27) + colva4 HDD `R04/` (76) | no; incomplete |
| V13 | 0/6 | none | no |

R05, R06, D01a and D02_DROP are complete but their collectors were stopped at
15:10; the raw Parquet logs are intact. `experiments.collect` can summarise
them later; R06 is about 65 GB and takes hours.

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

- colva3 archived **27/120**; colva4 is running shard 2 at **76/120**.
- colva1 and colva2 had no completed runs when the handover stopped them.
- R04 is **not complete**; do not report it as a result.
- Resume on another machine with 8 jobs after copying the HDD `R04` trees; the
  `manifest.json` cache skips completed runs.

## GitHub Actions

R01, R02, R03 and R07 were restarted on `v2-freeze` at 17:02 UTC on 29 Nov;
they are cloud-only and do not use the colvas. All four are still **queued** for
runner capacity:

- R01 `46287326577`
- R02 `46287332936`
- R03 `46287338834`
- R07 `46287345705`

The previous four runs (`45964487189`, `45964478846`, `45964469303`,
`45964460660`) were canceled.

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
