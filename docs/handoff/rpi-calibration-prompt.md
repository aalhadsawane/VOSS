# Raspberry Pi calibration: prompt for a fresh agent

Use this as the first message in a new session. The agent must read the repository before doing anything.

## Goal

Measure a Raspberry Pi as a new VOSS machine class so later experiments can include a genuinely different
architecture, memory size and storage class. The functions must be the SeBS functions already used by the
calibration harness. Do not substitute synthetic functions.

This is a **measured calibration**, not a synthetic sensitivity run. Every value that ends up in a bundle must
come from the Raspberry Pi. Missing stays missing.

## Prompt to paste

```text
You are starting a fresh VOSS calibration session for a Raspberry Pi. You have no memory of earlier sessions.

Repository: https://github.com/aalhadsawane/VOSS
Base branch: revision-v2
Create branch: calib/rpi-<short-hardware-slug>
Never push to main. Never force-push.

Read, in this order:
1. AGENTS.md
2. docs/REVISION_PLAN.md §1 and §V1
3. docs/handoff/CALIBRATION_HANDOFF.md
4. docs/handoff/CALIBRATION_DATA_CONTRACT.md
5. docs/handoff/NODE_PLAN.md
6. tools/calibrate/README.md
7. docs/architecture/10-calibration.md

Hardware gate, before any measurement:
- uname -m must be aarch64.
- systemd-detect-virt must be none.
- /dev/kvm must exist and be usable.
- Record the Raspberry Pi model, RAM, storage, kernel and firmware.
- Check whether a TPM 2.0 device exists. The Pi may have none; say so plainly rather than inventing one.
- Confirm the calibration harness has aarch64 Firecracker assets and an aarch64 guest rootfs.
If KVM, Firecracker assets or the guest image are not available for aarch64, stop and report the blocker. Do not
run an x86_64 guest on the Pi and do not invent measurements.

Ask the human before:
- installing packages;
- any sudo use beyond the documented calibration commands;
- changing kernel parameters, CPU governor, overclocking, or firmware settings;
- any reboot.

Do not run Part C appliance reboots or any BIOS/firmware suite without explicit approval in this session.
Do not change voss/, the scheduler, experiment specs or paper text.

Calibration:
- Use the existing tools/calibrate harness. Run `uv run python -m tools.calibrate.run --list` first.
- Label the node with a neutral name such as `nodeXX-rpi5-8g-...`; never put a real hostname, serial, MAC or IP
  in the repository. Hash identifiers to the first 10 hex digits of SHA-256.
- Run `bash tools/calibrate/node_run.sh spec <label> ...` and `caps`.
- Run the `disk`, `tpm` (only if a TPM exists), `attest_local`, `tls`, `keys`, `fc_boot`, `fc_snapshot`,
  `fc_dispatch`, `sebs`, `fn_inputs` and `fc_touched` suites.
- The `sebs` suite must use the repository's SeBS functions, at all input sizes it defines, including the
  co-run levels. Do not replace them with ad-hoc benchmarks.
- If a suite cannot run on aarch64, record the exact failure and skip it. Do not estimate the value.
- Ingest with `tools.calibrate.ingest`, then run `tools.calibrate.check_bundle`.
- A missing TPM is reported as missing. Do not use `--shared-from` unless the human explicitly approves it.

Deliverables:
- calibration/specs/<label>/spec.yaml and class.yaml;
- configs/calibration/measured/<bundle>/ with hardware, functions, fits, distributions and meta;
- docs/validation/<label>.md with the hardware table, per-step medians and percentiles, SeBS function table,
  co-run table, TPM status, every skip and every failure;
- a PR into revision-v2 titled `Calibration: <label>`. Do not merge it.

Report at the end:
- what was measured;
- what could not be measured and why;
- whether the bundle passes check_bundle;
- the exact commit and PR;
- any harness bug, fixed only in a small separate commit with a test.
```

## Why this order

- `caps` decides whether the Pi can run Firecracker at all.
- `sebs` is the only source of function run times; the paper must not use placeholder values.
- A missing TPM is a real machine-class fact, not a value to fill in.
- The Pi is valuable because it differs in architecture, core count, memory and storage. It is not valuable if
  the harness silently substitutes x86 assets.

## Long-term calibration todos

Add these to `docs/ROADMAP.md` under **Parked**; they are not part of the current freeze:

- Measure at least two hosts per class, so within-class variance is visible.
- Add AMD Ryzen/EPYC, ARM server and low-power x86 classes.
- Add at least two storage tiers per class and per-owner network profiles.
- Replace the BOINC survey weights with a serverless-owner survey.
- Add per-class calibration values to the fleet mix instead of one bundle per class.
- Add Raspberry Pi 4/5 and CM4/CM5 as separate classes if their measured profiles differ.

## Synthetic R02 sanity check: rules

A synthetic sanity run is allowed only as a **diagnostic**. It must never be committed to `results/`, cited in
the paper, or described as a measurement.

- Put it under a name containing `SANITY`, and tag every value `synthetic`.
- Keep the published baseline parameters; do not weaken a baseline to make VOSS look better.
- Do not reuse held-out results after changing the synthetic setup.
- The only claim it can support is: “the scheduler behaves as intended under these stated assumptions.”
- It cannot support H1, H2, or any empirical claim.

### Placeholder values for the synthetic test

These are placeholders, not calibration values:

| Knob | Placeholder | Why |
|---|---|---|
| `scenario.workers` | 200 | quick sanity run |
| `scenario.load.rate_mult` | 6.3 | high load, capacity binding |
| `scenario.deadline_multiple` | 2.0 | tight deadline, placement matters |
| `voss.keys.max_holders` | 2 and 4 | holder choice matters |
| `scenario.envelope.cpu_frac` | 1.0 | more usable capacity |
| `scenario.envelope.mem_frac` | 0.4 | warm sandboxes cannot all fit |
| synthetic class A | speed 1.0, memory 32 GiB, NVMe, reliability 0.95 | fast, reliable |
| synthetic class B | speed 2.0, memory 16 GiB, SATA, reliability 0.85 | mid |
| synthetic class C | speed 4.0, memory 8 GiB, HDD, reliability 0.70 | slow, fragile |
| class weights | 0.2 / 0.3 / 0.5 | deliberately heterogeneous |
| function multipliers | CPU-heavy 1.0/2.0/4.0; I/O-heavy 1.0/1.5/2.0 | function-specific ranking |

The synthetic classes should have **different per-function rankings**, not one global speed multiplier. If the
same worker is fastest for every function, the baselines can find it with a simple keep-alive and the test says
nothing about VOSS.

A useful sanity result is: **VOSS wins at K=2 or 4, high load, tight deadline and memory pressure**. If it does
not win even there, the mechanism has a problem that calibration cannot fix.
