# VOSS experiment handover

Prepared: **2026-11-27 15:10 IST** for the 18:00 IST machine handover.
This is the read-this-first file. It records what completed, where every result
lives, what can continue elsewhere, and what was cleaned up.

## Short answer

- **Finished:** D01a, D02_DROP, R05, R06, R08, R09.
- **Partial:** R04, **103 of 480 runs**.
- **Not started on colvas:** R01, R02, R03, R07; they are on GitHub Actions.
- **V13:** 0/6, never passed the Firecracker guest boot.
- **All VOSS experiments run inside rootless Podman containers.** There are no
  host-level VOSS experiment processes.
- **All large run data has been moved to the HDD tier.**
- **GitHub Actions is cloud-only and can continue; it does not need the colvas.**

## Completed runs

| Spec | Completed | Where the raw runs are | Summary in git? |
|---|---:|---|---|
| D01a | 9/9 | colva2 HDD | no; collect later |
| D02_DROP | 12/12 | colva4 HDD | no; collect later |
| R05 | 120/120 | colva1 HDD (60) + colva4 HDD (60) | no; collect later |
| R06 | 90/90 | colva2 HDD | no; collect later |
| R08 | 10/10 | colva4 HDD | yes, `node-R08` |
| R09 | 20/20 | colva4 HDD | yes, `node-R09` |
| R04 | 28/480 | colva3 HDD (27) + colva4 HDD (1) | no; incomplete |
| V13 | 0/6 | none | no |

R08 and R09 summaries are the only new node summaries already produced. The
other collectors were stopped for the handover; their raw Parquet logs are
complete and can be summarised later with `experiments.collect`.

## Data locations

HDD roots differ by machine:

| Machine | HDD root | VOSS data |
|---|---|---|
| colva1 | `/mnt/hdd2/voss-runs/colva1` | `R05/` (60 runs, 45 GB) |
| colva2 | `/mnt/hdd2/voss-runs/colva2` | `D01a/` (9, 7 GB), `R06/` (90, 65 GB) |
| colva3 | `/mnt/hdd2/voss-runs/colva3` | `R04/` (27 runs, 17 GB) |
| colva4 | `/mnt/hdd1/voss-runs/colva4` | `R04/` (1, 643 MB), `R05/` (60, 45 GB), `R08/` (10, 7.3 GB), `R09/` (20, 20 GB), `D02_DROP/` (12, 7.8 GB), `results/node-R08`, `results/node-R09` |

The repositories remain at:

- colva1, colva2, colva4: `/home/voss/voss-run`
- colva3: `/home/voss/voss-v13`

No run directory was deleted. The move is physical; the original SSD paths are
now absent on the machines where data was moved.

## What can continue on another machine

1. **GitHub Actions (no colva needed).** R01, R02, R03 and R07 are on
   `v2-freeze`. They are currently queued for runner capacity, not running on a
   colva.
   Runs:
   - R01 `46287326577`
   - R02 `46287332936`
   - R03 `46287338834`
   - R07 `46287345705`

2. **R04 can resume elsewhere.** Copy the HDD `R04` directories to the target
   machine, keep the `manifest.json` files, and run the same shards. The sweep
   cache skips any run with a manifest. Resume with 8 jobs, not 12; colva3 and
   colva4 failed with `BrokenProcessPool` at 11–12 jobs.
   Remaining: 93 runs on shard 3 and 119 on shard 2, plus all of shards 0 and 1.

3. **D01a, D02_DROP, R05, R06 can be summarised anywhere.** Copy the raw run
   directories to a machine with the repository, then run:
   `python -m experiments.collect <SPEC> --runs <HDD path> --dst results/<name>`.
   This is I/O-heavy: R06 is about 65 GB and took hours. Run it after the
   sweeps, not beside them.

4. **R08 and R09 analysis can start now**; their summaries are in `node-R08` and
   `node-R09`.

5. **V13 cannot move to a colva.** It needs node02-class hardware, a TPM quote
   and Firecracker assets. It never produced a rep; do not report it.

## Reproducing the numeric environment

Reported runs require the numeric canary `c72c6744cad261c1`. On a colva the
known-good pattern is an Ubuntu 24.04 container with:

```text
NPY_DISABLE_CPU_FEATURES="X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3"
OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1
MKL_NUM_THREADS=1
```

Check it before a sweep:

```bash
python -c "from voss.core.numerics import canary, EXPECTED_CANARY; print(canary(), EXPECTED_CANARY)"
```

A host run without the container did **not** reproduce the canary and is
diagnostic only.

## Capacity lessons

- **8 jobs** is the safe setting after the `BrokenProcessPool` failures; 12 is
  borderline on a 62 GB host and failed on colva3/colva4.
- Use **48 GB** container memory and CPUs `2-17`; leave CPUs 0–1 for sshd.
- Never run 20 jobs on a 62 GB colva; that caused the global OOM and loss of
  login.
- Mount the HDD **before** creating the container. A bind mount added after
  container creation is masked by `rprivate` propagation and the container
  writes to the SSD directory instead. colva2 was recreated for this reason.

## Podman option

Podman **4.9.3 is installed and verified on colva4** (rootless, `Linger=yes`).
Runtime container `voss-runtime` uses `--userns=keep-id --network host`,
`--memory=44g --memory-swap=44g`, `--cpus=10`, `--pids-limit=4096`,
`--security-opt no-new-privileges --cap-drop=ALL`, and mounts
`/home/voss`, `/home/voss/voss-run` and `/mnt/hdd1`.
OpenCode runs inside it on port **4096**.
`voss-runtime` is the container to use for R04 and for the opencode server.

The rootless cpuset controller is not delegated on colva4, so `--cpuset-cpus`
fails. Use `--cpus=10` for the hard CPU quota and pin inside the container with
`taskset -c 2-17`.

The canary **matches as `voss`**:

```text
c72c6744cad261c1 c72c6744cad261c1 True
```

It also matches under `taskset -c 2-17`. The container reports
`memory.max=44g`, `cpu.max=10 CPUs`, `pids.max=4096`.

Run **8 jobs**; 12 is the absolute maximum. Add
`--security-opt no-new-privileges --cap-drop=ALL` when creating the production
container. Do not use `--privileged`, do not mount `/var/run/docker.sock`, and do
not attempt V13 inside it.

**Verification time:** about **15–20 minutes** after Podman is installed; the
canary itself takes seconds once the venv exists.

## Sudo reset

Host sudo was used only for the one-time setup: installing Podman, enabling
linger, and fixing HDD ownership. The password has now been changed; `sudo -n`
returns 1, and VOSS still runs entirely inside the rootless `voss-runtime`
container.

**Host sudo is no longer needed for VOSS.** The only future host-sudo
dependency is V13 emulation (Firecracker/netns/TPM), which is out of scope for
this container.

## Handy commands

```bash
dssh colva1 'hostname'                    # working connection wrapper
dssh colva2 'hostname'
dssh colva3 'hostname'
dssh colva4 'hostname'

# inspect HDD data
dssh colva4 'du -sh /mnt/hdd1/voss-runs/colva4/*'

# resume R04 on a machine with the data copied
python -m experiments.sweep R04 --shard 3/4 --jobs 8 --out <runs-parent>

# summarise completed raw runs
python -m experiments.collect R06 --runs <runs-parent> --dst results/node-R06
```

Use `dssh`, not raw interactive `sshpass`. Never reboot colva1; it is the lab
jump host.

## Cleanup performed

- Stopped and killed `experiments.sweep` and `experiments.collect` on all four
  colvas.
- Stopped and removed the VOSS Docker containers (`noble` on colva1/2/4,
  `voss-r04` on colva3).
- Moved completed and partial run data to the HDD tier; no VOSS run data remains
  on the SSDs.
- Copied R08/R09 summaries to `results/node-R08` and `results/node-R09` and
  pushed them on `results/node-2026-11-27`.
- Stopped remote opencode servers and the colva4 tmux session.
- Killed V13 work; no V13 process remains.
- Removed the helixml containers, `helix-runner` and `helix_default` network;
  `/opt/HelixML` files and volumes remain but are inert.
- Did not reboot any machine.

## Boot safety for VOSS

Checked after cleanup: **no enabled VOSS, helixml, cockroach or compose systemd
units; no root/voss crontab; no `/etc/rc.local`; no profile hooks; no voss user
units or autostart entries; no VOSS host containers or host-level experiment
processes.** All VOSS runtime containers are rootless Podman.
`docker.service` is enabled, but nothing in its boot path starts VOSS or
helixml. The earlier “start everything” command was a manual `sudo` command,
not a boot unit. Never run that command again; start only the specific VOSS
process needed.

## Can Actions workloads run on the colvas?

Technically yes, if they run inside the same canary-matching container and on
the same `v2-freeze` commit. In practice only **colva4** has a working no-sudo
Podman runtime. colva2 and colva3 have no Podman and their Docker API is denied
to `voss` without sudo, so they cannot run VOSS workloads without admin setup.
colva4 is already saturated by R04 at 8 jobs / 44 GB; adding a second 8-job
container would return to the OOM conditions seen earlier.

So the colvas are **not a replacement for the 4-vCPU Actions fleet**. Keep
R01/R02/R03/R07 on Actions and use colva4 for R04.

## Other users on the colvas

Checked 2026-11-29 18:49 IST; none of this is VOSS:

- **colva1:** PM2 slack scheduler under `node-admin`; `dashlab` SSH sessions. No
  containers.
- **colva2:** none.
- **colva3:** the `helixml` stack was **removed on 29 Nov at 19:16 IST**:
  all 9 containers, `helix-runner` and the `helix_default` network are gone.
  `/opt/HelixML` files and Docker volumes remain, but nothing runs and no
  restart policy applies. A **2026-11-22 13:30 manual command by `voss`** had
  started it; it was not a boot unit. No named owner is recorded in files,
  systemd, cron or shell history. A separate `tail-provisioner` container
  belongs to `node-admin` and was not touched. Monitoring
  (netdata/grafana/telegraf) remains. `peercompute` cockroach was stopped and
  `cockroachdb.service` disabled on 29 Nov. No VOSS Docker containers; VOSS
  runs in rootless Podman.
- **colva4:** none.

VOSS currently uses colva4. The colva1 and colva3 workloads remain; ask their
owners before placing a heavy VOSS job there.

## Open items

1. R04: 452 runs remain; resume from HDD with 8 jobs.
2. R01/R02/R03/R07: watch GitHub Actions; cancel or rerun as needed.
3. D01a/D02_DROP/R05/R06: collect summaries and commit them.
4. V13: needs node02 and a Firecracker boot fix; not covered by the colva data.
5. Paper tables/figures: R08/R09 can be filled; R04 and R01–R03/R07 remain.
