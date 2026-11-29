# Project: brando90/compel & stair-lab/compel

**Doc links:** <https://github.com/brando90/compel/blob/main/AGENTS.md> · <https://github.com/stair-lab/compel/blob/main/AGENTS.md>

**TLDR:** Brando Miranda (`brando90`) is the sole owner of both `brando90/compel` (`origin`) and `stair-lab/compel` (`stair-lab`). Keep both remotes in two-way sync on every fetch, push, and merge (`main` only, identical commit SHAs). Follow Brando's shared `agents-config`, numbered dated experiment folders on `main`, result-clarity, frontier-model, and Lean/`pytest` standards. `AGENTS.md` and `CLAUDE.md` are byte-identical.

## Start here

At each new non-trivial task, refresh and read the home-level index `~/agents-config/INDEX_RULES.md`, and follow its triggered rules:

```bash
if [ -d "$HOME/agents-config/.git" ]; then git -C "$HOME/agents-config" pull --ff-only
else git clone https://github.com/brando90/agents-config.git "$HOME/agents-config"; fi
```

If you are offline, read <https://raw.githubusercontent.com/brando90/agents-config/main/INDEX_RULES.md>. Also read `~/agent-sync/PRIORITIES.md`, `~/agent-sync/coding/STATE.md`, and the last 20 lines of `~/agent-sync/coding/log.md` at task start, and append one log line (plus update `coding/STATE.md` if state changed) at task end.

## 1. Sole-owner dual-repo sync (`brando90/compel` <-> `stair-lab/compel`, Brando, 2026-11-29)

- **Remotes (both push-enabled):**
  - `origin` = `https://github.com/brando90/compel` (or `git@github.com:brando90/compel.git`) — Brando's personal working repository.
  - `stair-lab` = `https://github.com/stair-lab/compel` (or `git@github.com:stair-lab/compel.git`) — Stanford STAIR Lab organization repository.
  - Brando Miranda (`brando90`) is the sole owner of both repositories. Both must carry the exact same `main` branch and identical commit SHAs.
- **Sync before and after any work:**
  1. Before starting any work or running any prompt/experiment: `git fetch origin && git fetch stair-lab`. Check whether either `origin/main` or `stair-lab/main` advanced ahead of local `main`; merge/fast-forward cleanly into `main` so neither remote is left behind, and push `main` to both `origin` and `stair-lab` if one lagged. Never start work on a stale `main`.
  2. After finishing any commit or merge: push `main` to **both** `origin` (`brando90/compel`) and `stair-lab` (`stair-lab/compel`), verifying identical `refs/heads/main` SHAs (`git ls-remote origin` vs `git ls-remote stair-lab`).
  3. If a remote is missing locally, add it without removing the other:
     ```bash
     git remote add origin https://github.com/brando90/compel.git        # if missing
     git remote add stair-lab https://github.com/stair-lab/compel.git    # if missing
     git push origin main
     git push stair-lab main
     ```
  4. **When org write permission is missing (cloud/sandboxed agents):** If a push to `stair-lab` fails due to missing org write permission, finish pushing to `origin` (`brando90/compel`), **do not** force-push or rewrite history, and explicitly report the exact branch name and commit SHA(s) to Brando so `stair-lab/compel` can be mirrored immediately. Never leave `stair-lab/compel` silently behind.
- **Pre-prompt / experiment non-interference check (MANDATORY):** Whenever pulling new commits from either remote brings in updates, inspect `git diff --stat <prev>..HEAD` before running any prompt or experiment. Verify that nothing changed active or frozen files under `experiments/` or shared inputs (`paper_latex/DMLR_2026_Compel/`, `experiments/02_openreview_records/dmlr_2026_submission_232_STFUn1wInn.txt`, `marin/`). If an unexpected change touches inputs of an active or frozen experiment, **STOP and report the exact diff to Brando before running or continuing that experiment**. Pin commit SHAs and input dataset IDs/hashes in every new experiment's `PROTOCOL.md`.
- **Archive & paper integrity:** Never edit `experiments/02_openreview_records/dmlr_2026_submission_232_STFUn1wInn.txt` (verbatim OpenReview archive) or `experiments/01_dmlr_submission/overleaf_iclr2026_source/` (read-only Overleaf archive). Hold camera-ready edits to `paper_latex/DMLR_2026_Compel/` until co-authors verify raw Marin logs unless explicitly requested.

## 2. Research workflow: numbered dated experiment folders straight to `main`

- **Directory & naming convention:** Put every new experiment in `experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/` (next free two-digit number, plain setup-descriptive name, local `America/Los_Angeles` `<DDMonYYYY>` date per `~/agents-config/rules/research.md` Trigger Rule 88 and `skills/experiment-dates`). Move completed/paused experiments to `experiments/archive/NN_<descriptive_setup>_start_<DDMonYYYY>_end_<DDMonYYYY>/`; put unstarted proposals in `experiments/ideas/<descriptive_setup>/` (no `_start_`/`_end_`). Update `experiments/README.md` and `experiments/STATUS.md` in the same commit as any new or moved folder; `git log --follow` is the authority for folder dates.
- **Keep data and code together:** Put each experiment's `README.md` (question, hypothesis, decision criterion), `PROTOCOL.md`, `cc.md` / agent prompts, scripts, manifests, configs, logs, results, and `results.md` under its `experiments/NN_.../` folder. Link and pin shared upstream code rather than duplicating it.
- **Merge with `main` by default; prefer numbered experiment folders over branches:** Commit and push every study straight to `main` on both `origin` and `stair-lab` inside its own `experiments/NN_<descriptive_setup>_start_<DDMonYYYY>/` folder. Do not create branches, PRs, or GitHub issues as substitutes for experiment folders. If any non-`main` branch turns up locally or on either remote (e.g., from a cloud agent), inspect its diff against `main` so no unique work is lost, merge it into `main` by default (no force-push; use `git merge -s ours` only after verifying all its contents are already landed/superseded on `main`), push `main` to both `origin` and `stair-lab`, and delete the merged branch so only `main` remains on both remotes. If two experiments pick the same number, keep the one already on `main` and renumber the new folder to the next free number.
- **Explicit pathspecs & no `.gitignore` edits:** Always stage with explicit pathspecs (`git add -- <files>`), never `git add -A`. Do not edit `.gitignore` unless Brando explicitly asks. Credentials, API keys, `.env`, and private secrets never enter Git.

## 3. Scientific and empirical research standards

- **Pre-registration & leak-free splits:** Commit `PROTOCOL.md` (locked scientific question, hypotheses, primary & secondary metrics, split/denominator, resampling unit, paired test, pass/fail decision rule, budget cap) **before** measured calls. Use `train` / `validation` / `test` splits only (never "dev set") with disjoint items/tasks/raters.
- **Frontier models & model/harness selection:** Read `~/agents-config/workflows/model-and-agent-selection.md` before choosing unpinned models or harnesses. Include strongest reachable frontier models across families alongside open-weight models whenever evaluating general judge or model behavior (never extrapolate from small open-weight models alone). Record exact pinned model ID, effort/thinking mode, prompt, and harness (`single-call LLM` vs coding/agent harness) next to every result. No paid API spend without Brando's explicit go.
- **Preflight & uninterrupted full-set evaluation:** Run an end-to-end preflight with positive and negative controls first. Execute the full declared manifest; keep missing, interrupted, malformed, and failed rows in the full denominator; never present a clean subset as the full evaluation or selectively rerun to improve scores.
- **Proofs & mathematical claims (Lean 4 + deterministic `pytest`):** Every mathematical theorem or formal claim is machine-checked in Lean 4 (pinned toolchain, zero `sorry`, zero custom axioms, `#print axioms` showing only `propext`, `Classical.choice`, `Quot.sound`, compiler output saved; use `lake exe cache get`, never rebuild Mathlib) AND checked by a deterministic seeded `pytest` numerical test (exact fractions where rational, claimed-false statements tested as failing cases, identical output on two runs). Label anything not Lean-checked explicitly (`"numerically checked, Lean pending"`, `"analytical"`, or `"cited"`).
- **Research precision & terminology:** Read every setting, definition, number, and citation from committed files before writing it; never fabricate numbers, human ratings, or citations. Every reported number must be printed by a script in the repo. Use one term per concept: `rating` for data, `rater` for humans, `judge` for the model, `task` preferred over `data point`.

## 4. Result clarity, plots, live `results.md`, companion Google Docs, and reporting

- **Every reported number, table, plot, and caption** must state:
  1. **Data & split:** corpus/dataset ID, split, exact `n`, and prior exposure (label in-sample numbers explicitly).
  2. **Metric:** name, one-line definition, range/units, better direction, and baseline/reference scale; spell out acronyms on first use (e.g., compression ratio (CR), area under the receiver operating characteristic curve (AUROC)).
  3. **Difference order in words:** always subtract the same metric on the same data and state the subtraction order and sign meaning in words.
  4. **Uncertainty:** interval type and level, resampling unit, >= 1,000 bootstrap draws, and Holm-Bonferroni correction where applicable (distinguish cross-task / cross-document CIs from multi-seed training variance).
  5. **Hardware, software & model/harness details:** exact CPU/GPU/TPU hardware, Python/package/compressor/tokenizer versions, or exact pinned model ID + effort/thinking + harness.
- **Plots & result docs:** Always call `ax.grid(True)` on every Matplotlib data subplot (major gridlines, faint minor on log axes); axis labels themselves name metric, split, and difference order. Never rewrite frozen result files; add `HOW_TO_READ_RESULTS.md` in each experiment folder once results land.
- **Live `results.md`, checkpoints, and companion Google Doc (Trigger Rules 37, 44, 92):** Create live `results.md` at launch (`**Status:** RUNNING`) and update it as phases complete; maintain `CKPT_<task>.md` for long or dispatched runs; mirror finished experiment results to one dated Google Doc (Rule 92) and include both the Doc link and GitHub commit link when reporting.
- **Replies:** Keep replies short and results-first, state harness/model/effort, suggest model + effort + harness with hand-offs, and end with `TLDR-end: [compel: task] ...`.

## 5. Verification, opt-in QA, and hardware

- **Deterministic checks (always mandatory before pushing):** Run `python3 -m pytest -q` when tests exist, `ruff check` (when Python files change), `cmp -s CLAUDE.md AGENTS.md`, link resolution on edited Markdown docs, and `git diff --check`.
- **Model-reviewer QA is explicit opt-in only (Hard Rule 3):** Run Light QA (one fresh-context cross-agent diff review), Mid QA (two stages, stepping up a tier/effort), or Mega QA (three sequential fresh-context cross-company stages) only when Brando asks.
- **SNAP / cluster GPUs:** Follow `~/agents-config/machine/snap.md`, kill zombie processes, and verify GPUs are freed (`nvidia-smi`) after completion.

## 6. Sister repositories

Keep claims, code pointers, and terminology consistent across sister repositories and cross-link rather than duplicate:
`eobbad/Compel` (standalone CR analysis scripts & Nov–Dec 2024 plots, locally `~/Compel-eobbad-code`), `marin-community/marin` (TPU pretraining & `CompressionClassifier` / `consolidate` infra, PRs `#634`, `#967`, `#1482`, submodule `marin/`), `stair-lab/ZIP-FIT` / `brando90/ZIP-FIT`, `brando90/agent-sync`.
