#!/usr/bin/env python3
"""Backup completion watcher for Experiment 09 on SNAP (`compel-exp09-24runs`).

If the local coordinator session harvests synchronously and touches
`/dfs/scratch0/brando9/compel_exp09/DONE_EMAIL_SENT.json`, this watcher exits
without sending a duplicate email. Otherwise, when `ALL_24_DONE` appears, it
sends one verified `[RUN DONE] compel-exp09-24runs: success` email To
`brando.science@gmail.com` ONLY (no Cc/Bcc per 12-28-2026 Rule 26/70 `9de6f90`).
"""
from __future__ import annotations

import datetime
from email.message import EmailMessage
import json
from pathlib import Path
import smtplib
import sys
import time


def send_done_email(o09: Path, pass_file: Path) -> dict:
    data = json.loads((o09 / "analysis" / "analysis09.json").read_text())
    n_done = data.get("audit", {}).get("n_exp09_runs_done", 0)
    verdicts = data.get("verdicts", {})

    def fmt_ci(d: dict) -> str:
        if not d or d.get("mean") is None:
            return "NA"
        return f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}] (n={d['n']})"

    fw_v = verdicts.get("fineweb", {})
    dc_v = verdicts.get("dclm", {})
    fw_s = data.get("small", {}).get("fineweb", {})
    dc_s = data.get("small", {}).get("dclm", {})

    status = "success" if n_done == 24 else "partial"
    subject = f"[RUN DONE] compel-exp09-24runs: {status}"
    body = "\n".join([
        f"A (TLDR): Experiment 09 finished {n_done}/24 51.5M-parameter GPT-2 runs (status={status}); "
        f"H09-A (band_055_080 vs minlen): FineWeb={fw_v.get('H09_A_band055_vs_minlen')}, DCLM={dc_v.get('H09_A_band055_vs_minlen')}; "
        f"H09-B (compel vs minlen): FineWeb={fw_v.get('H09_B_compel_vs_minlen')}, DCLM={dc_v.get('H09_B_compel_vs_minlen')}; "
        f"H09-C (band_055_080 vs compel): FineWeb={fw_v.get('H09_C_band055_vs_compel')}, DCLM={dc_v.get('H09_C_band055_vs_compel')}.",
        "",
        f"1. Runs completed: {n_done}/24 Exp 09 cells + 60/60 frozen Exp 07+08 51.5M cells = 84/84 7-arm 51.5M cells.",
        "2. Primary out-of-domain contrasts (0.5*(Wikipedia + C4-en) no-EOS nats/token; negative favours first arm):",
        f"   - FineWeb: band_055_080 - minlen = {fmt_ci(fw_s.get('band_055_080-minlen', {}).get('primary'))}; "
        f"compel - minlen = {fmt_ci(fw_s.get('compel-minlen', {}).get('primary'))}; "
        f"band_055_080 - compel = {fmt_ci(fw_s.get('band_055_080-compel', {}).get('primary'))}.",
        f"   - DCLM:    band_055_080 - minlen = {fmt_ci(dc_s.get('band_055_080-minlen', {}).get('primary'))}; "
        f"compel - minlen = {fmt_ci(dc_s.get('compel-minlen', {}).get('primary'))}; "
        f"band_055_080 - compel = {fmt_ci(dc_s.get('band_055_080-compel', {}).get('primary'))}.",
        f"3. Cluster outputs: {o09}/runs/ and {o09}/analysis/analysis09.{{json,md}}.",
        "4. Cost: $0.00 (free lab SNAP RTX A4000 GPUs only).",
        "",
        f"TLDR-end: [compel: wave-2-derisking] Completed {n_done}/24 Experiment 09 runs on SNAP; "
        "rsync outputs/runs and outputs/analysis into brando90/compel origin/main.",
        "Assistant: Antigravity (Claude Opus 4.6; sender brandojazz@gmail.com)",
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
    (o09 / "DONE_EMAIL_SENT.json").write_text(json.dumps(receipt, indent=2))
    return receipt


def main() -> int:
    o09 = Path(sys.argv[1] if len(sys.argv) > 1 else "/dfs/scratch0/brando9/compel_exp09")
    pass_file = Path(sys.argv[2] if len(sys.argv) > 2 else "~/keys/gmail_app_password.txt")
    receipt_path = o09 / "DONE_EMAIL_SENT.json"
    done_flag = o09 / "ALL_24_DONE"
    while not done_flag.exists():
        if receipt_path.exists():
            return 0
        time.sleep(60)
    # Allow 90s for synchronous session harvest to claim receipt first
    for _ in range(9):
        if receipt_path.exists():
            return 0
        time.sleep(10)
    send_done_email(o09, pass_file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
