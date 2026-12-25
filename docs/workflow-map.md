# Lead routing workflow map

```mermaid
flowchart TD
  NEW[NEW: lead event] --> V{R1: record valid?}
  V -- no --> REJ[REJECTED: Data Steward]
  V -- yes --> C{R2: closed?}
  C -- yes --> ARC[ARCHIVED: no owner]
  C -- no --> A{R3: attempt = 3?}
  A -- yes --> ESC[ESCALATED: Sales Manager]
  A -- no --> S{status}
  S -- open --> ASG[ASSIGNED: segment owner]
  S -- pending --> FUP[FOLLOW_UP: segment owner]
```

## States
| State | Meaning | Owner |
|---|---|---|
| NEW | Received, not yet checked | Router |
| REJECTED | Fails a validation check | Data Steward |
| ARCHIVED | Lead closed, no action | None |
| ESCALATED | Not closed on the final attempt | Sales Manager |
| ASSIGNED | Open lead to work | Segment owner |
| FOLLOW_UP | Pending lead to chase | Segment owner |

## Owner rules (first match wins)
1. **R1** Missing field, bad ID format, unknown segment or status, attempt outside 1-3, or repeated event_id: Data Steward.
2. **R2** status = closed: no owner.
3. **R3** attempt = 3: Sales Manager.
4. **R4** status = open: segment owner.
5. **R5** status = pending: segment owner.

| Segment | Segment owner |
|---|---|
| Small business | SMB Sales Rep |
| Mid-market | Mid-market Account Executive |
| Enterprise | Enterprise Account Manager |

## Original to output
`input/practice-data.csv` → `src/route.py` → `output/routed-leads.csv` (same 5 fields, plus state, owner, reason)
