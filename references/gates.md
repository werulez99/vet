# Stage A evidence gates for Codex

Review the original claim against the supplied, pinned code and retained test evidence. A previously verified register can be an input if its scope, revision and evidence are identifiable. Record who executed the test and the provenance of the output. Findings, test names and another reviewer's verdict alone do not establish an outcome.

| Gate | What the existing record must establish |
| --- | --- |
| G1 | A recorded successful replay of the exact case at the reviewed revision. |
| G2 | The setup and helpers respect the claimed actor's permissions and admissible starting state. Identify assumptions and stand-ins. |
| G3 | The observation measures the claimed consequence against a cited entitlement or a documented normal-path comparison. For numeric claims, identify the units and independent expected value. |
| G4 | Review the recorded remediation control and normal-path results as applicable. Preserve a documented waiver or inconclusive result and its rationale. A change that leaves the effect visible does not establish that the cited cause was irrelevant. |
| G5 | Decisive environment, configuration and historical-state claims are supported by evidence for the relevant deployment and time. Carry an explicit condition into the verdict. |

Use `PROVEN` for the supported claim when the applicable gates are met. Preserve an authoritative supplied result's flags, condition and limits. Use `REFUTED_AS_WRITTEN` for a decisive counterexample to a universal claim, coverage of the relevant domain for an existential claim, or compiled evidence that a specifically required declaration is absent. A missing symbol alone cannot refute a general reachability claim. Name the refuted premise and the covered states.

Use `UNRESOLVED` for an evidence gap. Record the reason using the register's vocabulary, for example `impact_not_shown`, `states_not_covered`, `cause_not_established`, `harness_failure` or `decisive_condition_assumed`. Identify the missing evidence and retain the original claim. An independently evidenced narrower claim may receive its own row. Scope, known coverage, duplication and destination severity are separate fields.
