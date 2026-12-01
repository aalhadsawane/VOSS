# Roadmap

v1 phases P0-P11 are complete and archived (`main` commit `b0f2fb24`). v2 follows `docs/REVISION_PLAN.md`, phases V0-V15,
in the order of its §5 dependency graph, on branch `revision-v2`.

## Parked (not in v2; add ideas here, AGENTS.md rule 12)

- Late-launch (DRTM) hypervisor under the owner's operating system, so owners can keep using their machine.
- Regional scheduler shards on provider hardware, beyond the measured limit of one scheduler (V10).
- Confidential-VM worker classes (AMD SEV-SNP, Intel TDX).
- Payment of owners and the incentive attacks it brings.
- A transparency log for receipts.
- Raspberry Pi calibration and a new ARM/aarch64 machine class (prompt: `docs/handoff/rpi-calibration-prompt.md`); functions stay SeBS.
- Per-class calibration values and a fleet mix with at least two hosts per class, AMD Ryzen/EPYC, ARM server and low-power x86 classes.
- Replace the BOINC survey weights with a serverless-owner survey and measure per-owner network profiles.
- A synthetic R02 sanity run under stated assumptions; diagnostic only, never reported as a measured result.
