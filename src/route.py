"""Simulated lead router. Standard library only. Usage: python src/route.py [input.csv] [output.csv]"""
import csv, re, sys

FIELDS = ["event_id", "lead_id", "segment", "status", "attempt"]
OWNERS = {"Small business": "SMB Sales Rep", "Mid-market": "Mid-market Account Executive",
          "Enterprise": "Enterprise Account Manager"}
STATUSES = {"open", "pending", "closed"}
MAX_ATTEMPT = 3

def errors_for(row, seen):
    errors = [f"missing {f}" for f in FIELDS if not (row.get(f) or "").strip()]
    if errors:
        return errors
    if not re.fullmatch(r"EVENT-\d{4}", row["event_id"]): errors.append("bad event_id")
    if not re.fullmatch(r"LEAD-\d{4}", row["lead_id"]): errors.append("bad lead_id")
    if row["segment"] not in OWNERS: errors.append("unknown segment")
    if row["status"] not in STATUSES: errors.append("unknown status")
    if row["attempt"] not in {str(n) for n in range(1, MAX_ATTEMPT + 1)}:
        errors.append("attempt outside 1-3")
    if row["event_id"] in seen: errors.append("duplicate event_id")
    return errors

def route(rows):
    seen, out = set(), []
    for row in rows:
        errors = errors_for(row, seen)
        seen.add(row.get("event_id"))
        if errors:
            state, owner, reason = "REJECTED", "Data Steward", "; ".join(errors)
        elif row["status"] == "closed":
            state, owner, reason = "ARCHIVED", "None", "R2: lead closed"
        elif int(row["attempt"]) == MAX_ATTEMPT:
            state, owner, reason = "ESCALATED", "Sales Manager", "R3: final attempt, still not closed"
        elif row["status"] == "open":
            state, owner, reason = "ASSIGNED", OWNERS[row["segment"]], "R4: open lead"
        else:
            state, owner, reason = "FOLLOW_UP", OWNERS[row["segment"]], "R5: pending lead"
        out.append({**{f: row.get(f, "") for f in FIELDS}, "state": state, "owner": owner, "reason": reason})
    return out

def run(src, dst):
    with open(src, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in FIELDS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("input is empty or missing columns: " + ", ".join(missing))
        rows = list(reader)
    if not rows:
        raise ValueError("input has no records")
    result = route(rows)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS + ["state", "owner", "reason"])
        w.writeheader(); w.writerows(result)
    return result

if __name__ == "__main__":
    args = sys.argv[1:]
    src = args[0] if args else "input/practice-data.csv"
    dst = args[1] if len(args) > 1 else "output/routed-leads.csv"
    from collections import Counter
    try:
        print(dict(Counter(r["state"] for r in run(src, dst))))
    except ValueError as e:
        sys.exit(f"ERROR: {e}")
