# A/B results (NEMO_BENCHMARK_LOADING=1) — preliminary

Date: 2026-12-26
Machine: Linux Mint 27, Nemo 6.8.7+mint27, x86_64
Method: quit nemo, start fresh `nemo <dir>` with `NEMO_BENCHMARK_LOADING=1`, record the
`Folder load time ... First render ...` line. Same directory, alternating versions on same machine.
"Original" = stock 6.8.7+mint27 files restored from backup. "Patched" = this commit installed.

## 10k empty files (icon view), 3 runs each

| Version | Run 1 | Run 2 | Run 3 | Median load | Median first render |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 5.836s / 2483ms | 6.220s / 2505ms | 6.598s / 2668ms | 6.220s | 2505ms |
| Patched  | 6.007s / 2519ms | 6.071s / 2447ms | 5.685s / 2565ms | 6.007s | 2519ms |

Difference: within noise.

## 100k empty files (icon view)

### Batch A (earlier, 2 runs each, not controlled)

| Version | Run 1 | Run 2 | Median load | Median first render |
| --- | ---: | ---: | ---: | ---: |
| Original | 50.856s / 2777ms | 55.518s / 2702ms | 53.187s | 2740ms |
| Patched  | 6.080s / 322ms | 6.112s / 297ms  | 6.096s  | 310ms  |

### Batch B (later, 5 runs each, same script; original/patch swapped on disk)

| Version | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Median load | Median first render |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 31.210s / 2118ms | 30.536s / 2349ms | 29.447s / 2303ms | 11.413s / 313ms | 11.949s / 309ms | 29.447s | 2118ms |
| Patched  | 6.058s / 303ms | 6.010s / 310ms | 9.238s / 401ms | 6.037s / 342ms | 16.421s / 803ms | 6.058s | 342ms |

## Current performance findings

The optimization removes repeated linear searches (`g_list_index`) from the icon accessibility notification path.

Profiling before the change identified this path as a significant CPU hotspot during large-directory loading (10k: 4.78% self / 28.29% callchain; callback: `nemo_icon_container_accessible_icon_added_cb -> g_list_index`). After the change, `g_list_index` no longer appeared in the 100k post-patch profile (0.00%).

Initial end-to-end measurements show a substantial difference in some runs, but repeated baseline measurements exhibited significant variance (original 100k ranged 11s–55s across batches). The benchmark environment is not yet sufficiently controlled.

Therefore, the observed wall-clock differences are **preliminary** and are not presented as a confirmed performance improvement.

## Further work
- Control process/cache state during A/B testing (cold/hot split, same background activity).
- Collect CPU time (`perf stat` task-clock/cycles/instructions) and RSS.
- Confirm what `NEMO_BENCHMARK_LOADING` "load complete" / "first render" measure.
- Complete accessibility regression testing with ATK/Orca/Accerciser.
- Repeat controlled benchmarks before making quantitative performance claims.
