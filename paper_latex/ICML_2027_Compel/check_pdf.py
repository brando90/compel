"""Check the anonymous short paper and its final build log."""

import re
import sys
from pathlib import Path

import fitz

pdf = Path(sys.argv[1])
log = pdf.with_suffix(".log").read_text()
for pattern in (r"Overfull", r"undefined", r"^!", r"Warning:", r"multiply defined"):
    if re.search(pattern, log, re.IGNORECASE | re.MULTILINE):
        raise SystemExit(f"Inspect {pdf.with_suffix('.log')} for {pattern}")

with fitz.open(pdf) as doc:
    text = [p.get_text() for p in doc]
    assert len(doc) >= 9
    assert "Conclusion" in text[7] and "References" in text[8]
    assert "References" not in "".join(text[:8])
    assert doc.metadata["author"] == "Anonymous Authors"
    links = [link.get("uri", "") for p in doc for link in p.get_links()]
    identity = r"brando|miranda|obbad|koyejo|schaeffer|sanmi|elyas|stanford|stair-lab|github\.com|/Users/|/dfs/|AUTHORERR|\?\?"
    assert not re.search(
        identity, "".join(text + links) + str(doc.metadata), re.IGNORECASE
    )
    assert not any("Type3" in f[2] for p in doc for f in p.get_fonts())
    assert "0.08503" in "".join(text[:8]) and "0.00164" in "".join(text[:8])
    bottom = max(
        w[3] for w in doc[7].get_text("words") if 315 < w[0] < 551 and w[1] < 720
    )
    assert bottom > 686, (
        f"Review page 8 right column, last word ends at {bottom:.1f} pt"
    )
    print(
        f"PASS. 8 body pages, references on 9, {len(doc)} total. Page 8 right column ends at {bottom:.1f} pt."
    )
    print(
        "PASS. No overfull boxes, warnings, undefined references, Type 3 fonts or flagged author identifiers."
    )
