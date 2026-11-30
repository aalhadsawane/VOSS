# Install Podman on colva2 and colva3

Run these from a machine with `dssh`. No IP addresses or passwords are stored
here. The commands need host sudo; the VOSS runtime itself does not.

Podman is already installed on **colva4**. colva2 runs Ubuntu 22.04 (Podman
3.4) and colva3 runs Ubuntu 24.04 (Podman 4.9). The user IDs differ: `voss` is
**1015 on colva2** and **1014 on colva3**; verify with `id -u voss` if the
accounts change.

## 1. Install packages and enable linger

```bash
dssh colva2 'sudo apt-get update && sudo apt-get install -y podman uidmap slirp4netns crun conmon fuse-overlayfs && sudo loginctl enable-linger voss'
dssh colva3 'sudo apt-get update && sudo apt-get install -y podman uidmap slirp4netns crun conmon fuse-overlayfs && sudo loginctl enable-linger voss'
```

## 1a. Delegate the CPU cgroup and enable linger

Podman 3.4 on colva2 and colva3 fails with
`the requested cgroup controller cpu is not available` because the default
`user@.service` delegates only `pids memory`. Add `cpu` and enable linger:

```bash
dssh colva2 'sudo mkdir -p /etc/systemd/system/user@.service.d && printf "[Service]\nDelegate=pids memory cpu\n" | sudo tee /etc/systemd/system/user@.service.d/delegate.conf && sudo systemctl daemon-reload && sudo loginctl enable-linger voss'
dssh colva3 'sudo mkdir -p /etc/systemd/system/user@.service.d && printf "[Service]\nDelegate=pids memory cpu\n" | sudo tee /etc/systemd/system/user@.service.d/delegate.conf && sudo systemctl daemon-reload && sudo loginctl enable-linger voss'
```

Verify the user slice now advertises `cpu`:

```bash
dssh colva2 'cat /sys/fs/cgroup/user.slice/user-1015.slice/cgroup.controllers'
dssh colva3 'cat /sys/fs/cgroup/user.slice/user-1014.slice/cgroup.controllers'
```

If `cpu` is still absent, the existing user manager was started with the old
delegation. Log out and back in, or restart the user manager when no VOSS
process is running:

```bash
sudo systemctl restart user@1015.service   # colva2
sudo systemctl restart user@1014.service   # colva3
```

This kills that user's processes and sessions; it does **not** reboot the host.

## 2. Verify rootless Podman

```bash
dssh colva2 'podman --version && podman info >/dev/null && loginctl show-user voss -p Linger'
dssh colva3 'podman --version && podman info >/dev/null && loginctl show-user voss -p Linger'
```

Expect `Linger=yes`. The rootless cgroup **cpuset** controller may be
unavailable; that is expected. Use `--cpus` for the hard quota and `taskset`
inside the container for pinning.

## 3. Fix HDD ownership for VOSS data

```bash
dssh colva2 'sudo install -d -o voss -g voss /mnt/hdd2/voss-runs/colva2'
dssh colva3 'sudo chown -R voss:voss /mnt/hdd2/voss-runs/colva3'
```

## 4. Create the runtime container

```bash
dssh colva2 'podman rm -f voss-runtime >/dev/null 2>&1 || true; podman run -d --name voss-runtime --userns=keep-id --network host --memory=44g --memory-swap=44g --cpus=10 --pids-limit=4096 --security-opt no-new-privileges --cap-drop=ALL -v /home/voss:/home/voss -v /mnt/hdd2:/mnt/hdd2 -w /home/voss/voss-run ubuntu:24.04 sleep infinity'
dssh colva3 'podman rm -f voss-runtime >/dev/null 2>&1 || true; podman run -d --name voss-runtime --userns=keep-id --network host --memory=44g --memory-swap=44g --cpus=10 --pids-limit=4096 --security-opt no-new-privileges --cap-drop=ALL -v /home/voss:/home/voss -v /mnt/hdd2:/mnt/hdd2 -w /home/voss/voss-v13 ubuntu:24.04 sleep infinity'
```

## 5. Install uv and the frozen environment inside each container

```bash
dssh colva2 'podman exec --user root voss-runtime bash -lc "apt-get update -qq && apt-get install -y -qq ca-certificates curl git && curl -LsSf https://astral.sh/uv/install.sh | sh && cd /home/voss/voss-run && UV_PROJECT_ENVIRONMENT=/home/voss/voss-run/.venv-podman /root/.local/bin/uv sync --frozen"'
dssh colva3 'podman exec --user root voss-runtime bash -lc "apt-get update -qq && apt-get install -y -qq ca-certificates curl git && curl -LsSf https://astral.sh/uv/install.sh | sh && cd /home/voss/voss-v13 && UV_PROJECT_ENVIRONMENT=/home/voss/voss-v13/.venv-podman /root/.local/bin/uv sync --frozen"'
```

Then give the environment back to `voss`:

```bash
dssh colva2 'podman exec --user root voss-runtime chown -R 1015:1015 /home/voss/voss-run/.venv-podman'
dssh colva3 'podman exec --user root voss-runtime chown -R 1014:1014 /home/voss/voss-v13/.venv-podman'
```

## 6. Check the numeric canary

```bash
dssh colva2 'podman exec -e NPY_DISABLE_CPU_FEATURES="X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3" -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e MKL_NUM_THREADS=1 voss-runtime /home/voss/voss-run/.venv-podman/bin/python -c "from voss.core.numerics import canary, EXPECTED_CANARY; print(canary(), EXPECTED_CANARY, canary()==EXPECTED_CANARY)"'
dssh colva3 'podman exec -e NPY_DISABLE_CPU_FEATURES="X86_V4 X86_V3 AVX512_ICL AVX512_SPR AVX2 FMA3" -e OMP_NUM_THREADS=1 -e OPENBLAS_NUM_THREADS=1 -e MKL_NUM_THREADS=1 voss-runtime /home/voss/voss-v13/.venv-podman/bin/python -c "from voss.core.numerics import canary, EXPECTED_CANARY; print(canary(), EXPECTED_CANARY, canary()==EXPECTED_CANARY)"'
```

Both must print:

```text
c72c6744cad261c1 c72c6744cad261c1 True
```

If either differs, stop. Do not start a reported run.

## 6a. colva1

colva1 is an admin node; its workloads are light. Install Podman and delegate
the CPU cgroup the same way, using UID **1008**:

```bash
dssh colva1 'sudo apt-get update && sudo apt-get install -y podman uidmap slirp4netns crun conmon fuse-overlayfs && sudo mkdir -p /etc/systemd/system/user@1008.service.d && printf "[Service]\nDelegate=pids memory cpu\n" | sudo tee /etc/systemd/system/user@1008.service.d/delegate.conf && sudo systemctl daemon-reload && sudo loginctl enable-linger voss'
dssh colva1 'sudo chown -R voss:voss /mnt/hdd2/voss-runs/colva1'
dssh colva1 'podman rm -f voss-runtime >/dev/null 2>&1 || true; podman run -d --name voss-runtime --userns=keep-id --network host --memory=44g --memory-swap=44g --cpus=10 --pids-limit=4096 --security-opt no-new-privileges --cap-drop=ALL -v /home/voss:/home/voss -v /mnt/hdd2:/mnt/hdd2 -w /home/voss/voss-run ubuntu:24.04 sleep infinity'
dssh colva1 'podman exec --user root voss-runtime bash -lc "apt-get update -qq && apt-get install -y -qq ca-certificates curl git && curl -LsSf https://astral.sh/uv/install.sh | sh && cd /home/voss/voss-run && UV_PROJECT_ENVIRONMENT=/home/voss/voss-run/.venv-podman /root/.local/bin/uv sync --frozen"'
dssh colva1 'podman exec --user root voss-runtime chown -R 1008:1008 /home/voss/voss-run/.venv-podman'
```

## 7. Start R04

After the canary passes:

- **colva2:** start R04 shard 0 or 1, 8 jobs.
- **colva3:** start R04 shard 3, 8 jobs, using the archived data under
  `/mnt/hdd2/voss-runs/colva3/R04`.
- **colva4:** keeps shard 2; do not add a second container there.

Use `taskset -c 2-17`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1` and
`MKL_NUM_THREADS=1` inside the container.

## What to tell the colva1 admin

- **No reboot.** colva1 is the lab jump host.
- **`systemctl daemon-reload`** reloads unit metadata. It does not restart
  admin services and causes no downtime.
- The delegation drop-in is for **`user@1008.service` only** (voss), not the
  shared `user@.service` template. Other users' managers are unaffected.
- `loginctl enable-linger voss` affects voss only.
- The Podman package install adds packages; it does not restart Docker or
  system services.
- VOSS will run **one rootless container**, 8 jobs, **44 GB memory cap**,
  **10 CPUs**, pinned to `taskset -c 2-17`; cores 0–1 stay free.
- The container is **not auto-started**, has **no privileged mode**, and does
  not mount the Docker socket.
- `chown -R voss:voss /mnt/hdd2/voss-runs/colva1` changes only the VOSS data
  directory.
- If they prefer, they can apply the drop-in themselves; no admin service needs
  to be stopped.
