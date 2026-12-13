"""Independent check of E010 results.json: re-derive each verdict from the recorded inspection."""
from __future__ import annotations

import json
from pathlib import Path

EXP = Path(__file__).resolve().parent


def main():
    r = json.loads((EXP / "results.json").read_text(encoding="utf-8"))
    errs = []
    for name, c in r["claims"].items():
        i = c["inspection"]
        if i is None:
            exp = "NOT_EXECUTABLE"
        else:
            e1 = bool(i["code_files"] or i["data_files"])
            e2 = not any(h in ("docs.google.com", "drive.google.com") or h.endswith((".docs.google.com",
                                                                                     ".drive.google.com"))
                         for h in i["external_hosts"])
            e3 = bool(i["licence_files"])
            lure = i["workflow_is_scheduled_commit_bot"] and not i["code_files"]
            exp = "EXCLUDED" if lure else ("EXECUTABLE" if (e1 and e2 and e3) else "NOT_EXECUTABLE")
        if c["verdict"] != exp:
            errs.append(f"{name}: {c['verdict']} != {exp}")
    want = "NOT_EXECUTABLE" if all(c["verdict"] != "EXECUTABLE" for c in r["claims"].values()) \
        else "EXECUTABLE_CLAIMS_FOUND"
    if r["outcome"] != want:
        errs.append("outcome")
    print("E010 VALIDATION " + ("FAILED " + "; ".join(errs) if errs else "PASS"))
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
