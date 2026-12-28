#!/usr/bin/env python3
"""Completion watcher for Experiment 08 on SNAP (`compel-exp08-24runs`).

Waits for `/dfs/scratch1/brando9/compel_exp08/ALL_24_DONE`, reads final
`analysis/analysis08.json` and `analysis/analysis08.md`, sends one verified
`[RUN DONE] compel-exp08-24runs: success` email To `brando.science@gmail.com`
ONLY (no Cc/Bcc per Brando's 12-28-2026 Rule 26/70 exception `9de6f90`), and
writes `/dfs/scratch1/brando9/compel_exp08/DONE_EMAIL_SENT.json`.
"""
from __future__ import annotations

import datetime
from email.message import EmailMessage
import json
from pathlib import Path
import smtplib
import sys
import time


def send_done_email(o08: Path, pass_file: Path) -> dict:
    analysis_path = o08 / "analysis" / "analysis08.json"
    data = json.loads(analysis_path.read_text())
    n_done = data.get("audit", {}).get("n_exp08_runs_done", 0)
    verdicts = data.get("verdicts", {})
    dec = data.get("decomposition", {})

    def fmt_ci(d: dict) -> str:
        if not d or d.get("mean") is None:
            return "NA"
        return f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}] (n={d['n']})"

    fw_dec = dec.get("fineweb", {})
    dc_dec = dec.get("dclm", {})
    fw_v = verdicts.get("fineweb", {})
    dc_v = verdicts.get("dclm", {})

    fw_hi = data.get("contrasts", {}).get("fineweb", {}).get("compel_minus_highcr", {}).get("primary_ood_noeos", {})
    dc_hi = data.get("contrasts", {}).get("dclm", {}).get("compel_minus_highcr", {}).get("primary_ood_noeos", {})

    status = "success" if n_done == 24 else "partial"
    subject = f"[RUN DONE] compel-exp08-24runs: {status}"
    body = "\n".join([
        f"A (TLDR): Experiment 08 finished {n_done}/24 51.5M-parameter GPT-2 runs (status={status}); "
        f"H08-A (compel vs unfiltered): FineWeb={fw_v.get('H08_A_compel_vs_unfiltered')}, "
        f"DCLM={dc_v.get('H08_A_compel_vs_unfiltered')}; "
        f"H08-B (compel vs highcr): FineWeb={fw_v.get('H08_B_compel_vs_highcr')}, "
        f"DCLM={dc_v.get('H08_B_compel_vs_highcr')}.",
        "",
        f"1. Runs completed: {n_done}/24 Exp 08 cells + 36/36 frozen Exp 07 51.5M cells = 60/60 5-arm cells "
        f"(299,892,736 GPT-2 BPE training tokens each across 6 disjoint partitions p0..p5 on FineWeb and DCLM-baseline-1.0).",
        f"2. Primary out-of-domain loss decomposition (0.5*(Wikipedia + C4-en) no-EOS nats/token; negative favours first arm):",
        f"   - FineWeb: total (compel - unfiltered) = {fmt_ci(fw_dec.get('total_compel_minus_unfiltered'))} "
        f"= CR|length (compel - lenmatch) {fmt_ci(fw_dec.get('cr_given_length_compel_minus_lenmatch'))} "
        f"+ length shift (lenmatch - unfiltered) {fmt_ci(fw_dec.get('length_shift_lenmatch_minus_unfiltered'))}; "
        f"compel - highcr = {fmt_ci(fw_hi)}.",
        f"   - DCLM:    total (compel - unfiltered) = {fmt_ci(dc_dec.get('total_compel_minus_unfiltered'))} "
        f"= CR|length (compel - lenmatch) {fmt_ci(dc_dec.get('cr_given_length_compel_minus_lenmatch'))} "
        f"+ length shift (lenmatch - unfiltered) {fmt_ci(dc_dec.get('length_shift_lenmatch_minus_unfiltered'))}; "
        f"compel - highcr = {fmt_ci(dc_hi)}.",
        f"3. Cluster outputs: {o08}/runs/ and {o08}/analysis/analysis08.{{json,md}} (ready to rsync into "
        f"~/compel/experiments/08_exp07_unfiltered_highcr_decomposition_start_28Dec2026/outputs/ and push to origin/main).",
        "4. Cost: $0.00 (free lab SNAP RTX A4000 GPUs only; zero paid API or cloud spend).",
        "",
        f"TLDR-end: [compel: derisking-publishability-and-exp07] Completed {n_done}/24 Experiment 08 51.5M runs on SNAP; "
        f"rsync outputs/runs and outputs/analysis from mercury2 to brando90/compel origin/main and refresh figures.",
        "Assistant: Antigravity (watcher launched by Antigravity coordinator dispatch 386e0908-24c7-4043-b564-1b2db340c475; sender brandojazz@gmail.com)",
    ])

    app_pw = pass_file.expanduser().read_text().strip()
    msg = EmailMessage()
    msg["From"] = "brandojazz@gmail.com"
    msg["To"] = "brando.science@gmail.com"
    msg["Subject"] = subject
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30) as smtp:
        smtp.login("brandojazz@gmail.com", app_pw)
        refused = smtp.send_message(msg)

    receipt = {
        "sent_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "to": "brando.science@gmail.com",
        "cc": "",
        "subject": subject,
        "n_done": n_done,
        "refused": refused,
    }
    (o08 / "DONE_EMAIL_SENT.json").write_text(json.dumps(receipt, indent=2))
    return receipt


def main() -> int:
    o08 = Path(sys.argv[1] if len(sys.argv) > 1 else "/dfs/scratch1/brando9/compel_exp08")
    pass_file = Path(sys.argv[2] if len(sys.argv) > 2 else "~/keys/gmail_app_password.txt")
    receipt_path = o08 / "DONE_EMAIL_SENT.json"
    done_flag = o08 / "ALL_24_DONE"
    print(f"[notify08] watching {done_flag} ...", flush=True)
    while not done_flag.exists():
        if receipt_path.exists():
            print("[notify08] receipt already exists, exiting.", flush=True)
            return 0
        time.sleep(60)
    if receipt_path.exists():
        print("[notify08] receipt already exists after flag, exiting.", flush=True)
        return 0
    # Give analyze08.py a brief moment if still flushing
    time.sleep(5)
    receipt = send_done_email(o08, pass_file)
    print(f"[notify08] sent: {json.dumps(receipt)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
