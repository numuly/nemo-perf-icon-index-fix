# Accessibility regression checklist (ATK / Nemo icon container)

Patch target: `nemo_icon_container_accessible_icon_added_cb` / `..._icon_removed_cb`
(no `g_list_index` during bulk add; index comes from temporary icon->index map).

| Test | Expected | Result |
| --- | --- | --- |
| Orca reads directory children | Names/count announced correctly | TODO |
| Accerciser enumerates children | Child order/index matches visual order | TODO |
| Bulk add (10k/100k) | One add event per icon, correct indices | TODO |
| Delete icon(s) | `children_changed::remove` index correct after removal | TODO |
| Continuous add/remove | No stale indices, no missing/duplicate children | TODO |
| Sort/refresh after load | Child order matches resorted view | TODO |
| Desktop icons (`nemo-desktop`) | Same behavior after restarting desktop process | TODO |

Notes:
- Run with patched `nemo` and restarted `nemo-desktop` (old process keeps old lib).
- Record Orca/Accerciser versions and distro build when filling results.
