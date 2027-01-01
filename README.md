# nemo-perf-icon-index-fix

Evidence repository for [linuxmint/nemo#3939](https://github.com/linuxmint/nemo/pull/3939): **icon-container: avoid O(n^2) `g_list_index` during bulk icon add**.

This repository is an evidence/package repo, not a Nemo development fork. The actual PR changes only 3 source files; the patch and supporting evidence are kept here for review and reproduction.

> Related: [numuly/nemo-sort-probe](https://github.com/numuly/nemo-sort-probe) is the separate investigation log (Phase 1/2 sort-path probe + Phase 3 verification of the reviewer’s follow-up index-cache patch). The two repos are related to the same PR but record different patches/stages; do not treat them as competing fixes.

## Baseline

- Nemo **6.8.7** (`meson.build` in this snapshot reports `6.8.7`).
- Test environment reported in evidence: Linux Mint 27 / `6.8.7+mint27`, x86_64, Cinnamon/X11, 11th Gen Intel Core i5-1145G7, kernel 7.0.0-56-generic, powersave governor, tmpfs workload (see `perf/AB-RESULTS.md`).
- This branch also contains a full Nemo 6.8.7 source snapshot for reference; the perf patch/evidence is the intended payload.

## The patch

- Patch: [`perf/0001-icon-container-avoid-O-n-2-g_list_index-during-bulk-icon-add.patch`](perf/0001-icon-container-avoid-O-n-2-g_list_index-during-bulk-icon-add.patch)
- Final patch changes (3 files, +64/-1):
  - `libnemo-private/nemo-icon-container.c`
  - `libnemo-private/nemo-icon-private.h`
  - `src/nemo-icon-view-container.c`
- Summary: build a temporary `icon -> index+1` map for the current bulk-add batch (O(B)) and use it in `nemo_icon_container_accessible_icon_added_cb` for an O(1) ATK child-index lookup. Fall back to `g_list_index()` when no batch map is active or an icon is missing. `icon_removed` keeps the original `g_list_index()` lookup.

## Important: prototype benchmark != final patch benchmark

> The multi-run wall-clock / `perf stat` numbers in `perf/AB-RESULTS.md` were measured on an **earlier full-index prototype** (O(N) map rebuilt per batch), **not** the final committed batch-only patch.
>
> The final batch-only patch (the one in `perf/0001-...patch` / PR #3939) has: compile/install, 100k sanity (`5.946s / 309ms` with the O(B) debug assertion enabled), 10k callback-level `g_list_index` assertion, 100k O(B) assertion, batch-distribution log, and stock-vs-patched ATK A/B equivalence. Its own full multi-run A/B was **not** repeated after narrowing the map from full-list to current batch.

Read the performance numbers as evidence that the hotspot was real and that the prototype removed it; do not attribute the full prototype speedup table directly to the final batch-only patch without that caveat.

## Evidence (`perf/`)

| File | What it is |
| --- | --- |
| [`perf/0001-icon-container-avoid-O-n-2-g_list_index-during-bulk-icon-add.patch`](perf/0001-icon-container-avoid-O-n-2-g_list_index-during-bulk-icon-add.patch) | Final patch submitted in PR #3939. |
| [`perf/AB-RESULTS.md`](perf/AB-RESULTS.md) | Controlled A/B data (prototype), raw runs, perf-stat, environment, timing definition, interpretation/caveats. |
| [`perf/NOTES.md`](perf/NOTES.md) | Profiling notes, patch rationale, evidence-version attribution, risks/not measured. |
| [`perf/ACCESSIBILITY-TESTS.md`](perf/ACCESSIBILITY-TESTS.md) | Stock-vs-patched AT-SPI/ATK A/B equivalence report and known pre-existing quirks. |
| [`perf/a11y_ab.py`](perf/a11y_ab.py) | Script used for AT-SPI A/B capture (has environment-specific defaults; adjust before reuse). |
| [`perf/a11y-stock.json`](perf/a11y-stock.json) | Raw AT-SPI capture (stock). |
| [`perf/a11y-patched.json`](perf/a11y-patched.json) | Raw AT-SPI capture (patched). |
| [`perf/bench.sh`](perf/bench.sh) | Simple `NEMO_BENCHMARK_LOADING=1` benchmark helper (environment-specific). |
| [`perf/perf-10k-before.txt`](perf/perf-10k-before.txt) | 10k `perf` flat report before patch. |
| [`perf/perf-10k-after.txt`](perf/perf-10k-after.txt) | 10k `perf` flat report after patch. |
| [`perf/perf-100k-after.txt`](perf/perf-100k-after.txt) | 100k `perf` flat report after patch. |
| [`perf/perf-10k-before-callgraph.txt`](perf/perf-10k-before-callgraph.txt) | 10k callgraph (before). |
| [`perf/perf-100k-after-callgraph-flat.txt`](perf/perf-100k-after-callgraph-flat.txt) | 100k callgraph/flat (after). |
| [`perf/perf-100k-after-callgraph-children.txt`](perf/perf-100k-after-callgraph-children.txt) | 100k callgraph children (after). |
| [`perf/perfstat-50k-summary.txt`](perf/perfstat-50k-summary.txt) | 50k `perf stat` summary (prototype A/B). |
| [`perf/perfstat-100k-v2-summary.txt`](perf/perfstat-100k-v2-summary.txt) | 100k `perf stat` summary (prototype A/B). |
| [`perf/screenshots/accerciser-nemo-tree.png`](perf/screenshots/accerciser-nemo-tree.png) | Accerciser tree screenshot. |
| [`perf/screenshots/nemo-patched-20-icons.png`](perf/screenshots/nemo-patched-20-icons.png) | Patched icon-view screenshot. |
| [`perf/orca-debug.log`](perf/orca-debug.log) | Raw Orca debug log captured during manual accessibility checks. |

## Reproduction notes

The scripts are evidence artifacts, not polished portable tooling. Before running them, review and adjust hardcoded values.

### Performance sanity (`NEMO_BENCHMARK_LOADING=1`)

1. Build/install Nemo from this source snapshot with the patch applied (or apply `perf/0001-...patch` to a matching Nemo 6.8.7 source).
2. Prepare a local test directory (the original measurements used tmpfs with empty files, e.g. 10k/100k).
3. Use Nemo's built-in loading timer (`Folder load time ... First render ...` from `src/nemo-view.c`) with `NEMO_BENCHMARK_LOADING=1`.
4. For CPU profiling, use `perf/bench.sh <nemo-pid> <dir> <out.data> [duration-seconds]` (see script header for the example).

### Accessibility / AT-SPI A/B

`perf/a11y_ab.py` captures AT-SPI tree/event snapshots for stock vs patched builds. It currently contains environment-specific defaults (display/runtime/bus paths, temp workdir, Chinese menu labels). To reuse it:

- set/confirm `DISPLAY`, `XDG_RUNTIME_DIR`, and `DBUS_SESSION_BUS_ADDRESS`;
- adjust `A11YDIR` / test dir / build install paths;
- adjust menu-label text if your locale differs;
- run with `python3 perf/a11y_ab.py --stock ... --patched ...` (see script source for current arguments).

### What was not measured

- No cold/hot cache split; no non-empty-files/thumbnails/list-view/network-share workloads.
- Live Orca keyboard-navigation speech was not automated in the Wayland test session (no virtual keyboard/input injection); AT-SPI equivalence was verified instead.
- The final batch-only patch did not get its own full 5-pair wall-clock/perf-stat rerun (see caveat above).
