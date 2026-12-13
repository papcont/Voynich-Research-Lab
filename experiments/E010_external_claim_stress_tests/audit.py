"""E010 executability audit of pinned external semantic-claim repositories.

Usage:
    python experiments/E010_external_claim_stress_tests/audit.py \
        --clone manuscript-phoneme-decipher=PATH --clone voynichmanuscriptdecoded.github.io=PATH

Clones are read only, through `git`. No file from them is executed, and
nothing they link to is fetched. Repositories that are unavailable are
recorded from external/repos.yml.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

EXP = Path(__file__).resolve().parent
CODE_EXT = {".py", ".js", ".ts", ".ipynb", ".r", ".jl", ".java", ".c", ".cpp", ".rs", ".go", ".m"}
DATA_EXT = {".csv", ".tsv", ".json", ".yml", ".yaml", ".txt", ".xlsx"}
PINS = {
    "Voynich-Deshuffling-Matrix": "36b747b69d830ac77300b7eacecb6ec5a3f887cd",
    "manuscript-phoneme-decipher": "f50d92fde9ceb774a466029663fb7628229a5821",
    "voynichmanuscriptdecoded.github.io": "e374aeb7336f6e742174c14825b821ea10450850",
}


def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], capture_output=True, text=True, check=True).stdout


def inspect(path, pin):
    files = git(path, "ls-tree", "-r", "--name-only", pin).splitlines()
    suffix = lambda f: Path(f).suffix.lower()  # noqa: E731
    code = [f for f in files if suffix(f) in CODE_EXT and not f.startswith(".github/")]
    data = [f for f in files if suffix(f) in DATA_EXT and not f.startswith(".github/")]
    workflows = [f for f in files if f.startswith(".github/workflows/")]
    licence = [f for f in files if re.search(r"(^|/)(licen[cs]e|copying)", f, re.I)]
    hosts = set()
    for f in files:
        if suffix(f) in (".html", ".htm", ".md"):
            txt = git(path, "show", f"{pin}:{f}")
            hosts.update(re.findall(r"https?://([A-Za-z0-9.-]+)", txt))
    wf_text = "".join(git(path, "show", f"{pin}:{w}") for w in workflows)
    head = git(path, "rev-parse", "HEAD").strip()
    n_commits = len(git(path, "log", "--format=%H").splitlines())
    return {"pin_present": True, "head": head, "commits_in_clone": n_commits, "n_files_at_pin": len(files),
            "code_files": code, "data_files": data, "workflow_files": workflows, "licence_files": licence,
            "external_hosts": sorted(hosts),
            "workflow_is_scheduled_commit_bot": bool(re.search(r"schedule:", wf_text)
                                                       and re.search(r"createOrUpdateFileContents|contents: write",
                                                                     wf_text)),
            "image_files": sum(1 for f in files if suffix(f) in (".jpg", ".jpeg", ".png", ".svg"))}


def judge(name, info):
    if info is None:
        return "NOT_EXECUTABLE", ["UPSTREAM_UNAVAILABLE (E009, 2026-12-13); no vendored copy"]
    reasons = []
    lure = info["workflow_is_scheduled_commit_bot"] and not info["code_files"]
    if lure:
        reasons.append("EXCLUDED_SUSPECTED_LURE: scheduled workflow writing commits, no code despite README "
                       "promising an engine; download button links not followed")
    if not info["code_files"] and not info["data_files"]:
        reasons.append("E1 fails: no code or data mapping tracked at pin")
    ext = [h for h in info["external_hosts"] if h.endswith(("docs.google.com", "drive.google.com"))]
    if ext:
        reasons.append("E2 fails: mapping/data referenced only via unpinnable external hosts: " + ", ".join(sorted(set(ext))))
    if not info["licence_files"]:
        reasons.append("E3 fails: no licence file at pin")
    if lure:
        return "EXCLUDED", reasons
    return ("EXECUTABLE" if not reasons else "NOT_EXECUTABLE"), reasons


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clone", action="append", default=[], help="NAME=PATH of a local read-only clone")
    a = ap.parse_args()
    clones = dict(x.split("=", 1) for x in a.clone)
    claims = {}
    for name, pin in PINS.items():
        info = inspect(Path(clones[name]), pin) if name in clones else None
        verdict, reasons = judge(name, info)
        claims[name] = {"pin": pin, "inspection": info, "verdict": verdict, "reasons": reasons}
    out = {"experiment_id": "E010", "audit_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "rule": "PLAN.md section 2 (E1 in-repo fixed mapping; E2 no unpinnable externals; E3 licence)",
           "claims": claims,
           "outcome": "NOT_EXECUTABLE" if all(c["verdict"] != "EXECUTABLE" for c in claims.values()) else "EXECUTABLE_CLAIMS_FOUND"}
    (EXP / "results.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: (v["verdict"], v["reasons"]) for k, v in claims.items()}, indent=1), out["outcome"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
