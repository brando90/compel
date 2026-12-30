# Checkpoint — Experiment 08 (`compel-exp08-24runs`, COMPLETE 12-29-2026)

**As of:** 12-29-2026 19:35 CST (`17:35 PST`)
**Status:** **COMPLETE** (`24 / 24` runs + `24 / 24` `lm-eval` evaluations finished cleanly `12-28-2026 21:16 PST`, `0` failed cells; `[RUN DONE]` sent `2026-12-29T05:16:29Z`; harvested to `origin/main` at [`21447a4`](https://github.com/brando90/compel/commit/21447a4c193f3b22fa4b23c2a21d9ed8efa56695); all `compel-exp08-*` daemons exited and released GPUs).
**Pre-Registered Protocol:** [`PREREG.md`](PREREG.md) & [`PROTOCOL.md`](PROTOCOL.md)
**Canonical Results Ledger:** [`results.md`](results.md) & [`HOW_TO_READ_RESULTS.md`](HOW_TO_READ_RESULTS.md)

## Final Execution & Cleanup Receipt

- **Preflight:** `95 / 95` hard binary-verified checks passed (`outputs/preflight08.json`).
- **GPU Training & `lm-eval`:** `24 / 24` cells completed on SNAP `mercury2` (`GPUs 0,1,2,3,5,6,7,8,9`) and `mercury1` (`GPUs 0,9` opportunistic idle slots), `0` lines in `failed_cells.log`, median training wall-clock `5,927.4 s` (`1.65 h`), uniform `299,892,736` trained tokens (`2,288` steps) and `51,475,968` parameters across all `24` runs.
- **Post-Run GPU Cleanup:** All `compel-exp08-*` `tmux` sessions terminated automatically upon `ALL_24_DONE`; `hf/` checkpoints auto-cleaned (`outputs/runs/` = `1.1 MB`); `$0.00` paid spend.
