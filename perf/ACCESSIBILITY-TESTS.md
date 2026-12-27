# Accessibility regression: ATK / Accerciser / Orca

Date: 2026-12-27. System: Linux Mint 27 / Cinnamon Wayland, Nemo 6.8.7+mint27.
Tools: `python3-pyatspi 2.58.1-1`, `accerciser 3.48.0-1`, `orca 50.3-0ubuntu0.1`.

## Method: stock vs patched A/B equivalence

The exact same AT-SPI regression script (`perf/a11y_ab.py`) was run twice against
identical input directories: once on stock Nemo 6.8.7 built from official
`linuxmint/nemo` commit `4aea5878`, once on the patched build (Scheme A, batch
index map) restored into `/usr/bin`. Both runs listened to
`object:children-changed` and captured the full `图标视图` (icon container)
accessible child list plus `getIndexInParent()` after every operation:

1. initial load (23 files),
2. single file create,
3. single file delete,
4. burst create (5 files),
5. mixed burst delete/create,
6. reload (`重新加载(R)` AT-SPI action),
7. sort by type / sort by name,
8. navigate to parent directory and back.

Raw captures: `perf/a11y-stock.json`, `perf/a11y-patched.json`.

| Step | Icon/file `children-changed` events | Child snapshot | Match |
| --- | ---: | ---: | --- |
| initial | 0 | 23 | yes |
| single_add | 1 | 24 | yes |
| single_del | 0 | 23 | yes |
| burst_add | 5 | 28 | yes |
| burst_mixed | 3 | 28 | yes |
| reload | 28 | 28 | yes |
| sort_type | 0 | 28 | yes |
| sort_name | 0 | 28 | yes |
| nav_parent | 49 | – | yes |
| nav_return | 28 | 28 | yes |

**10/10 identical** between stock and patched: no added, missing or reordered
ATK add/remove events and no difference in the accessible child snapshots.

## Large directory ATK check (patched build)

`/tmp/opencode/a11y-1k` with 1,000 files: `图标视图` (`layered pane`)
reported `childCount = 1000`, 1000 unique `icon` child names
(`big_0001.txt` … `big_1000.txt`), `getIndexInParent() == i` for all 1000
children (0 mismatches). Screenshot: `perf/screenshots/nemo-patched-20-icons.png`
(small dir visual check).

## Accerciser

`accerciser 3.48.0` launched against the patched Nemo on the 1,000-file
directory; Nemo's accessible tree was expanded to the icon container
`layered pane` with 1000 children. Screenshots:
`perf/screenshots/accerciser-nemo-tree.png`.

## Orca

`orca 50.3` ran with `--debug-file` (`perf/orca-debug.log`) against the
patched Nemo: started cleanly, registered on the AT-SPI bus, saw Nemo's
`a11y-1k` frame and desktop icons, no tracebacks/critical failures.
Speech output was observed on startup ("Screen reader on.") and for the
focused Accerciser window; the log has the usual startup transient
`AXObject: Exception in get_name: object no longer exists` for dead objects.

**Not automated:** live Orca keyboard-navigation speech on Nemo icons. This
Wayland (Muffin) session exposes neither the virtual-keyboard protocol
(`wtype`: "Compositor does not support the virtual keyboard protocol") nor a
working `ydotoold` (crashes with stack smashing), so real focus/keyboard input
could not be injected. The AT-SPI data Orca consumes was verified directly
above; a human press of arrow keys with Orca running is still worthwhile if
strict screen-reader sign-off is required.

## Pre-existing upstream quirks (reproduced identically on stock)

Observed on **both** stock and patched Nemo, so not regressions from this
patch:

- After a single add, AT-SPI's cached child list can show the newly added
  icon twice (at index 0 and at the tail) with one stale entry whose name
  lookup raises `atspi_error: The application no longer exists`; the emitted
  `children-changed::add` itself carries the correct index (`0`).
- Single delete emitted no `children-changed::remove` on either build.
- Accessible child order reflects `details->icons` / AT-SPI cache at event
  time, not necessarily the visual sorted order; `ref_child(i)` uses
  `g_list_nth_data(details->icons, i)`.

## Additional correctness evidence (from earlier runs)

- 10k debug build with callback-side
  `g_assert_cmpint(index == g_list_index(details->icons, icon))`: passed.
- 100k debug build with O(B) assertion (`g_hash_table_size(map) == batch_size`
  and head-of-list order/index equality): passed, load completed.
- 100k batch distribution: 8 non-empty batches (2700, 3800, 11500, 16900,
  19800, 19400, 19300, 6600), confirming multi-batch O(B) map construction.

## Conclusion

No accessibility regression was detected: ATK event streams and child
snapshots are equivalent to stock 6.8.7 across add/remove/burst/reload/sort/
navigation, and large-directory child counts and indices are consistent.
Remaining human-only item: Orca keyboard navigation speech (blocked by
Wayland input injection in this environment).
