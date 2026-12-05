# Reportability criteria

Governing rules first, then seventeen criteria that lower a finding's severity or, in the narrow cases listed, keep it
out of the filing list, then how Stage A flags feed in, the saves, a generic severity matrix, and worked patterns. Name
criteria by number.

## Contents
0. Governing rules, verdicts, routing, destinations and severity source (read first)
1. Criteria (1-17)
2. Stage A flags in Stage B
3. Saves
4. Generic severity matrix
5. Worked reasoning patterns

## 0. Governing rules, verdicts and routing

**Rule A: the Informational floor.** A validated finding that shows a real discrepancy is at least REPORTABLE at
Informational, however small its impact. A discrepancy is any place where the code differs from what it, its NatSpec,
its events, its views, its documentation, its specification or its intended behaviour say. Low impact lowers the
severity; it never removes the finding. A wrong view, an event that misleads, a stale figure, a comment that describes
the opposite of the code, rounding dust and hardening gaps with a concrete deviation are Informational issues, not
"not reportable". DO_NOT_REPORT is not a severity level below Informational.

**Rule B: harm in the normal flow counts.** When a user reaches the harm by using the protocol the way it is meant to be
used (holding a position in a smart-contract wallet, claiming normally, following the documented sequence), the
behaviour is unintended and the finding is an issue, even if the user "chose" that setup. Judge it at its impact.
To decide whether a harm that looks self-inflicted is in the normal flow, answer two questions:
1. Would a reasonable user or integrator do this in ordinary use? If yes, it is the normal flow: judge it at its impact.
2. If not, did the code skip a cheap, customary protection against exactly this mistake (a two-step transfer, a
   recipient argument, a rescue function, a check against its own address or against an address with no code)? If yes,
   the finding is Informational (criterion 1). Name the obligation the code breaks (its own comment, a documented
   promise, the customary standard for that action); the Informational floor applies only to an established
   discrepancy. If adding the protection would give a role a new power over users' assets (a rescue function that can
   move deposits) and nothing promises it, there is no defect: DO_NOT_REPORT (1), with the idea recorded separately as
   design advice when the owner wants it. A documented fee, deadline or restriction the user accepted is not a mistake.
If both answers are no, it is a pure user error with no code defect: DO_NOT_REPORT (1), since Rule A has no discrepancy
to hold on to.

**What each verdict means.** A verdict is about one claim version (the finding as written, or a linked narrowed
version such as `L-12.c1`) and one destination (the tracker or report it would go to):
- **REPORTABLE**: this exact version is established and eligible for this destination, and is ready with the actor,
  conditions, consequence and severity as written.
- **WEAK**: an established, eligible finding exists, but a named substantial edit is needed (a lower severity, a
  narrower claim, a cut sub-case). Record the edit and the level it would then have; the edited version is judged again.
- **DO_NOT_REPORT**: a documented reason this case is not filed at this destination (one of the reasons below).
- **PENDING**: evidence or a rule decision is missing (an unresolved premise, an unanswered precedence or destination
  question, a known-issue match that is not settled). PENDING is a state of the work, not a final verdict: name what
  would settle it. A lower severity never settles a missing proof.
Two judges who agree that a filed Medium is really a Low therefore give the same instruction: WEAK for the Medium
version, REPORTABLE for the Low version. Label a version whose only change is the severity `<ID>@<severity>`
(`M-03@Low`); `<ID>.c1` is reserved for a narrowed claim with its own Stage A evidence.

**Routing: when known, conditional and at_risk allow a route.** Stage A status is never changed here; it travels with
every verdict. For each claim version and destination, apply these steps in order and stop at the first that decides:

1. **Eligibility at the destination.** A binding exclusion of the class, a final scope exclusion (after criterion 17),
   full known coverage (a dated source covering this version or deployment class, the same broken obligation, the
   material conditions and the consequence) or a full prior filing of the same claim: DO_NOT_REPORT for that
   destination, with the quote. Record any open technical question beside it (an UNRESOLVED status stays visible).
   Goes to the skeptic as a material exclusion when the finding is Low or higher.
2. **Refuted.** Stage A REFUTED_AS_WRITTEN: DO_NOT_REPORT.
3. **Open.** Stage A UNRESOLVED (any reason, including `decisive_condition_assumed` and `cheat_required`), disputed or
   unsettled known coverage, or an unresolved policy question: PENDING, naming what would settle it. If the
   established part is worth filing, a linked narrowed version (`<ID>.c1`) that states the condition needs its own
   Stage A evidence and gets its own verdict.
4. **Established and eligible.** Only now WEAK or REPORTABLE. Partly known: judge the uncovered part (frequency,
   affected users, size, new consequence) and say what is new. `conditional`: only within the stated condition, which
   appears in the title or the first sentence of the impact; criterion 4 sets the level when the condition is an
   outside behaviour no source shows to occur. `depends_on_stand_in`: the level cannot exceed what the real component
   is shown to do. A fixed item that reappears is a regression, judged normally.
5. **Level.** Then the severity: an exact level in the destination's rules sets it; otherwise the criteria and the
   generic matrix, bounded by a floor (the higher of the two) or a ceiling (the lower).

**Binding rules and the owner's preference.** A destination's exclusion binds unless an authorized party amended it
for this engagement; record who, when and the exact amendment. Then the class is eligible, and the verdict carries
`at_risk: <original rule and quote>` because a third party may still apply the unamended rule. Without an authorized
amendment, an owner who wants to file anyway is recorded as an owner preference beside DO_NOT_REPORT, never turned
into REPORTABLE. Every verified discrepancy stays in the owner's private list with its own recommendation.

**When DO_NOT_REPORT applies.** Only for these reasons, each named in the verdict:
- the claim is not true: refuted (Stage A REFUTED_AS_WRITTEN), or only in hypothetical code (7);
- a pure user error outside the normal flow where the code skipped no customary protection (1, Rule B);
- out of scope (15, 17), or excluded by the rules of the destination in question (routing table);
- a known or accepted issue under the documentation (8);
- already filed with the same root cause, or an extra copy of a split finding (14);
- no discrepancy at all: the code does exactly what it documents and intends, and the finding only restates the design
  or the trust model, describes documented fair competition or an explicitly excluded token behaviour (8; also 4, 10);
- its decisive premise conflicts with an owner-stated fact (5).
Everything else is REPORTABLE, WEAK or PENDING, with a severity where one applies.

**Destinations and precedence.** The owner's rules (Rules A and B) decide what belongs in the owner's own list: every
verified discrepancy is kept there, with a private recommendation. Eligibility for each destination (a client tracker,
a contest, a report) follows that destination's effective rules, recorded at intake with their source and date. Tell
apart five kinds of rule: an explicit exclusion (settles eligibility for that destination), an exact level (sets it), a
floor, a ceiling (bounds an otherwise justified level) and delegated judgment (the criteria decide). "Discouraged" is
not "excluded". When the owner is entitled to change a private engagement's rules and says so, record the change and
its date; that is the only way an exclusion stops applying. Apply the same reading to every judge and every batch, and
never resolve a conflict silently.

**Severity source.** An exact level in the destination's rules sets the level. Otherwise criteria that name a level
(1, 4, 9, 16) set it, and the generic matrix in section 4 covers the impact the criteria leave open; a floor or a
ceiling in the destination's rules then bounds that level. Say in the reason which source set the level ("exact
level", or "criterion N / matrix, bounded by <floor or ceiling>").

**Count each fact once.** One precondition (an admin step, an external event, a safeguard) lowers likelihood or
severity once, whether it appears in a criterion, a flag or the matrix's likelihood column. If several touch the same
fact, pick the one that fits best and name it; do not stack them.

**Which severity counts for thresholds.** Where these files say "Low or higher" or "Medium or higher" before a judge has
rated the finding (skeptic selection, the fix gate), use the higher of the report's severity (either source) and the
validator's proposed severity.

**Document hierarchy.** When documents disagree (whitepaper, README, known-issues list, deployment notes, NatSpec, code
comments), the disagreement is itself an Informational discrepancy. For "intended" and "known" rulings, rely on the
most authoritative user-facing source; when the audit's rules rank sources, use their ranking and cite it.

**Owner facts against client evidence.** When an owner-stated fact contradicts evidence the client has accepted (an
acknowledged or fixed finding that rests on the opposite premise), show the conflict to the owner before applying the
fact, and say in every affected verdict that it rests on the owner's statement.

## 1. Criteria

**1. Harm only outside the normal flow.** The only person who loses acted clearly outside any reasonable use (Rule B,
question 1 answered no): sent tokens straight to a contract by mistake, called a function the docs say never to call,
configured their own account absurdly.
Effect: Informational when the code skipped a cheap, customary protection (Rule B, question 2); DO_NOT_REPORT (1) when
it did not. The victim's own mistake alone never decides; the missing protection does. If a destination's rules
exclude victim-only harm, follow the routing table for that destination.

**2. Nobody is harmed.** The "attacker" only pays or donates, or the victim must act irrationally.
Effect: Informational when the behaviour still departs from the docs or intent (Rule A); DO_NOT_REPORT only when there
is no discrepancy at all.

**3. Trusted-actor mistake or absurd parameter.** It needs the trusted owner or admin to err or act against their own
protocol, or a parameter nobody would set.
Effect: apply the trusted-actor downgrade, usually Low or Informational. Then look at the safeguards on that exact path
and count their effect once (no automatic extra level):
- a mandatory check that blocks the action before any harm (a script assertion or an on-chain check that reverts)
  changes reachability: if it always runs on the only path, the harm needs another path; find it or say it is absent;
- a documented but voluntary procedure (a checklist, a runbook) lowers likelihood, already part of the trusted-actor
  downgrade unless the actor must bypass a step that is otherwise automatic;
- an alarm or check after the harm only helps detection; it lowers nothing when the loss is already irreversible.
Cite the safeguard. It stays higher when the docs promise users a protection the code does not give, or when an honest
mistake causes irreversible user loss. DO_NOT_REPORT only when it merely restates the documented trust model.

**4. Token, dependency or environment outside the model.** It needs fee-on-transfer, rebasing, callback, blacklist,
burn-and-reissue or migration behaviour, a misbehaving dependency, or an assumption about wallets, bridges, clients or
issuers, when the docs say the token is standard, the dependency is trusted, or nothing shows the behaviour exists.
Effect: when the finding states the behaviour as a condition (PROVEN `conditional`), Informational (hardening) at most
until a source shows the behaviour occurs. When it states the behaviour as fact without a source, Stage A has it
UNRESOLVED `decisive_condition_assumed`, so the original is PENDING (routing table) and only a linked conditional
version can be judged. DO_NOT_REPORT (8) only when the docs explicitly exclude that behaviour and the finding adds
nothing. Check environment premises stated as fact: an address with no code today may receive code later (a wallet
deployed at a predictable address), a public RPC may simulate differently from a local node.

**5. Non-credible chain events.** It needs a sequencer down for days, an L2 reorg, a base fee jump the docs handle, or
similar. Some contests accept a class with a severity cap.
Effect: follow the contest rules (respect the cap); without a rule, downgrade the likelihood. An owner-stated fact about
the chain overrides the finding's assumption: if the owner says the component the finding needs to fail does not exist
or cannot halt, the premise fails and the verdict is DO_NOT_REPORT, unless the finding shows another credible way the
same state arises. Say that the verdict rests on the owner's statement; conflicting client evidence goes to the owner
first (section 0).

**6. Absurd time scales or a chain of unlikely events.** Years of waiting, an outage of many hours at a precise moment,
several independent rare events at once.
Effect: lower the likelihood (and so the matrix severity), often to Low or Informational. Not a reason for
DO_NOT_REPORT by itself.

**7. Hypothetical code.** "If the team later adds X", or an integration that does not exist and is not planned.
Effect: DO_NOT_REPORT, unless the existing code or its documentation invites exactly that addition (an interface or
comment meant for new implementations); then the discrepancy is Informational.

**8. Design, trust model or known issue restated.** The documented behaviour described as a bug, the trust model
restated, or a known issue under a new name.
Effect: DO_NOT_REPORT, under these tests:
- *Intended design* holds only when both the behaviour and its consequence are documented (quote file:line) and no
  user-facing document promises the opposite. "Looks deliberate" without a quote is not enough. A code comment that
  documents the behaviour while the whitepaper or README promises otherwise is an Informational discrepancy, not
  intended. A deliberate choice whose consequence is not documented (a pinned address that later blocks a function)
  stays a finding. A written promise that holds only if the owner acts a certain way is a trust-model and severity
  question (criterion 3), not intended design.
- *Known* is matched through the known-issues index. A match by name, formula or copied code only finds possible
  coverage. The finding is fully known only when a dated source covers this version or deployment class, the same
  broken obligation, the material conditions and the consequence. Old names map through the recorded renames; for a
  "partly fixed" item, the cases the source lists as remaining are accepted. Code copied into a new context can change
  frequency, affected users or size: what the old acknowledgment does not cover is partly known, and the new part is
  judged on its merits. Disputed, fixed and regressed items are not "known" (routing table).
- *Trust model restated*: "the owner can upgrade" with no discrepancy. If the docs promise a timelock, a limit or
  finality the code does not have, it is a discrepancy (criterion 3 sets the level).

**9. Cosmetic, view-only, dust, gas, or hardening.** NatSpec or comment errors, events, a view nothing on chain reads,
rounding dust, gas-only harm, a missing check with a concrete deviation but no shown loss.
Effect: REPORTABLE, at Informational unless the audit's rules name another level (section 0, severity source). Higher
when an on-chain caller or a documented integration acts on the wrong value, or when a harmed outside service shows
more than a wrong figure. If a destination's rules exclude the class, follow the routing table.

**10. Fair competition described as harm.** First-come-first-served in a fair auction, open purchases, ordinary price
discovery.
Effect: DO_NOT_REPORT when the mechanism works exactly as documented; REPORTABLE (often Low or Informational) when it
breaks a stated fairness rule or departs from the docs.

**11. Uneconomic or irrational attack.** Costs more than it gains; expensive griefing for little effect; MEV or
front-running on a centralized first-come-first-served sequencer.
Effect: lower the likelihood (and so the matrix severity); cheap griefing that blocks many users stays at its impact.

**12. Inflated impact.** The text claims "forever", "the whole pool" or "drains" while the PoC shows less, or a pause,
upgrade, admin fix or expiry repairs it.
Effect: downgrade to what the PoC shows. The version as written is WEAK whenever its severity or claimed extent must
change (section 0); the corrected version (`<ID>@<severity>` or a narrowed `<ID>.c1`) is REPORTABLE at the new level.
Wording-only fixes need nothing.

**13. Reached only with a cheat.** The PoC writes storage, replaces code or mocks a call on an in-scope contract to reach
a state no real path reaches.
Effect: Stage A records it as UNRESOLVED `cheat_required`, so the original is PENDING (routing table) until a real path
is shown; say which state the cheat created and what real path would reach it.

**14. Splitting.** One root cause and one fix filed as several issues, in any tracker or within the same filing batch.
Effect: merge into one issue; the extra copies are DO_NOT_REPORT as separate filings. Same root cause means the same
defect removed by one change: one edit in one place, a shared helper or modifier, or the same one-line edit repeated
where the destination's rules group repeated instances. Separate code that needs separate fixes stays separate even
when the pattern repeats. A partial overlap (one paragraph of one issue repeats another) is fixed in
the draft, not by a separate filing.

**15. Contest rules.** Outside the scope list, on the known-issues list, excluded by a rule (centralization, off-chain,
scripts, front ends), or above a severity cap.
Effect: out of scope and known: DO_NOT_REPORT. An exclusion, an exact level, a floor or a ceiling: the routing table
(section 0). A failed proof is not "impossible" (send the factual dispute back to Stage A), a shared patch is not a
duplicate (separate the covered part), and a preference is not an eligibility rule.

**16. Deploy, upgrade and migration scripts.** The finding lives in an in-scope script.
Effect: first establish the deviation (what the script does against what it, its comments or the deployment notes
say it should do); without one there is nothing to report. When the worst case is one reverted operator transaction
and a retry, Informational. For a one-shot script that has already run, establish three things before choosing a
level: whether its run left a wrong state that still exists
(judge that state at its impact, since fixing the script does not repair it), whether reuse is promised or planned
(judge a future run normally), and whether users lost anything. If none holds, Informational, saying that it already
ran. Higher when the script can deploy or leave a live system misconfigured in a way its own checks do not catch and
users lose.

**17. Root cause outside the scope.** Apply it before the scope label is final: Stage A lists proven rows with
`out_of_scope_root_cause` separately so this check happens before they are excluded. The defect sits in an
out-of-scope file and only its effect is seen through in-scope code.
Effect: decide by the agreed scope and by what the in-scope component promises at its boundary, not by where a patch
could be written. Count it when the in-scope code breaks its own documented behaviour or a protection it promises (or
the scope statement makes it responsible for), even if the best fix lies outside. When the in-scope code does exactly
what it documents and promises nothing about the outside behaviour, it is out of scope: DO_NOT_REPORT, or
Informational if the owner wants it noted.

## 2. Stage A flags in Stage B

Read each finding's Stage A flags and apply them before choosing a level:

| Flag | Effect in Stage B |
|---|---|
| `conditional` | Judge within the stated condition; if the condition is an external behaviour nothing documents, criterion 4. |
| `decisive_condition_assumed` (an UNRESOLVED reason) | The original claim is PENDING; only a linked narrowed version with its own evidence can be judged (routing table). |
| `poc_replaced` | The report's PoC failed a gate; the validator's test is the evidence and is the one to file. |
| `depends_on_stand_in` | The level cannot exceed what the real component is shown to do; say which behaviour is assumed. |
| `privileged_precondition` | Criterion 3. |
| `depends_on_assumed_config` | Criterion 6 unless the configuration is the deployed or documented one (a save). |
| `fix_gate_waived` / `fix_gate_inconclusive` | Check that the cause was still shown (cause check); the draft must not name lines it did not show. |
| `out_of_scope_root_cause` | Criterion 17. |
| `entitlement_from_normal_path` | The entitlement comes from the normal path on the same harness, not a cited rule; say so in the text. No level change. |
| `survives_project_fix` | A residual observation after a project fix. Compare it with the prior submission and the deployed fix before classifying it as failed remediation (the same claim, still open), a regression or a new claim. |
| `bound_open` | The claimed amount or extent has an upper bound that was not measured; claim only the measured part (criterion 12). |
| `partly known` / `partly filed` | Judge only the new part. |

## 3. Saves

A save raises a finding's severity or keeps it from being downgraded. Name it in the reason when it decides the verdict.

- **Irreversible loss to users other than the actor**, with no pause, upgrade or admin path that repairs it.
- **Many users affected**, or a core flow (deposit, withdraw, claim, sale) blocked for everyone.
- **Cheap for the attacker**: permissionless, low capital, repeatable.
- **Realistic configuration**: the precondition is the deployed or documented setup, not an edge value.
- **Normal user flow**: the user reaches the harm doing what the protocol expects (Rule B).
- **A stated promise broken**: the docs, the whitepaper or the code's own comment promise something the code does not do.
- **The contest rules accept the class explicitly** (within their cap).

## 4. Generic severity matrix

Use when the destination's rules give no level for the case, and say so in the reason. "High impact" means a material
loss under the destination's rules or, without one, a loss users would not shrug off; dust is never High.

| Impact \ Likelihood | High (anyone, no prerequisites) | Medium (specific conditions) | Low (unlikely setup) |
|---|---|---|---|
| High (direct loss or permanent lock of user funds) | Critical | High | Medium |
| Medium (conditional loss, protocol breakage) | High | Medium | Low |
| Low (wrong data that a caller or integration acts on, small or bounded loss) | Medium | Low | Low |
| None (discrepancy without loss) | Informational | Informational | Informational |

A trusted-actor precondition is handled only by criterion 3 (or by criterion 8 when it only restates the trust model):
rate likelihood here as if the actor acts, and do not downgrade again. A view nothing reads is criterion 9, not this
matrix. A real discrepancy never falls below Informational.

## 5. Worked reasoning patterns

Generic shapes, not answers. Use them to calibrate.

- *"An admin setter has no upper bound, and a huge value freezes the auction."* Trusted actor plus absurd parameter (3),
  repaired by setting a sane value (12): Low or Informational. Higher if the freeze cannot be undone. If the deploy
  script always asserts the value on the only path, the harm needs another path: find it or say it is absent.
- *"Tokens sent directly to the contract are stuck."* Outside the normal flow (1), and the code has no rescue function:
  Informational.
- *"A position held by a smart-contract wallet that cannot receive ETH can never claim its payout."* Holding through a
  contract wallet is a normal flow (Rule B): an issue at its impact, typically Low, more if many such holders exist.
- *"A role can be handed to a mistyped address in one step."* Not ordinary use (Rule B, question 1), but a two-step
  transfer is the customary protection (question 2): Informational.
- *"The first depositor can inflate the share price and round later depositors down to zero shares."* Permissionless,
  cheap, takes other users' funds (saves): REPORTABLE at its impact, unless the contract already guards the first deposit.
- *"An event emits the old value instead of the new one."* Cosmetic (9): Informational; higher if an off-chain system
  the docs name acts on that event to move funds.
- *"A view returns a wrong figure."* View-only (9): Informational; higher if an on-chain caller or a documented
  integration acts on it.
- *"The code comment explains why a window is skipped, but the whitepaper promises every window opens on schedule."*
  Documents disagree (section 0): an Informational discrepancy, not intended design.
- *"The same shortfall rule that an earlier audit acknowledged as partly fixed was copied into a new contract."* The
  copy is possible coverage (8). The cases the source lists as remaining are known when the new contract meets them
  the same way; if the copy runs more often, reaches other users or a larger amount, the difference is partly known
  and judged on its merits.
- *"The migration script fails if run twice."* It already ran once and is not reused (16): Informational.
- *"A griefer can front-run a user's permit so the user's transaction reverts."* Weak ordering claim on a centralized
  first-come-first-served sequencer (11), and the user can retry: Informational at most.
- *"The same unchecked return value appears in three functions, each fixed by the same one-line change."* Splitting (14)
  when the destination groups repeated instances: one issue listing all three locations; otherwise follow its rule.
- *"The owner can upgrade the contract and take the funds."* The trust model restated with no discrepancy (8):
  DO_NOT_REPORT. If the docs promise a timelock, a limit or finality the code does not have, it is a discrepancy:
  REPORTABLE at the level criterion 3 gives.
