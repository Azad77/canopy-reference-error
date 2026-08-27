"""Write data/checksums.sha256 for every file in data/raw/.

Usage:  python src/make_checksums.py
"""
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "checksums.sha256"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    lines = [f"{sha256(p)}  {p.name}" for p in sorted(RAW.iterdir()) if p.is_file()]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(lines)} files)")


if __name__ == "__main__":
    main()
