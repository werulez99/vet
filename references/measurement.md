# Measuring whether /vet is right, and whether each check pays for itself

Agreement between models that read the same inputs is not accuracy, and developer responses cover only what was filed.
This file says what to record on every run, and how to compare revisions honestly. `scripts/measure.py` computes the
numbers.

## Record on every run (cheap, always)
- `TIMING.csv`: `run, revision, stage, agent_minutes, owner_minutes` for intake, Stage A, Stage B, skeptic, draft
  check, filing. Owner minutes include reading the explanations and settling PENDING and open objections.
- `CHECKS.csv`: one row per added check per run: `run, revision, check, items, changes, changes_confirmed,
  changes_rejected, minutes`. The checks are `cause_check`, `positive_controls`, `known_index`, `skeptic`,
  `draft_check`, `check_decisions`. A change is a status, verdict, severity or text change the check caused; it is
  confirmed or rejected when the owner, a later stage or a developer response settles it, and stays unsettled until then.
- `DEFECTS.csv`: one row per factual defect in a draft or filed text: `run, revision, issue, defect, found_at`
  (`draft_check`, `skeptic`, `owner`, `after_filing`), each defect once, at the stage that first found it.
- Human rescues: when the owner or a reviewer corrects a decision the pipeline got wrong, log it in `CHECKS.csv` as
  check `owner`, so a successful rescue is visible when deciding whether the next revision is needed.
- Keep the as-of decision for every finding (status, verdict, severity, date) frozen in `REPORTABILITY.csv`; later
  facts go into new dated fields, never over the original.

## Compare revisions (when deciding whether to keep or change a rule)
1. **Held-out material.** Use projects and root-cause families the revision was not designed on. Cases used to design a
   rule are regression tests, not evidence that the rule works.
2. **Fixed destination and rules.** Decide the destination and its rules before the run.
3. **Stratified sample with blind adjudication.** An experienced auditor, who has not seen the /vet verdicts, decides
   for a sample that includes filed findings, Stage B rejections, findings removed before Stage B (known, out of scope),
   PENDING and unfiled ones: is the exact claim true, should it be filed at this destination, at what severity.
   "Cannot be determined from the material" is an allowed answer and stays in the denominator.
4. **Same budget.** Run the old revision, the new revision and a short human-only review with the same time.
5. **Write the adjudication** to `ADJUDICATION.csv` (format in `scripts/measure.py`, with stratum and, for population
   estimates, inclusion weights) and run the script with `--run` or `--revision` to keep runs apart.

## What to look at
Every rate comes three ways: wrong among decided cases, and the lower and upper bound over the whole group (unknown
outcomes counted as right, then as wrong). A low error rate with many unknowns is not accuracy. Material findings
wrongly rejected and material findings still open at the cutoff are reported separately: the first is a miss, the
second an unfinished decision.

- Stage A: wrong PROVEN, wrong REFUTED, the share left UNRESOLVED.
- Stage B: material misses (should be filed at Low or higher, but rejected or removed before B), wrong filing
  recommendations (REPORTABLE but should not be filed), severity agreement, PENDING share.
- Stage C: factual errors the draft check found before filing against errors found after filing.
- Cost: agent and owner minutes per stage; for each check, confirmed changes per hour and the share of its changes
  that were rejected.

## Decision rule (owner's call, with the numbers)
Keep a check when it finds confirmed material errors that the rest of the pipeline misses, at a cost the owner accepts;
simplify or drop it when its changes are mostly rejected or it finds nothing over several runs. Never judge a check by
how many objections it raises.

## Regression shapes (generic)
Before releasing a change to the rules, run the judges on these shapes and check that the verdicts follow the routing
table: a filed severity one level too high (WEAK for the original, REPORTABLE for the corrected version); a position
held through a contract wallet; a one-shot migration that already ran; a root cause outside the scope behind an
in-scope promise; a finding resting on an assumed issuer or dependency behaviour (the original stays PENDING); a
known-issue match by copied code with a different frequency; a code comment that contradicts the whitepaper.
