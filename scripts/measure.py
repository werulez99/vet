#!/usr/bin/env python3
"""Accuracy and cost numbers for a /vet run or a revision comparison (see references/measurement.md).

Usage: python3 -I measure.py ADJUDICATION.csv [--checks CHECKS.csv] [--timing TIMING.csv]
                             [--run RUN] [--revision REV] [--label NAME]

ADJUDICATION.csv columns (blind adjudication of a stratified sample):
  id, a_status, truth_true, verdict, truth_file, severity, truth_severity, removed_before_b, open_at_cutoff,
  stratum, weight
  a_status:         PROVEN / REFUTED_AS_WRITTEN / UNRESOLVED (what /vet decided)
  truth_true:       yes / no / unknown (is the exact claim true)
  verdict:          REPORTABLE / WEAK / DO_NOT_REPORT / PENDING (/vet, for the fixed destination)
  truth_file:       yes / no / unknown (should it be filed there)
  severity, truth_severity: Critical / High / Medium / Low / Informational, or empty
  removed_before_b: yes / no (dropped as known or out of scope before Stage B)
  open_at_cutoff:   yes / no (still PENDING or unfinished at the cutoff)
  stratum, weight:  optional; with weights the population estimates are weighted, otherwise they are sample-only
CHECKS.csv:  run, revision, check, items, changes, changes_confirmed, changes_rejected, minutes
TIMING.csv:  run, revision, stage, agent_minutes, owner_minutes
DEFECTS.csv: run, revision, issue, defect, found_at (draft_check / skeptic / owner / after_filing); one row per defect

Every rate is reported three ways: wrong among decided cases, and the lower and upper bound over the whole group
(unknown counted as right, then as wrong). Unknown outcomes are never folded into "right".
"""
import argparse
import collections
import csv

SEV = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1, 'informational': 0, 'info': 0}


def norm(v):
    return (v or '').strip().lower()


def report(name, group, is_wrong, is_unknown, weight):
    w = sum(weight(r) for r in group)
    wrong = sum(weight(r) for r in group if is_wrong(r))
    unk = sum(weight(r) for r in group if is_unknown(r))
    right = w - wrong - unk
    decided = right + wrong
    if not group:
        print(f'  {name:34} none')
        return
    print(f'  {name:34} n={len(group):<4} right {right:g}  wrong {wrong:g}  unknown {unk:g}  | wrong among decided '
          f'{(wrong / decided * 100 if decided else 0):.0f}% ({wrong:g}/{decided:g}) | bounds over group '
          f'{wrong / w * 100:.0f}%-{(wrong + unk) / w * 100:.0f}%')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('adjudication')
    ap.add_argument('--checks')
    ap.add_argument('--timing')
    ap.add_argument('--defects')
    ap.add_argument('--run')
    ap.add_argument('--revision')
    ap.add_argument('--label', default='run')
    a = ap.parse_args()
    rows = list(csv.DictReader(open(a.adjudication)))
    weighted = all(norm(r.get('weight')) not in ('',) for r in rows) and rows
    weight = (lambda r: float(r['weight'])) if weighted else (lambda r: 1)
    print(f'# {a.label}: {len(rows)} adjudicated findings ({"weighted population estimate" if weighted else "sample-only, unweighted"})')

    t = lambda r: norm(r['truth_true'])
    f = lambda r: norm(r['truth_file'])
    st = lambda r: norm(r['a_status'])
    v = lambda r: norm(r['verdict'])
    print('Stage A')
    report('PROVEN that is not true', [r for r in rows if st(r) == 'proven'], lambda r: t(r) == 'no',
           lambda r: t(r) == 'unknown', weight)
    report('REFUTED that is true', [r for r in rows if st(r).startswith('refuted')], lambda r: t(r) == 'yes',
           lambda r: t(r) == 'unknown', weight)
    print(f'  {"left UNRESOLVED":34} {sum(1 for r in rows if st(r) == "unresolved")}/{len(rows)}')

    print('Stage B')
    report('REPORTABLE that should not be filed', [r for r in rows if v(r) == 'reportable'], lambda r: f(r) == 'no',
           lambda r: f(r) == 'unknown', weight)
    material = [r for r in rows if f(r) == 'yes' and SEV.get(norm(r['truth_severity']), 0) >= 1]
    rejected = [r for r in material if v(r) == 'do_not_report' or norm(r['removed_before_b']) == 'yes']
    still_open = [r for r in material if r not in rejected and (v(r) == 'pending' or norm(r.get('open_at_cutoff')) == 'yes')]
    print(f'  {"material, wrongly rejected":34} {len(rejected)}/{len(material)}', ' '.join(r['id'] for r in rejected))
    print(f'  {"material, still open at cutoff":34} {len(still_open)}/{len(material)}', ' '.join(r['id'] for r in still_open))
    both = [(SEV[norm(r['severity'])], SEV[norm(r['truth_severity'])]) for r in rows
            if norm(r['severity']) in SEV and norm(r['truth_severity']) in SEV]
    if both:
        same = sum(1 for x, y in both if x == y)
        print(f'  {"severity exact":34} {same}/{len(both)} | mean abs deviation '
              f'{sum(abs(x - y) for x, y in both) / len(both):.2f} | /vet higher {sum(1 for x, y in both if x > y)}, '
              f'lower {sum(1 for x, y in both if x < y)}')
    print(f'  {"pending":34} {sum(1 for r in rows if v(r) == "pending")}/{len(rows)}')
    strata = collections.Counter(norm(r.get('stratum')) or '-' for r in rows)
    print('  strata', dict(strata))

    keep = lambda r: (not a.run or r.get('run') == a.run) and (not a.revision or r.get('revision') == a.revision)
    if a.checks:
        print(f'Checks (run={a.run or "all"}, revision={a.revision or "all"})')
        agg = collections.defaultdict(collections.Counter)
        for r in filter(keep, csv.DictReader(open(a.checks))):
            for k in ('items', 'changes', 'changes_confirmed', 'changes_rejected'):
                agg[r['check']][k] += int(r[k] or 0)
            agg[r['check']]['minutes'] += float(r['minutes'] or 0)
        for name, c in sorted(agg.items()):
            per_h = c['changes_confirmed'] / (c['minutes'] / 60) if c['minutes'] else 0
            unsettled = c['changes'] - c['changes_confirmed'] - c['changes_rejected']
            print(f"  {name:18} items {c['items']:4}  changes {c['changes']:3}  confirmed {c['changes_confirmed']:3}  "
                  f"rejected {c['changes_rejected']:3}  unsettled {unsettled:3}  minutes {c['minutes']:6.0f}  "
                  f"confirmed/hour {per_h:.2f}")
    if a.timing:
        print(f'Time in minutes (run={a.run or "all"}, revision={a.revision or "all"})')
        tm = collections.defaultdict(lambda: [0.0, 0.0])
        for r in filter(keep, csv.DictReader(open(a.timing))):
            tm[r['stage']][0] += float(r['agent_minutes'] or 0)
            tm[r['stage']][1] += float(r['owner_minutes'] or 0)
        for stage, (ag, ow) in tm.items():
            print(f'  {stage:14} agents {ag:6.0f}  owner {ow:6.0f}')
        print(f"  {'total':14} agents {sum(x[0] for x in tm.values()):6.0f}  owner {sum(x[1] for x in tm.values()):6.0f}")
    if a.defects:
        defects(a, keep)


def defects(a, keep):
    rows = [r for r in csv.DictReader(open(a.defects)) if keep(r)]
    by = collections.Counter(norm(r['found_at']) for r in rows)
    print(f'Draft defects (run={a.run or "all"}, revision={a.revision or "all"}): {len(rows)}', dict(by),
          f'| found before filing {sum(n for k, n in by.items() if k != "after_filing")}, after {by.get("after_filing", 0)}')


if __name__ == '__main__':
    main()
