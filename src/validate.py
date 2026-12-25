"""Runs the validation cases. Expected values are fixed by hand from the rules. Usage: python src/validate.py"""
import csv, os, tempfile
from collections import Counter
from route import FIELDS, route, run

def row(**kw):
    base = dict(event_id="EVENT-9001", lead_id="LEAD-9001", segment="Enterprise", status="open", attempt="1")
    return {**base, **kw}

def normal():
    c = Counter(r["state"] for r in run("input/practice-data.csv", "output/routed-leads.csv"))
    return " ".join(f"{k}={c[k]}" for k in ["ARCHIVED", "ESCALATED", "ASSIGNED", "FOLLOW_UP", "REJECTED"])

def empty():
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "empty.csv")
        with open(p, "w") as f: f.write(",".join(FIELDS) + "\n")
        try: run(p, os.path.join(d, "out.csv")); return "no error"
        except ValueError as e: return str(e)

def one(*rows):
    r = route(list(rows))[-1]
    return f'{r["state"]} | {r["owner"]} | {r["reason"]}'

CASES = [
 ("T01", "Normal input (24 supplied records)", "ARCHIVED=9 ESCALATED=5 ASSIGNED=5 FOLLOW_UP=5 REJECTED=0", normal),
 ("T02", "Empty input (header only)", "input has no records", empty),
 ("T03", "Missing segment (synthetic)", "REJECTED | Data Steward | missing segment", lambda: one(row(segment=""))),
 ("T04", "Constraint violation: attempt=4 (synthetic)", "REJECTED | Data Steward | attempt outside 1-3", lambda: one(row(attempt="4"))),
 ("T05", "Duplicate event_id (synthetic)", "REJECTED | Data Steward | duplicate event_id", lambda: one(row(), row())),
 ("T06", "Rule order: closed at attempt 3 (synthetic)", "ARCHIVED | None | R2: lead closed", lambda: one(row(status="closed", attempt="3"))),
]

results = []
for tid, name, expected, fn in CASES:
    observed = fn()
    results.append([tid, name, expected, observed, "PASS" if observed == expected else "FAIL", "validation/test-log.txt"])
with open("validation/validation-results.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["test_id","test_case","expected","observed","pass_fail","evidence"]); w.writerows(results)
for r in results:
    print(f"{r[0]} {r[4]}  {r[1]}\n  expected: {r[2]}\n  observed: {r[3]}")
print(f"{sum(r[4]=='PASS' for r in results)}/{len(results)} passed")
