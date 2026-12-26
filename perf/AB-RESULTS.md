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

## What is solid vs not

Solid:
- Perf shows `g_list_index` went from 4.78% (10k before, flat) / 28.29% callchain hotspot to 0.00% (100k after). This confirms the O(n^2) lookup is removed.
- Patched 100k first-render/load is consistently low in most runs (6.0–6.1s / ~310ms in 4/5 runs).

Not solid:
- Original 100k wall-clock is highly variable across batches (11s to 55s). The earlier 88% delta is **not a reliable claim**.
- No cold/hot cache split, no CPU task-clock, no RSS, no 5-run median under controlled conditions.
- Only empty files, local icon view. No thumbnails/list view/network/desktop.

## Caveats
- ATK behavior not manually verified (Orca/Accerciser).
- Original/patched swapped by restoring backup / reinstalling build on /usr.
- Benchmark did not isolate filesystem cache, GVfs metadata, or other desktop activity.
