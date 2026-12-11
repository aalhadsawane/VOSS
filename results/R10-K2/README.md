# R10 K=2 scarcity cell (diagnostic)

80 runs: 500 workers, 28 h horizon with 4 h warm-up, held-out split, seeds 1-10,
K=2, load `rate_mult=6.3`, deadline multiple 2.0, `mem_frac=0.4`,
`cpu_frac=0.75`, VOSS planning all 500 workers.

**This cell is post-hoc and is not a paper result.** It was chosen after R02
showed VOSS losing at K=8, so it cannot support H1/H2 under guardrails 28 and
31. The data are committed for diagnosis only.

Deadlines met, means over ten seeds:

| System | Deadlines met |
|---|---:|
| VOSS | 12.9% |
| Provisioned keys | 12.3% |
| Hybrid histogram | 11.5% |
| On demand | 11.4% |
| Fixed keep-alive | 11.2% |
| Greedy-dual | 9.8% |
| KPA | 8.8% |
| Eviction-aware | 7.7% |

VOSS is first, but the absolute level is low: the cell is heavily over-subscribed.
