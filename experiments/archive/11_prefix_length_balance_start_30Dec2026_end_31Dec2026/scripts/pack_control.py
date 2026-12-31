"""Materialize verified matched rows and check all original binaries, CPU only."""
import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path

import numpy as np
from exposure import (
    CORPORA,
    MATCH,
    MINIMUM,
    PREFIX,
    match,
    require,
    sha256,
    verify_inputs,
)


def pack(pool, offsets, lengths, dest=None):
    """Stream exact pretokenized documents. Publish without replacing an existing file."""
    digest = hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=dest.parent if dest else None) as work:
        temp = Path(work) / "packed.bin"
        with (temp if dest else Path(os.devnull)).open("wb") as stream:
            for start, n in zip(offsets, lengths, strict=True):
                data = pool[start:start + n].tobytes()
                require(len(data) == int(n) * 2, "truncated pool")
                digest.update(data)
                if dest:
                    stream.write(data)
        if dest:
            if not dest.exists():
                os.link(temp, dest)
            require(sha256(dest) == digest.hexdigest(), "conflicting or damaged matched bin")
    return digest.hexdigest()


def main(args):
    frozen = json.loads(args.audit.read_text())
    require(verify_inputs(args.pool, args.root, args.trainer, args.protocol) == frozen["hashes"], "wrong inputs")
    result = {}
    for corpus in CORPORA:
        base = args.pool / "data" / corpus
        src = args.root / "data" / corpus
        dst = args.output / "data" / corpus
        dst.mkdir(parents=True, exist_ok=True)
        pool = np.memmap(base / "pool.bin", mode="r", dtype="<u2")
        with np.load(base / "pool_meta.npz") as archive:
            m = {k: archive[k] for k in ("nbytes", "ntok", "is_val", "part", "ordk", "lenk", "off")}
        for k, cell in enumerate(frozen["data"][corpus]):
            idx = np.flatnonzero((m["part"] == k) & ~m["is_val"])
            logs = np.log(m["nbytes"][idx])
            edges = np.quantile(logs, np.linspace(0, 1, 101))
            bins = np.clip(np.searchsorted(edges, logs, side="right") - 1, 0, 99)
            eligible = np.flatnonzero(m["nbytes"][idx] >= 2048)
            target = cell["arms"][PREFIX]["built_hist"]
            chosen = idx[match(eligible, bins, m["ntok"][idx], m["lenk"][idx], target)]
            chosen = chosen[np.argsort(m["ordk"][chosen], kind="stable")]
            for arm in (PREFIX, MINIMUM, MATCH):
                rows = chosen if arm == MATCH else np.load(src / f"sel_p{k}_{arm}.npy")
                stats = cell["arms"][arm]
                require(hashlib.sha256(rows.astype("<i8").tobytes()).hexdigest() == stats["ordered_index_sha256"],
                        "wrong selection")
                name = f"arm_p{k}_{arm}.bin"
                digest = pack(pool, m["off"][rows], m["ntok"][rows], dst / name if arm == MATCH else None)
                if arm != MATCH:
                    require(sha256(src / name) == digest, f"original binary mismatch: {name}")
                tokens = int(m["ntok"][rows].sum())
                require(tokens == sum(stats["built_hist"]), "token count mismatch")
                result[f"{corpus}/{name}"] = {"tokens": tokens, "sha256": digest}
                print(corpus, name, tokens, digest, flush=True)
        del pool, m
    require(len(result) == 36, "incomplete manifest")
    (args.output / "bins.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("pool", "root", "trainer", "protocol", "audit", "output"):
        parser.add_argument(arg, type=Path)
    main(parser.parse_args())
