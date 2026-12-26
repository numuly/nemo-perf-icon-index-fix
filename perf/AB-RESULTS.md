# A/B results (NEMO_BENCHMARK_LOADING=1)

Date: 2026-12-27 (stable machine, no background load)
Machine: Linux Mint 27, Nemo 6.8.7+mint27, x86_64, Cinnamon/X11 session
Method: for each run quit nemo, start fresh `nemo <dir>` with `NEMO_BENCHMARK_LOADING=1`, record the
`Folder load time ... First render ...` line and `VmHWM` from `/proc/<nemo-pid>/status` after load.
Original/patched alternated per run (swap on /usr via backup tar / `ninja install`, then fresh process).
Workload: local tmpfs/ext4 dir with N empty files (`f_0`..), icon view, no thumbnails.

"Original" = stock 6.8.7+mint27 files restored from backup. "Patched" = this commit.

## Summary (median of 5 runs each)

| Files | Original load | Patched load | Load delta | Original first render | Patched first render | Original VmHWM | Patched VmHWM |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1,000 | 0.230s | 0.240s | ~noise | 219ms | 226ms | 112.7 MB | 112.9 MB |
| 5,000 | 0.481s | 0.466s | -3.1% | 310ms | 316ms | 132.5 MB | 132.6 MB |
| 10,000 | 0.755s | 0.737s | -2.4% | 299ms | 305ms | 156.8 MB | 157.0 MB |
| 50,000 | 4.330s | 2.801s | -35.3% | 321ms | 312ms | 335.0 MB | 334.6 MB |
| 100,000 | 11.646s | 6.031s | -48.2% | 315ms | 306ms | 557.3 MB | 559.0 MB |

## 100k raw (5 alternating pairs)

| Run | Original load / first render / VmHWM | Patched load / first render / VmHWM |
| ---: | --- | --- |
| 1 | 11.646s / 321ms / 557268 kB | 6.041s / 304ms / 558972 kB |
| 2 | 11.942s / 248ms / 557628 kB | 6.031s / 341ms / 559448 kB |
| 3 | 12.193s / 240ms / 557908 kB | 6.071s / 306ms / 558776 kB |
| 4 | 11.627s / 318ms / 558216 kB | 5.970s / 319ms / 559412 kB |
| 5 | 11.531s / 315ms / 557180 kB | 6.008s / 305ms / 558900 kB |

## 50k raw

| Run | Original | Patched |
| ---: | --- | --- |
| 1 | 5.448s / 321ms / 337568 kB | 2.769s / 305ms / 334796 kB |
| 2 | 4.252s / 341ms / 332432 kB | 2.795s / 329ms / 334392 kB |
| 3 | 4.309s / 318ms / 335056 kB | 2.837s / 321ms / 335056 kB |
| 4 | 4.350s / 330ms / 332528 kB | 2.826s / 312ms / 334592 kB |
| 5 | 4.330s / 308ms / 334912 kB | 2.801s / 298ms / 334380 kB |

## 10k raw

| Run | Original | Patched |
| ---: | --- | --- |
| 1 | 0.739s / 234ms / 156600 kB | 0.743s / 315ms / 157068 kB |
| 2 | 0.753s / 299ms / 156476 kB | 0.737s / 295ms / 156992 kB |
| 3 | 0.778s / 318ms / 156916 kB | 0.719s / 305ms / 157444 kB |
| 4 | 0.770s / 311ms / 156756 kB | 0.718s / 300ms / 157540 kB |
| 5 | 0.755s / 299ms / 156976 kB | 0.748s / 309ms / 156552 kB |

## 5k raw

| Run | Original | Patched |
| ---: | --- | --- |
| 1 | 0.483s / 311ms / 132760 kB | 0.490s / 333ms / 132600 kB |
| 2 | 0.467s / 296ms / 132488 kB | 0.465s / 310ms / 132840 kB |
| 3 | 0.487s / 317ms / 132400 kB | 0.483s / 332ms / 132620 kB |
| 4 | 0.481s / 310ms / 132508 kB | 0.448s / 296ms / 132804 kB |
| 5 | 0.464s / 296ms / 132020 kB | 0.466s / 316ms / 132412 kB |

## 1k raw

| Run | Original | Patched |
| ---: | --- | --- |
| 1 | 0.167s / 150ms / 112064 kB | 0.240s / 226ms / 112652 kB |
| 2 | 0.247s / 236ms / 112892 kB | 0.229s / 218ms / 112664 kB |
| 3 | 0.230s / 219ms / 113236 kB | 0.220s / 208ms / 113112 kB |
| 4 | 0.225s / 212ms / 112652 kB | 0.285s / 274ms / 113000 kB |
| 5 | 0.238s / 224ms / 112440 kB | 0.249s / 238ms / 112876 kB |

## Interpretation

Solid:
- Perf evidence: `g_list_index` was 4.78% self (10k before, flat) and 28.29% in the
  `nemo_icon_container_accessible_icon_added_cb -> g_list_index` callchain; after patch it is 0.00% in 100k profile.
- Controlled 100k/50k wall-clock runs (stable machine, alternating original/patched, fresh process per run) show clear load-time reduction with unchanged RSS and unchanged first-render.

Not claimed:
- No cold-cache / reboot-controlled disk cache comparison.
- No CPU task-clock/RSS time-series beyond VmHWM snapshot.
- Only empty files, local icon view. No thumbnails, list view, network FS, search, or desktop icon workloads.
- ATK/Orca/Accerciser behavior not manually verified.

Notes:
- Earlier same-day measurements were noisy (original 100k ranged 11s–55s across batches) due to uncontrolled machine state; those are superseded by this controlled run.
- A bad 10k batch (wrong dir, opened /home/mint) was discarded.
