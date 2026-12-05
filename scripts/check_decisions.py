#!/usr/bin/env python3
"""Stage B completeness and consistency check: every (claim version, destination) has exactly one decision.

Usage: python3 -I check_decisions.py <vet folder> --destinations tracker[,report] [--decisions REPORTABILITY.csv]
                                     [--objections OBJECTIONS.csv] [--issues ISSUE-MAP.csv]

--issues (review of already-filed issues): the unit is the filed issue, not the finding. ISSUE-MAP.csv has
`issue,primary,all_findings`; every issue needs exactly one decision per destination, the decision row carries an
`issue` column and its `id` is the issue's primary finding (used for the Stage A consistency checks).

Reads the current register (CURRENT -> generations/<id>/ALL-RESULTS.csv) and REPORTABILITY.csv, whose columns are:
  id, destination, verdict, severity, severity_source, conditions, criteria, at_risk, nearest_known, reason,
  merge_with, generation, date
id is a register ID (L-01, L-01.c1) or a severity-only version (L-01@Low). OBJECTIONS.csv (optional) has:
  id, destination, objection, material (yes/no), disposition (accepted/rejected/open), note

Fails (exit 2) when:
- a register ID has no decision for a destination, or more than one (severity-only versions are extra rows);
- a decision names an unknown ID or destination, an invalid verdict, or a generation other than CURRENT;
- REPORTABLE or WEAK is given to a claim that Stage A did not prove (UNRESOLVED -> PENDING, or DO_NOT_REPORT only for
  an exclusion, scope, known coverage or prior filing; REFUTED_AS_WRITTEN -> DO_NOT_REPORT);
- a REPORTABLE or WEAK decision on a register row with a condition does not carry the condition;
- PENDING without what would settle it, DO_NOT_REPORT without a criterion or reason;
- an objection names a pair that has no decision.
Prints the drafts held by open material objections.
"""
import argparse
import collections
import csv
import os
import re
import sys

VERDICTS = ('REPORTABLE', 'WEAK', 'DO_NOT_REPORT', 'PENDING')
EXCLUSION_WORDS = re.compile(r'\b(exclu\w*|out of scope|scope|known|filed|duplicate|destination rule|criterion 1[457]'
                             r'|\(8\)|\(14\)|\(15\)|\(17\))', re.I)


def clean(s):
    return re.sub(r'[*`]', '', str(s or '')).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--destinations', required=True)
    ap.add_argument('--decisions')
    ap.add_argument('--objections')
    ap.add_argument('--issues')
    a = ap.parse_args()
    errors = []
    cur = open(os.path.join(a.folder, 'CURRENT')).read().strip()
    gen = os.path.basename(cur)
    reg = {r['id']: r for r in csv.DictReader(open(os.path.join(a.folder, cur, 'ALL-RESULTS.csv'), encoding='utf-8'))}
    dests = [d.strip() for d in a.destinations.split(',') if d.strip()]
    path = a.decisions or os.path.join(a.folder, 'REPORTABILITY.csv')
    decisions = list(csv.DictReader(open(path, encoding='utf-8')))

    issue_map = {}
    if a.issues:
        for r in csv.DictReader(open(a.issues, encoding='utf-8')):
            issue_map[clean(r['issue'])] = clean(r['primary'])
    seen = collections.Counter()
    by_pair = {}
    for n, d in enumerate(decisions, 2):
        did, dest, verdict = clean(d.get('id')), clean(d.get('destination')), clean(d.get('verdict')).upper()
        base = did.split('@', 1)[0]
        where = f'{os.path.basename(path)}:{n} {did}/{dest}'
        if base not in reg:
            errors.append(f'{where}: not a register ID')
            continue
        if dest not in dests:
            errors.append(f'{where}: unknown destination')
            continue
        if verdict not in VERDICTS:
            errors.append(f'{where}: verdict "{verdict}" is not one of {VERDICTS}')
            continue
        if clean(d.get('generation')) != gen:
            errors.append(f'{where}: decided on generation "{clean(d.get("generation"))}", current is {gen}')
        status = clean(reg[base]['status']).split()[0].upper() if clean(reg[base]['status']) else ''
        reason = clean(d.get('reason')) + ' ' + clean(d.get('criteria'))
        if verdict in ('REPORTABLE', 'WEAK') and status != 'PROVEN':
            errors.append(f'{where}: {verdict} for a claim Stage A left {status}')
        if verdict == 'DO_NOT_REPORT' and status == 'UNRESOLVED' and not EXCLUSION_WORDS.search(reason):
            errors.append(f'{where}: DO_NOT_REPORT for an UNRESOLVED claim without an exclusion, scope, known or '
                          f'filing reason (otherwise PENDING)')
        if verdict in ('REPORTABLE', 'WEAK') and clean(reg[base].get('condition')) not in ('', '-') \
                and clean(d.get('conditions')) in ('', '-'):
            errors.append(f'{where}: the register row has a condition, the decision does not carry it')
        if verdict == 'PENDING' and len(clean(d.get('reason'))) < 8:
            errors.append(f'{where}: PENDING without what would settle it')
        if verdict == 'DO_NOT_REPORT' and len(reason.strip()) < 4:
            errors.append(f'{where}: DO_NOT_REPORT without a criterion or reason')
        if issue_map:
            iss = clean(d.get('issue')).lstrip('#')
            if iss not in issue_map:
                errors.append(f'{where}: issue "{iss}" is not in the issue map')
            elif issue_map[iss] != base:
                errors.append(f'{where}: issue #{iss} maps to {issue_map[iss]}, not {base}')
            if '@' not in did:
                seen[('#' + iss, dest)] += 1
            by_pair[('#' + iss, dest)] = d
            by_pair[(did, dest)] = d
            continue
        if '@' not in did:
            seen[(did, dest)] += 1
        by_pair[(did, dest)] = d

    for rid in (['#' + i for i in issue_map] if issue_map else reg):
        for dest in dests:
            if seen[(rid, dest)] == 0:
                errors.append(f'{rid}/{dest}: no decision')
            elif seen[(rid, dest)] > 1:
                errors.append(f'{rid}/{dest}: {seen[(rid, dest)]} decisions, one expected')

    held = []
    if a.objections:
        for n, o in enumerate(csv.DictReader(open(a.objections, encoding='utf-8')), 2):
            pair = (clean(o.get('id')), clean(o.get('destination')))
            if pair not in by_pair:
                errors.append(f'objections:{n} {pair[0]}/{pair[1]}: no such decision (an objection must name the pair)')
                continue
            if clean(o.get('material')).lower() == 'yes' and clean(o.get('disposition')).lower() not in ('accepted',
                                                                                                         'rejected'):
                held.append(f'{pair[0]}/{pair[1]}: {clean(o.get("objection"))[:100]}')

    for e in errors:
        print('ERROR:', e)
    counts = collections.Counter(clean(d.get('verdict')).upper() for d in decisions)
    print(f'generation {gen}: {len(reg)} register rows x {len(dests)} destination(s), {len(decisions)} decisions',
          dict(counts))
    for h in held:
        print('HELD (open material objection):', h)
    sys.exit(2 if errors else 0)


if __name__ == '__main__':
    main()
