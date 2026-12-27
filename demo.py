#!/usr/bin/env python3
"""Live demo: python demo.py [INCIDENT_ID] [--incidents file.json]. Shows each step, then asks for the human decision."""
import sys as _s
for _x in (_s.stdout, _s.stderr):
    getattr(_x, 'reconfigure', lambda **k: None)(encoding='utf-8', errors='replace')
import json, pathlib, sys, time
import engine, remediation, report, decide
import simulator as platform
from scenarios import INCIDENTS

args = [a for a in sys.argv[1:]]
inc = INCIDENTS
if "--incidents" in args:
    i = args.index("--incidents"); inc = json.loads(pathlib.Path(args[i + 1]).read_text(encoding="utf-8")); del args[i:i + 2]
name = args[0] if args else "INC05"
server, base = platform.serve(inc)
client = platform.Client(base, name)
print(f"ALERT {name}: reading the signal (read-only)...")
result = engine.investigate(client)
for s in client.trace:
    print(f"  step {s['step']:>2}: read {s['tool']:8} {s['component'] or '':20} -> {s['returned'] if s['returned']=='object' else len(s['returned'])} record(s)")
    time.sleep(0.15)
result["method"] = "deterministic"
remediation.recommend(result, client)
out = pathlib.Path("outputs"); out.mkdir(exist_ok=True); report.write(result, client, out)
print(f"\nVERDICT {result['verdict']} | root {result['root_component']} | class {result['failure_class']} | confidence {result['confidence']} | {result['severity']}")
for line in result["causal_chain"]: print("  -", line)
print("\nRECOMMENDATION:", result["recommendation"]["action"])
for k in ("risks", "validation", "rollback"):
    print(k.upper()); [print("  -", x) for x in result["recommendation"][k]]
print("\nFull package: outputs/%s.md and .json | fingerprint %s" % (name, result["package_sha256"][:16]))
if result["missing_evidence"]:
    print("MISSING EVIDENCE"); [print("  -", x) for x in result["missing_evidence"]]
if not sys.stdin.isatty():
    print("\nNo human is at the keyboard, so NO decision was recorded. Record one with: python decide.py %s approve|reject|send_back" % name)
else:
    ans = input("\nHuman decision [approve / reject / send_back]: ").strip().lower()
    if ans in ("approve", "reject", "send_back"):
        decide.record(name, ans, "recorded in demo"); print("Recorded. The agent stops here: nothing was applied.")
    else:
        print("No valid decision entered; nothing recorded. The agent applied no change.")
server.shutdown()
