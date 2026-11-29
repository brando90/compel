"""Prevent reruns from overwriting frozen evidence."""

import json
from pathlib import Path


def require_new_output(path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"Preserving existing result: {path}; choose COMPEL_OUTPUT_DIR")


def write_json(path: Path, payload) -> None:
    serialized = json.dumps(payload, indent=2, allow_nan=False) + "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(serialized)


def save_figure(figure, path: Path, **kwargs) -> None:
    """Create a PNG exclusively, including when a custom output path aliases originals."""
    with path.open("xb") as stream:
        figure.savefig(stream, format="png", **kwargs)
