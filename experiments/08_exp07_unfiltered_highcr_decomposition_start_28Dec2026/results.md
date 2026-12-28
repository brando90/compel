# Results — Experiment 08: Unfiltered & High-CR Arms Completing Experiment 07's Length-vs-CR Decomposition

**Status:** RUNNING (started 12-28-2026 16:33 CST / 14:33 PST)
**Last updated:** 12-28-2026 16:33 CST (14:33 PST)
**Pre-Registered Protocol:** [`PROTOCOL.md`](PROTOCOL.md)
**Resumable Checkpoint:** [`CKPT_exp08_unfiltered_highcr.md`](CKPT_exp08_unfiltered_highcr.md)

## Phase Table

| Phase | Description | Status | Verified Count / Receipt |
|---|---|---|---|
| 1 | Pre-registration (`PROTOCOL.md`), scripts (`prep08.py`, `preflight08.py`, `run_queue08.sh`, `auto_gpu_daemon08.sh`, `analyze08.py`), and unit tests (`test_exp08.py`) | `DONE` | Committed to `origin/main` before measured runs; `pytest` passing |
| 2 | CPU arm construction (`{fineweb, dclm} x p0..p5 x {unfiltered, highcr}` = 24 bins, `305M` tokens each) on `mercury1` from frozen Exp 07 pools | `IN PROGRESS` | Launching on `/lfs/mercury1/0/brando9/compel_exp07` -> `/dfs/scratch1/brando9/compel_exp08` |
| 3 | CPU preflight gate (`preflight08.py`: token supply `>=305M`, `0` val leakage, `0` cross-partition overlap, `highcr` length-histogram `L1 < 0.02` vs `compel`) | `PENDING` | Gated before touching `$O08/READY` |
| 4 | 24 $\times$ 51M GPT-2 $\times$ `299,892,736`-token GPU pretraining + `lm-eval` (`12` `unfiltered` + `12` `highcr`) on empty SNAP RTX A4000s (`mercury1` / `mercury2`) | `PENDING` | `0 / 24` cells completed (`36 / 36` paired Exp 07 51M cells already complete) |
| 5 | Final 60-run 5-arm length-vs-CR decomposition (`analyze08.py`) and diagnostic figure refresh (`build_paper_figures.py`) | `PENDING` | Auto-triggered upon `24 / 24` completion |

## Numbers Obtained So Far (Baseline Context from Frozen Exp 07, $n = 6$ Disjoint Partitions/Corpus)

- **Primary metric:** Out-of-domain non-end-of-sequence (no-EOS) cross-entropy loss composite $\frac{1}{2}(\mathcal{L}_{\text{Wikipedia}} + \mathcal{L}_{\text{C4-en}})$ in nats/token (lower is better; subtraction `A - B` negative favours `A`).
- **Frozen Exp 07 anchors (`36 / 36` 51M runs complete):**
  - `FineWeb` (`51M x 300M`, $n = 6$): `compel` `4.2689`, `lenmatch` `4.2588`, `lowcr` `4.3235`; `compel - lenmatch` = **`+0.0102 [+0.0007, +0.0196]`** (`0/6` $< 0$); `compel - lowcr` = **`-0.0546 [-0.0644, -0.0447]`** (`6/6` $< 0$).
  - `DCLM-baseline-1.0` (`51M x 300M`, $n = 6$): `compel` `4.2995`, `lenmatch` `4.2938`, `lowcr` `4.3710`; `compel - lenmatch` = **`+0.0057 [-0.0028, +0.0142]`** (`2/6` $< 0$); `compel - lowcr` = **`-0.0715 [-0.0781, -0.0650]`** (`6/6` $< 0$).
- **Exp 08 (`unfiltered` & `highcr`, $n = 6$ per corpus):** `0 / 24` runs completed at pre-registration freeze; will stream into `outputs/analysis/analysis08.{json,md}` and update this table as cells finish.

**TLDR-end:** [compel: derisking-publishability-and-exp07] Pre-registered Experiment 08 (`24` runs: `12` `unfiltered` + `12` `highcr` across `FineWeb` and `DCLM` `p0..p5`) to complete Experiment 07's 60-run length-vs-compression-ratio decomposition; launching CPU prep and polite empty-GPU workers on SNAP `mercury1`/`mercury2`.
