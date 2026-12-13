"""Fetch E012 line-level medieval manuscript ground truth at pinned commits.

Fetches each pinned commit with git (shallow, into a temporary bare repository)
and checks out only `data/**/*.xml` into data/raw/htr/<name>/ (gitignored).
The extraction is verified against a manifest digest: the sha256 of the
sorted lines "path<TAB>git-blob-sha1". Licence: CC BY 4.0 (HTR-United
CREMMA datasets). The data is never committed.
"""
from __future__ import annotations

import hashlib
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    "CREMMA-Medieval-LAT": ("HTR-United/CREMMA-Medieval-LAT", "292525969ad98380b398e6606a9c2a36d51913ae",
                            242, "416e12f7865ff933c2a9808e9ff58d08b10920aea77e16b145ae700637875f67"),
    "cremma-medieval": ("HTR-United/cremma-medieval", "bc4a105f6e8316a9b30d9ce5d98dda2ba947d7d4",
                        558, "48e6213b9daa3a5d6798c3ce1b35d0d87d7273ab076fca5a2213815d1fbab429"),
}


def blob(b: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def manifest(base: Path) -> tuple[int, str]:
    rows = sorted(f"{p.relative_to(base).as_posix()}\t{blob(p.read_bytes())}\n" for p in base.rglob("*.xml"))
    return len(rows), hashlib.sha256("".join(rows).encode()).hexdigest()


def main() -> int:
    for name, (repo, sha, n_want, dig_want) in SOURCES.items():
        base = ROOT / "data" / "raw" / "htr" / name
        if base.exists() and manifest(base) == (n_want, dig_want):
            print("ok (cached)", name)
            continue
        with tempfile.TemporaryDirectory() as tmp:
            git = ["git", "-C", tmp]
            subprocess.run(["git", "init", "-q", "--bare", tmp], check=True)
            subprocess.run(git + ["fetch", "-q", "--depth", "1", f"https://github.com/{repo}", sha], check=True)
            listing = subprocess.run(git + ["ls-tree", "-r", "-z", sha, "data"], check=True,
                                     capture_output=True).stdout.decode().split("\0")
            for e in listing:
                if not e:
                    continue
                meta, path = e.split("\t", 1)
                if not path.endswith(".xml") or ".." in Path(path).parts:
                    continue
                out = base / path
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(subprocess.run(git + ["cat-file", "blob", meta.split()[2]], check=True,
                                               capture_output=True).stdout)
        got = manifest(base)
        if got != (n_want, dig_want):
            raise SystemExit(f"manifest mismatch for {name}: {got}")
        print("fetched", name, got[0], "files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
