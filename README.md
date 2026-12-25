# SWYNEX Task 1: Map Workflow (Simulated Lead Routing)

All data is synthetic. No credentials, real customers or external systems are used.

![Workflow map](docs/workflow-map.png)

## Run
Python 3.8+, no packages to install. From the project folder:

    python src/route.py
    python src/validate.py

## Files
| Path | Contents |
|---|---|
| input/ | Supplied practice data and data dictionary, unchanged |
| output/routed-leads.csv | Routed result for all 24 records |
| docs/ | Workflow map (Markdown/Mermaid, PNG, Graphviz source) |
| src/ | Router and validation script |
| validation/ | Original template, filled results, test log |

## Steps
Profiled the input (24 records, 5 fields, no missing values, no duplicate IDs), defined states and owner rules, implemented them, then compared observed results with expected values.

## Assumptions and decisions
- Allowed values (3 segments, 3 statuses, attempt 1-3) are taken from what appears in the practice data.
- Attempt 3 is treated as the final attempt, so unclosed leads are escalated.
- Closed is checked before attempt, so a closed lead is never escalated.
- Owners are fictional role names.
- Invalid records are kept and flagged; missing values are never filled in.

## Limitations
- Batch CSV processing only; no APIs or webhooks (Task 2).
- Duplicate detection covers event_id within one file; persistent deduplication and retries are Task 3.
- No load balancing between multiple people in the same role.
- The rules are my own design and have not been confirmed by a business owner.
