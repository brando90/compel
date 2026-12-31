# Light QA — Compel Wave 3 (`12-30-2026`)

**Reviewer:** stanford-claude (`CLAUDE_CONFIG_DIR=$HOME/.claude-su`, Claude Opus 5.5)
**Tier:** Light QA, `1 model, 1 stage`
**Verdict:** ACCEPT-WITH-FIXES

## Verified
- `PREREG.md` frozen at `754720d` before scoring/GPU launch; no addenda.
- No fabricated Experiment 10 losses; `H10-A` PENDING at `0/24`.
- CPU numbers match harvested JSON.
- Ranked README table and honest verdict present.
- Empty-GPU courtesy held; ZIP-FIT job on mercury2 GPUs `1–6` untouched.
- Push target `origin` only.

## Findings and disposition
1. Interim `analyze10.py` wrote partial deltas — **fixed**: no partial means/CIs until `24/24`.
2. Daemon retried failed cells forever — **fixed**: give up after `2` failures.
3. Duplicate-id counts were not script-printed — **fixed**: `scripts/count_dup_ids10.py`.
4. Progress `n_matched` overcount — nit, log only.
5. `CUDA_DEVICE_ORDER=PCI_BUS_ID` — **fixed**.
6. README rank vs `#1` blocker — clarified in verdict line.
7. `stair-lab` left behind by Wave 3 origin-only override — report SHAs to Brando.
8. `cr2048_low` is not length-matched to `minlen2048` — descriptive caveat for the eventual write-up; PREREG unchanged.
