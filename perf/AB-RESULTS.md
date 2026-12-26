# A/B results (NEMO_BENCHMARK_LOADING=1)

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

Difference: within noise (~3% load median, first render essentially same).

## 100k empty files (icon view), 2 runs each

| Version | Run 1 | Run 2 | Median load | Median first render |
| --- | ---: | ---: | ---: | ---: |
| Original | 50.856s / 2777ms | 55.518s / 2702ms | 53.187s | 2740ms |
| Patched  | 6.080s / 322ms | 6.112s / 297ms  | 6.096s  | 310ms  |

Observed delta (this workload only): load median 53.187s -> 6.096s (-88.5%), first render 2740ms -> 310ms (-88.7%).

## Caveats
- Only 2 runs for 100k (large gap, but not a 5-run median).
- No cold/hot cache split; no CPU task-clock / RSS measurement.
- Empty files, local filesystem, icon view only. Not representative of thumbnails/network/list-view.
- ATK behavior not manually verified (Orca/Accerciser).
- Original/patched swapped by restoring backup / reinstalling build on /usr.
