# R10 K=4 scarcity cell (diagnostic)

80 runs: 8 systems × 10 seeds. 500 workers, 28 h horizon with 4 h warm-up,
held-out split, measured fleet, K=4, load `rate_mult=6.3`, deadline multiple
2.0, `mem_frac=0.4`, `cpu_frac=0.75`, VOSS planning all 500 workers.

**This cell is post-hoc and is not a paper result.** It was chosen after R02
showed VOSS losing at K=8, so it cannot support H1/H2 under guardrails 28 and
31. The data are committed for diagnosis only.

Deadlines met, means over ten seeds:

| System | Deadlines met |
|---|---:|
| Hybrid histogram | **22.1%** |
| VOSS | 21.1% |
| Greedy-dual | 21.1% |
| Fixed keep-alive | 20.8% |
| Provisioned keys | 19.7% |
| On demand | 18.4% |
| Eviction-aware | 16.6% |
| KPA | 15.9% |

VOSS is second, 1.0 point behind the hybrid histogram.
