# Known-issues index

Build once in Stage A step 2, before any validator starts, and give the same file to every validator, judge, skeptic and
draft checker. A known issue missed because a document used an old name or a different contract is the most common way
a "new" finding turns out to be accepted already.

## Sources to read
- The README's known-issues section and every document it points to (acknowledged findings, known-issues and design
  notes, economic reviews, deployment notes).
- Prior audit reports, or the client's summary of them. A blanket statement such as "everything in report X is known"
  makes every finding of report X part of the list: read that report, or its summary, and index its items.
- Developer reactions on the trackers (fixed, acknowledged, won't fix): `CLIENT-RESPONSES.md` if the owner has one.
- Code comments that explicitly accept a behaviour ("on purpose", "by design", "accepted"), as `known` only when no
  more authoritative user-facing document promises otherwise (criteria section 0, document hierarchy).

## Renames
Documents often keep the names a contract, role or concept had when they were written. Search the README, changelogs
and commit messages for renames and record them, so every lookup uses both names:

| Old name | Current name | Source |
|---|---|---|

## Index
One row per acknowledged item:

| ID | Source (file:line, date) | Version or deployment class | Contract / function (current names) | Broken obligation and mechanism | Conditions accepted | Consequence covered | Status | Cases still open |
|---|---|---|---|---|---|---|---|---|

- **Status**: acknowledged, partly fixed, won't fix, fixed, disputed, regressed. Only acknowledged, partly fixed (its
  accepted cases) and won't fix make a finding known. A fixed item that reappears is a regression; a disputed one is
  PENDING for the owner.
- **Conditions accepted / consequence covered**: what the source actually accepts. An acknowledgment of dust at one
  exit does not cover the same rounding run on every accrual, and a "low impact" acceptance does not cover a larger loss.
- **Copied code**: when a newer contract copies the logic of an indexed contract (same rule, same formula, same order of
  operations), add a row for the copy that points to the original item and marks it `possible coverage`. The copy is
  known only for the cases where the version, conditions and consequence match; a change in frequency, affected users
  or size is a new part.

## How to match
- Match by mechanism and root cause, never by contract name or title alone. A match by name, formula or copied code is
  a lead, not a ruling.
- Decide coverage separately for each claim version, reusing the source rather than an earlier ruling. Record one of
  four values: `no` (none), `partly known: <ID>, new: <what>` (partial: the covered obligation, conditions and
  consequence, and the remainder), `known: <ID>` (full: the row covers the version or deployment class, the broken
  obligation, the material conditions and the consequence) or `disputed: <ID>` (the source is disputed, or coverage
  cannot be settled from it). Disputed findings stay visible and PENDING; they are never dropped as known.
- Every `known` that removes a Low-or-higher finding before Stage B is listed for the skeptic pass with its quote.
- Every REPORTABLE verdict names the nearest index row that was checked and why it does not cover the finding
  (`nearest known: <ID>, differs because ...`), or "none close".
