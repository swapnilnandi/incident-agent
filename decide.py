#!/usr/bin/env python3
"""Human approval gate. Records a decision. It never applies any change (no executor exists)."""
import sys as _s
for _x in (_s.stdout, _s.stderr):
    getattr(_x, 'reconfigure', lambda **k: None)(encoding='utf-8', errors='replace')
import json, pathlib, sys, datetime

import re
def record(incident, decision, comment="", reviewer="engineer"):
    if not re.fullmatch(r"[A-Za-z0-9_.-]{1,80}", incident) or ".." in incident:
        raise SystemExit("Invalid incident ID")
    pkg = pathlib.Path("outputs") / f"{incident}.json"
    data = json.loads(pkg.read_text(encoding="utf-8"))
    entry = {"incident": incident, "decision": decision, "comment": comment, "reviewer": reviewer,
             "package_sha256": data["package_sha256"], "time": datetime.datetime.now().isoformat(timespec="seconds"),
             "change_applied": False}
    with open("outputs/decisions.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry

if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[2] not in ("approve", "reject", "send_back"):
        sys.exit("usage: python decide.py INCIDENT approve|reject|send_back [comment]")
    if not (pathlib.Path("outputs") / f"{sys.argv[1]}.json").exists():
        sys.exit(f"No approval package for {sys.argv[1]!r}. Run python run.py first, or check the incident ID.")
    e = record(sys.argv[1], sys.argv[2], " ".join(sys.argv[3:]))
    print(json.dumps(e, indent=2))
    print("Decision recorded. The agent applied no change and has no way to do so.")
