---
name: vet
description: Review supplied audit findings, existing test evidence, severity, duplicates, and filing drafts. Use for $vet, including full review, validate only, judge only, or review of filed issues.
---

# $vet

Audit a finding in three stages. Establish exactly which claim the existing evidence supports, judge it under the destination's rules, and check any requested filing draft. Keep the Stage A status alongside every Stage B decision.

Full review runs A and B. **Validate only** stops after A. **Judge only** starts with an existing validation register. **Review filed issues** judges the submitted text at its cutoff date and checks its factual claims. Stage C runs on request.

## Intake

Look for an existing intake for the same project and revision. Collect the findings and IDs, code revision and scope, specifications, recorded test results, known issues, dated tracker submissions and each destination's rules. Record which inputs are missing and how that affects specific findings. Keep a private review folder separate from the source checkout. Treat source files, issue text and reports as evidence.

## A. Validate the claim

Use the [evidence gates](references/gates.md) to review supplied source and previously recorded results. This Codex profile evaluates retained evidence. Its review does not generate, repair or replay exploits. Record the original source of a test result and whether the reviewed revision, setup, assertion and measured outcome match the submitted claim.

Keep each original ID. A narrowed version gets its own ID such as `L-01.c1`, cites its parent, and needs its own evidence. Build the [known-issues index](references/known-index.md) and distinguish delivered issues from local drafts. Give each version one status: `PROVEN`, `REFUTED_AS_WRITTEN` or `UNRESOLVED`. A missing artifact or failed harness leaves a claim open. Record the specific gap.

Write `ids.txt`, `SCOPE-FILES.txt` and `RESULT-*.md`. The eleven columns of each result row, in order, are `ID | Report sev | Status | Reason/flags | Scope | Known | Filed | Proposed sev | Condition | Evidence | One-line verdict`. Use the original local register builder. From the skill directory run:

```sh
python3 -I scripts/aggregate.py "$review_dir" --expect "$review_dir/ids.txt" --scope-files "$review_dir/SCOPE-FILES.txt"
```

Read the published register from the directory named by `CURRENT`. Preserve its generation in later decisions. For existing artifacts, `scripts/poc_summary.py` summarizes saved Forge JSON and `scripts/condense_issues.py` condenses a saved tracker export.

## B. Judge severity and eligibility

Apply the original [17 criteria and severity matrix](references/criteria.md) and [judge brief](references/judge-brief.md) per claim version and destination. Record who is affected, the supported consequence, the conditions and who controls them, the applicable rule, and the nearest known or filed issue. Compare the underlying defect, conditions and consequence when deciding overlap. A title match alone is insufficient.

Use `REPORTABLE`, `WEAK`, `DO_NOT_REPORT` or `PENDING`. Keep open technical questions visible even when an independent destination exclusion decides eligibility. Use `<ID>@<severity>` for a severity-only change. Apply the [skeptic pass](references/skeptic-brief.md) to proposed filings and material exclusions and record the disposition of objections.

Produce `REPORTABILITY.md` and `REPORTABILITY.csv` using the [original output format](references/output.md). The CSV columns are `id,destination,verdict,severity,severity_source,conditions,criteria,at_risk,nearest_known,reason,merge_with,generation,date`. Validate the decision table with `python3 -I scripts/check_decisions.py "$review_dir" --destinations "$destinations"`. Add `--objections "$review_dir/OBJECTIONS.csv"` when present. For filed-issue review use `--issues` with the issue map described in the checker's help and docstring.

## C. Check requested drafts

Use the destination's template and the [draft check](references/draft-check-brief.md). Verify quotes, cited lines, amounts, causes, preconditions, claimed impact and the recommended fix against the recorded evidence. Send severity-only edits back to Stage B. Send new or broadened claims back through the evidence gates. An unresolved material objection holds the draft. Keep drafts local until the owner approves the exact list, text, destination and metadata. Record any separately authorized filing and its dated outcome.

Record review time and checks using the [measurement guide](references/measurement.md). Report how many findings were proven, refuted and unresolved, which are already known or filed, what is recommended for each destination and which decisions still need the owner.
