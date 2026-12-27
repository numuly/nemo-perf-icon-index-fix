# Perf notes (Nemo 6.8.7, Linux Mint 27, x86_64)

## Workload
- Open a directory containing 10,000 (or 100,000) empty files in icon view.
- `perf record -F 997 -p <nemo pid> ...` while triggering the open.
- Before = stock `6.8.7+mint27` process. After = same source + this patch.

## Before (10k, flat)
- `g_list_index` (libglib) 4.78% self, #1.
- Callgraph: `nemo_icon_container_accessible_icon_added_cb -> g_list_index` 28.29% cumulative;
  `nemo_icon_view_container_finish_adding_new_icons` 36.08% cumulative.

## After (10k / 100k, flat)
- `g_list_index` absent from 10k top report; 0.00% in 100k report.

## Patch rationale
`NemoIconContainer` keeps icons in a GList (`details->icons`). During bulk add,
`nemo_icon_view_container_finish_adding_new_icons()` emits `icon_added` per icon;
the accessible callback computed the child index with `g_list_index()` (O(n) per icon,
O(n^2) per batch).

The patch builds a temporary `icon -> index+1` map for the *current batch only* (O(B))
using the existing batch order: after `new_icons` is reversed, the icon at position `i`
has list index `B-1-i` in `details->icons` (new icons occupy the head in reverse order;
sorting happens later in `redo_layout_internal()`). The `icon_added` callback does an
O(1) lookup and falls back to `g_list_index()` when no batch map is active or an icon
is missing.

The `icon_removed` callback keeps the original `g_list_index()` because removal happens
after the icon is detached from `details->icons` (batch map may be stale), and removal
was not the profiled hotspot.

## Evidence version attribution
- Controlled multi-run A/B wall-clock + perf-stat numbers in `AB-RESULTS.md` were measured on the earlier full-index prototype (O(N) map per batch).
- The frozen batch-only Scheme A in this patch has: successful compile/install, 100k sanity (`5.946s / 309ms`), 10k callback-level `g_list_index` assertion, 100k O(B) assertion, batch-distribution log, and stock-vs-patched ATK A/B equivalence (`ACCESSIBILITY-TESTS.md`). Its own full multi-run A/B was not repeated.

## Not measured / risk
- Accessibility A/B equivalence and 1k child/index checks passed (`ACCESSIBILITY-TESTS.md`); live Orca keyboard-navigation speech was not automated (Wayland lacks input injection here). Pre-existing upstream AT-SPI cache quirks are documented there.
- No cold/hot cache split and no non-empty-files/thumbnails/list-view/network workloads.
- `nemo-desktop` must be restarted to load the new library.
- Debug O(B) assertion checks batch-order/index invariant in `finish_adding_new_icons()` when assertions are enabled (including `hash_table_size == batch_size`). 100k run with this assertion enabled passed (no abort, load completed).
- 100k debug run (temp instrumentation, not committed): batches observed (size/icons): 0/0, 0/0, 2700/2700, 3800/6500, 11500/18000, 16900/34900, 19800/54700, 19400/74100, 19300/93400, 6600/100000, 0/100000. 10k run with callback-side `g_assert_cmpint(index==g_list_index(...))` passed (batches 0,0,3600,3600,2800,0).
