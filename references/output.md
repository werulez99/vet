# Vet: <set name>, <date>
Inputs used (with dates or hashes): <findings>, <scope>, <known-issues index and its sources>, <destinations and their
rules>, <owner choices per destination>, <tracker snapshots>, <owner facts>, <register generation>.
Missing: <list or "none">.

## Stage A summary
<counts per status; corrections made and inputs that changed; limits (no judge rounds, forks at latest block, unread
documents, cause checks not run)>

## Verdicts
| ID (version) | Status | Destination | Verdict | Judge severity | Severity source | Conditions | Criteria | At risk under | Nearest known | Reason (one line) | Merge with |

## Skeptic pass
<objections on accepted verdicts and on exclusions: accepted, rejected (with the reason) and left open for the owner>

## Pending
<each PENDING item and what evidence or decision would settle it>

## Medium and higher, in depth
<loser and asset, preconditions, the strongest objection and whether it holds, expected severity>

## Recommended filing list
<numbered, in filing order: what to file, which findings merge, severity to claim, the one change the draft needs>

## Why not reportable: detailed explanations
### <ID>: <short title> — <WEAK | DO_NOT_REPORT | PENDING>
- **What it claims**: in plain words.
- **What the PoC actually shows**: the measured result with numbers, and the state it needed.
- **Why a judge would reject or downgrade it**: each criterion by number with concrete evidence (the precondition and who
  controls it, the doc or known-issue line with file:line, the repair path, cost against gain, the owner fact, the
  tracker issue that already covers it).
- **What would make it reportable**: the change that would save it, or "nothing".
