"""Fetch the E008b-d natural-language control texts at pinned commits and verify their identity.

Writes to data/raw/ (gitignored). Licences: Perseus CC BY-SA 4.0; UD_Latin-ITTB
CC BY-NC-SA 3.0 (non-commercial research only); UD_Vietnamese-VTB CC BY-SA 4.0. Source text is never committed.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [
    ("https://raw.githubusercontent.com/PerseusDL/canonical-latinLit/ec4cd4eacc2fb15239e769bb45e8cc4770ee2412/"
     "data/phi0978/phi001/phi0978.phi001.perseus-lat2.xml",
     "phi0978.phi001.perseus-lat2.xml", "01c917eafaec4a75da3704c86c97274dee82bdbc"),
    ("https://raw.githubusercontent.com/UniversalDependencies/UD_Latin-ITTB/16cc97fce6969cdec628544c57194938281fbcdf/"
     "la_ittb-ud-train.conllu",
     "la_ittb-ud-train.conllu", "710eb569fcc14184ad8340dfb0a92759b666275d"),
] + [
    ("https://raw.githubusercontent.com/UniversalDependencies/UD_Vietnamese-VTB/fa7130860b65db9db342542c51dc57badd30fa9e/"
     + name, name, blob)
    for name, blob in (("vi_vtb-ud-train.conllu", "b9770becafcda80e7dd432151c19e65ed4fff852"),
                       ("vi_vtb-ud-dev.conllu", "aa3e2b59e85c8c54c28ea9f8da814f1368b63f80"),
                       ("vi_vtb-ud-test.conllu", "29cfccf7bc782829f77d039db5d906157a747ae6"))
]


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def main() -> int:
    for url, name, want in SOURCES:
        out = ROOT / "data" / "raw" / name
        if out.exists() and blob(out.read_bytes()) == want:
            print("ok (cached)", name)
            continue
        data = urlopen(url, timeout=120).read()
        if blob(data) != want:
            raise SystemExit(f"identity mismatch for {name}")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        print("fetched", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
