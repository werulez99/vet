#!/usr/bin/env python3
"""Build the Stage A register as one immutable generation, and point CURRENT at it only when everything checks out.

Usage: python3 -I aggregate.py <validation folder> [--corrections corrections.json] [--expect ids.txt]
                                [--scope-files SCOPE-FILES.txt]

Readers resolve the register once: read <folder>/CURRENT (it names generations/<id>/) and use the files inside that
directory: ALL-RESULTS.csv, MISSING-CANDIDATES.md, MANIFEST.json. A failed run leaves CURRENT and every earlier
generation untouched, so the previous register stays readable as a complete unit.

Inputs
- RESULT-*.md (round 1), RESULT2-*.md, RESULT3-*.md ... (later rounds). Each holds a markdown table with the columns
  ID | Report sev | Status | Reason/flags | Scope | Known | Filed | Proposed sev | Condition | Evidence | One-line verdict
  A later round replaces an earlier row for the same ID only if the new row passes the same checks; the predecessor
  is kept in the history column. Two different rows for one ID in one round stop the run.
  A narrowed claim uses the parent ID plus `.c<N>` (L-12.c1); it needs its parent's row and its own evidence.
- corrections.json maps an ID to an object with keys: status, reason, scope, known, filed, proposed, condition,
  note, evidence, against, reopens. `note`, `evidence` and `against` are required and non-empty (null counts as
  missing). `against` names the row being corrected (its round, e.g. "round 1", or its file); a correction aimed at a
  superseded row stops the run. The corrected row goes through the same checks as any other row.
- ids.txt: the authoritative inventory, one original ID per line, no duplicates.

Checks on every row (initial, later round, corrected); any failure: exit 2, nothing published
- Status is exactly PROVEN, REFUTED_AS_WRITTEN or UNRESOLVED. Scope starts with the word in or out; Known with no,
  known, partly or disputed; Filed with no, filed or partly. Words are matched whole ("indeterminate" is not "in").
- PROVEN: no UNRESOLVED reason in Reason/flags, a valid proposed severity, and at least one evidence path that
  resolves (relative to the folder or its base/). REFUTED_AS_WRITTEN: cites X1 or X2 and a resolvable evidence path.
  UNRESOLVED: names one UNRESOLVED reason.
- A row flagged conditional, depends_on_stand_in or depends_on_assumed_config states its actual condition.
- known/partly/disputed name an ID present in KNOWN-INDEX.md; filed/partly name "#N" present in GH-FILED.md;
  scope out gives its detail.
- Inventory: unique, every original present, no extra originals, every child's parent present.
"""
import argparse
import collections
import csv
import glob
import hashlib
import io
import json
import os
import re
import sys
import time

ID = re.compile(r'^([A-Z][A-Z0-9]*-\d+)(\.c\d+)?$')
COLS = ['id', 'report_sev', 'status', 'reason', 'scope', 'known', 'filed', 'proposed', 'condition', 'evidence',
        'verdict', 'round', 'src', 'history', 'correction', 'reopens']
NCOL = 11
STATUSES = ('PROVEN', 'REFUTED_AS_WRITTEN', 'UNRESOLVED')
UNRESOLVED_REASONS = ('poc_not_written', 'harness_failure', 'impact_not_shown', 'cheat_required', 'fix_gate_failed',
                      'attempts_exhausted', 'judges_disagree', 'decisive_condition_assumed',
                      'source_reference_unresolved', 'part_not_established', 'cause_not_established',
                      'states_not_covered', 'not_testable')
NEEDS_CONDITION = ('conditional', 'depends_on_stand_in', 'depends_on_assumed_config')
SHOWN_FLAGS = NEEDS_CONDITION + ('privileged_precondition', 'fix_gate_waived', 'fix_gate_inconclusive',
                                 'entitlement_from_normal_path', 'bound_open', 'survives_project_fix',
                                 'poc_replaced', 'out_of_scope_root_cause')
CORR_KEYS = {'status', 'reason', 'scope', 'known', 'filed', 'proposed', 'condition', 'note', 'evidence', 'against',
             'reopens'}
PATH = re.compile(r'[\w./\\-]+\.(?:t\.sol|sol|md|log|json|txt|csv|out)\b')


def clean(s):
    return re.sub(r'[*`]', '', str(s)).strip()


def present(v):
    return v is not None and clean(v) not in ('', '-', 'None', 'null', 'n/a', 'N/A')


def split_row(line):
    cells = re.split(r'(?<!\\)\|', line.strip())
    if cells and cells[0].strip() == '':
        cells = cells[1:]
    if cells and cells[-1].strip() == '':
        cells = cells[:-1]
    return [c.strip().replace('\\|', '|') for c in cells]


def id_key(x):
    m = re.match(r'^([A-Z][A-Z0-9]*)-(\d+)(?:\.(.+))?$', x)
    if not m:
        return (9, x, 0, '')
    order = {'C': 0, 'H': 1, 'M': 2, 'L': 3, 'I': 4}
    return (order.get(m.group(1)[0], 9), m.group(1), int(m.group(2)), m.group(3) or '')


def first_word(cell):
    m = re.match(r'^([A-Za-z_]+)', clean(cell))
    return m.group(1) if m else ''


def status_of(cell):
    w = first_word(cell).upper()
    return w if w in STATUSES else None


def word(cell, allowed):
    w = first_word(cell).lower()
    return w if w in allowed else None


def sev_rank(p):
    p = clean(p).lower()
    for i, w in enumerate(('critical', 'high', 'medium', 'low to medium', 'low', 'info')):
        if re.match(re.escape(w) + r'\b', p) or (w == 'info' and p.startswith('informational')):
            return i
    return 9


def flags_of(reason):
    r = clean(reason).lower()
    return [f for f in SHOWN_FLAGS if re.search(r'\b' + f + r'\b', r)]


def round_of(path):
    m = re.match(r'RESULT(\d*)-', os.path.basename(path))
    return int(m.group(1)) if m and m.group(1) else 1


class Checker:
    def __init__(self, folder):
        self.folder = folder
        self.known_text = self._read('KNOWN-INDEX.md')
        self.filed_text = self._read('GH-FILED.md')

    def _read(self, name):
        p = os.path.join(self.folder, name)
        return open(p, encoding='utf-8', errors='replace').read() if os.path.exists(p) else None

    def resolves(self, text):
        found = []
        for p in PATH.findall(str(text)):
            p = p.replace('\\', '/')
            for base in (self.folder, os.path.join(self.folder, 'base')):
                cand = p if os.path.isabs(p) else os.path.join(base, p)
                if os.path.exists(cand):
                    found.append(p)
                    break
        return found

    def row(self, r):
        """Return the problems with one row (empty list when it is a valid decision record)."""
        e = []
        st = status_of(r['status'])
        reason = clean(r['reason']).lower()
        if st is None:
            e.append(f'status "{clean(r["status"])[:30]}" is not exactly one of {STATUSES}')
        sc = word(r['scope'], ('in', 'out'))
        kn = word(r['known'], ('no', 'known', 'partly', 'disputed'))
        fi = word(r['filed'], ('no', 'filed', 'partly'))
        if sc is None:
            e.append(f'scope "{clean(r["scope"])[:30]}" must start with the word in or out')
        elif sc == 'out' and len(clean(r['scope'])) <= 4:
            e.append('scope out without its detail (where the root cause is, and why criterion 17 does not keep it)')
        if kn is None:
            e.append(f'known "{clean(r["known"])[:30]}" must start with no, known, partly or disputed')
        elif kn in ('known', 'partly', 'disputed'):
            ids = re.findall(r'\b([A-Z][A-Z0-9]*-[\w.]+)', clean(r['known']))
            if self.known_text is None:
                e.append(f'known "{kn}" but there is no KNOWN-INDEX.md')
            elif not ids or not any(i in self.known_text for i in ids):
                e.append(f'known cell names no ID found in KNOWN-INDEX.md: "{clean(r["known"])[:40]}"')
        if fi is None:
            e.append(f'filed "{clean(r["filed"])[:30]}" must start with no, filed or partly')
        elif fi in ('filed', 'partly'):
            nums = re.findall(r'#\d+', clean(r['filed']))
            if self.filed_text is None:
                e.append(f'filed "{fi}" but there is no GH-FILED.md')
            elif not nums or not any(re.search(re.escape(n) + r'\b', self.filed_text) for n in nums):
                e.append(f'filed cell names no issue number found in GH-FILED.md: "{clean(r["filed"])[:40]}"')
        if st == 'PROVEN':
            clash = [u for u in UNRESOLVED_REASONS if re.search(r'\b' + u + r'\b', reason)]
            if clash:
                e.append(f'PROVEN but the reason says {clash[0]}')
            if sev_rank(r['proposed']) == 9:
                e.append(f'PROVEN needs a valid proposed severity, got "{clean(r["proposed"])[:20]}"')
            if not self.resolves(r['evidence']):
                e.append('PROVEN without an evidence path that resolves (test file, log or result notes)')
        if st == 'REFUTED_AS_WRITTEN':
            if not re.search(r'\bX[12]\b', clean(r['reason']) + ' ' + clean(r['evidence'])):
                e.append('REFUTED_AS_WRITTEN must cite X1 or X2')
            if not self.resolves(r['evidence']):
                e.append('REFUTED_AS_WRITTEN without an evidence path that resolves (the refutation test)')
        if st == 'UNRESOLVED' and not any(re.search(r'\b' + u + r'\b', reason) for u in UNRESOLVED_REASONS):
            e.append('UNRESOLVED must name one UNRESOLVED reason')
        if st == 'PROVEN' and any(re.search(r'\b' + f + r'\b', reason) for f in NEEDS_CONDITION) \
                and not present(r['condition']):
            e.append('flagged conditional / stand-in / assumed config but states no condition')
        return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('folder')
    ap.add_argument('--corrections')
    ap.add_argument('--expect')
    ap.add_argument('--scope-files')
    a = ap.parse_args()
    folder = a.folder
    lock = os.path.join(folder, '.aggregate.lock')
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
    except FileExistsError:
        print(f'ERROR: another publication holds {lock}; nothing published.')
        sys.exit(2)
    try:
        run(a, folder, Checker(folder))
    finally:
        os.remove(lock)


def run(a, folder, chk):
    errors, warnings = [], []
    cur_path = os.path.join(folder, 'CURRENT')
    predecessor = open(cur_path).read().strip() if os.path.exists(cur_path) else None

    # Freeze every input: read the bytes once, hash exactly those bytes, parse from them.
    frozen = {}
    files = sorted(glob.glob(folder + '/RESULT*-*.md'), key=lambda p: (round_of(p), p))
    for p in files + [x for x in (a.corrections, a.expect, a.scope_files) if x]:
        frozen[p] = open(p, 'rb').read()
    digests = {os.path.relpath(p, folder): hashlib.sha256(b).hexdigest() for p, b in frozen.items()}

    by_round = collections.defaultdict(dict)
    for f in files:
        rnd = round_of(f)
        for n, line in enumerate(io.StringIO(frozen[f].decode('utf-8', 'replace')), 1):
            if not line.lstrip().startswith('|'):
                continue
            cells = split_row(line)
            m = ID.match(clean(cells[0])) if cells else None
            if not m:
                continue
            fid = clean(cells[0])
            if len(cells) != NCOL:
                errors.append(f'{os.path.basename(f)}:{n} {fid}: {len(cells)} columns, {NCOL} expected')
                continue
            row = dict(zip(COLS, [fid] + cells[1:NCOL] + [f'round {rnd}', os.path.basename(f), '', '', '']))
            prev = by_round[rnd].get(fid)
            if prev and [prev[k] for k in COLS[1:NCOL]] != [row[k] for k in COLS[1:NCOL]]:
                errors.append(f'{fid}: two different rows in round {rnd} ({prev["src"]}, {row["src"]})')
            by_round[rnd][fid] = row

    rows = {}
    for rnd in sorted(by_round):
        for fid, row in by_round[rnd].items():
            problems = chk.row(row)
            if problems:
                errors.extend(f'{fid} ({row["src"]}): {p}' for p in problems)
                continue
            if fid in rows:
                old = rows[fid]
                if status_of(old['status']) != status_of(row['status']) and not present(row['evidence']):
                    errors.append(f'{fid}: {row["round"]} changes the status without evidence')
                    continue
                row['history'] = (old['history'] + '; ' if old['history'] else '') + \
                    f"{old['round']} ({old['src']}): {status_of(old['status'])} ({clean(old['reason'])[:60]})"
            rows[fid] = row

    corrections = json.loads(frozen[a.corrections].decode('utf-8')) if a.corrections else {}
    for fid, c in corrections.items():
        if fid not in rows:
            errors.append(f'correction for unknown ID {fid}')
            continue
        bad = set(c) - CORR_KEYS
        if bad:
            errors.append(f'{fid}: correction has unknown keys {sorted(bad)}')
            continue
        missing = [k for k in ('note', 'evidence', 'against') if not present(c.get(k))]
        if missing:
            errors.append(f'{fid}: correction is missing {missing} (null counts as missing)')
            continue
        target = clean(c['against'])
        if target not in (rows[fid]['round'], rows[fid]['src']):
            errors.append(f"{fid}: correction is against \"{target}\" but the current row is "
                          f"{rows[fid]['round']} ({rows[fid]['src']}); re-check it against the current row")
            continue
        if not chk.resolves(c['evidence']):
            errors.append(f'{fid}: correction evidence does not resolve to a file: "{clean(c["evidence"])[:60]}"')
            continue
        if 'status' in c and status_of(c['status']) != status_of(rows[fid]['status']) and c.get('reason') is None:
            errors.append(f'{fid}: status change without a new reason (give the new Reason/flags, "-" for none)')
            continue
        new = dict(rows[fid])
        for k in ('status', 'reason', 'scope', 'known', 'filed', 'proposed', 'condition'):
            if k in c:
                new[k] = '' if c[k] is None else str(c[k])
        new['evidence'] = (rows[fid]['evidence'] + '; ' if present(rows[fid]['evidence']) else '') + str(c['evidence'])
        problems = chk.row(new)
        if problems:
            errors.extend(f'{fid} (after correction): {p}' for p in problems)
            continue
        changed = ', '.join(f'{k}: {clean(rows[fid][k])[:25]} -> {clean(new[k])[:25]}'
                            for k in ('status', 'reason', 'scope', 'known', 'filed', 'proposed', 'condition')
                            if k in c)
        new['correction'] = f"{clean(c['note'])} [{changed}]"
        new['reopens'] = clean(c.get('reopens') or '')
        if not new['reopens']:
            warnings.append(f'{fid}: correction does not say which later decisions it reopens')
        rows[fid] = new

    for fid in rows:
        parent = fid.split('.', 1)[0]
        if parent != fid and parent not in rows:
            errors.append(f'{fid}: linked version without its parent row {parent}')

    if a.expect:
        lines = [l.strip() for l in frozen[a.expect].decode('utf-8').splitlines() if l.strip()]
        dup = [k for k, n in collections.Counter(lines).items() if n > 1]
        if dup:
            errors.append(f'inventory lists IDs more than once: {sorted(dup, key=id_key)}')
        originals = {k for k in rows if '.' not in k}
        missing, extra = set(lines) - originals, originals - set(lines)
        if missing or extra:
            errors.append(f'conservation: missing {sorted(missing, key=id_key)} extra {sorted(extra, key=id_key)}')

    if a.scope_files:
        scope = [l.strip() for l in frozen[a.scope_files].decode('utf-8').splitlines()
                 if l.strip() and not l.startswith('#')]
        folders = {f.split('/', 1)[0] for f in scope if '/' in f}
        for r in rows.values():
            if word(r['scope'], ('in', 'out')) != 'out':
                continue
            text = ' '.join(r[k] for k in ('scope', 'reason', 'verdict'))
            full = [f for f in scope if f in text]
            name = [f for f in scope if f.rsplit('/', 1)[-1] in text]
            near = [d for d in folders if re.search(r'\b' + re.escape(d) + r's?\b', text)]
            if full:
                warnings.append(f"{r['id']}: marked out of scope but names in-scope file {full[0]}")
            elif name or near:
                warnings.append(f"{r['id']}: marked out of scope but mentions {(name or near)[0]} (check)")

    for w in warnings:
        print('WARNING:', w)
    if errors:
        for e in errors:
            print('ERROR:', e)
        print(f'{len(errors)} error(s): nothing published; CURRENT still points to {predecessor or "nothing"}.')
        sys.exit(2)

    publish(folder, rows, digests, predecessor, cur_path)


def publish(folder, rows, digests, predecessor, cur_path):
    st = lambda r: status_of(r['status'])
    sc = lambda r: word(r['scope'], ('in', 'out'))
    kn = lambda r: word(r['known'], ('no', 'known', 'partly', 'disputed'))
    fi = lambda r: word(r['filed'], ('no', 'filed', 'partly'))
    proven = [r for r in rows.values() if st(r) == 'PROVEN']
    live = [r for r in proven if sc(r) == 'in' and kn(r) in ('no', 'partly')]
    cand = sorted((r for r in live if fi(r) == 'no'), key=lambda r: (sev_rank(r['proposed']), id_key(r['id'])))
    part = sorted((r for r in live if fi(r) == 'partly'), key=lambda r: id_key(r['id']))
    disputed = sorted((r for r in proven if kn(r) == 'disputed'), key=lambda r: id_key(r['id']))
    c17 = sorted((r for r in proven if sc(r) == 'out' and 'out_of_scope_root_cause' in flags_of(r['reason'])),
                 key=lambda r: id_key(r['id']))

    stamp = time.strftime('%Y%m%dT%H%M%S')
    in_hash = hashlib.sha256(json.dumps(digests, sort_keys=True).encode()).hexdigest()[:8]
    gen = f'{stamp}-{time.time_ns() % 1_000_000_000:09d}-{in_hash}'
    gdir = os.path.join(folder, 'generations', gen)
    os.makedirs(gdir, exist_ok=False)

    def cell(s, n):
        return clean(s).replace('|', '\\|')[:n]

    with open(os.path.join(gdir, 'ALL-RESULTS.csv'), 'w', newline='', encoding='utf-8') as out:
        w = csv.DictWriter(out, fieldnames=COLS)
        w.writeheader()
        for k in sorted(rows, key=id_key):
            w.writerow(rows[k])
    with open(os.path.join(gdir, 'MISSING-CANDIDATES.md'), 'w', encoding='utf-8') as o:
        o.write(f'<!-- generation {gen} -->\n# Proven, in scope, not fully known, not filed\n\n'
                'A candidate with a condition is established only within it. `poc_replaced`: file the validator\'s '
                'test, not the report\'s.\n\n'
                '| ID | Report sev | Proposed sev | Condition | Flags | Known | Corrected | Evidence | Verdict |\n'
                '|---|---|---|---|---|---|---|---|---|\n')
        for r in cand:
            o.write(f"| {r['id']} | {cell(r['report_sev'], 12)} | {cell(r['proposed'], 40)} | "
                    f"{cell(r['condition'], 160) or '-'} | {', '.join(flags_of(r['reason'])) or '-'} | "
                    f"{cell(r['known'], 40)} | {'yes' if r['correction'] else '-'} | {cell(r['evidence'], 80)} | "
                    f"{cell(r['verdict'], 140)} |\n")
        sections = (('Proven, partly filed (the new part may be fileable)', part, 'filed'),
                    ('Proven, known item disputed: PENDING for the owner, not hidden', disputed, 'known'),
                    ('Proven, root cause outside the scope: check criterion 17 before final scope', c17, 'scope'))
        for title, group, col in sections:
            o.write(f'\n# {title}\n\n| ID | Proposed sev | Condition | {col.title()} | Verdict |\n'
                    '|---|---|---|---|---|\n')
            for r in group:
                o.write(f"| {r['id']} | {cell(r['proposed'], 40)} | {cell(r['condition'], 120) or '-'} | "
                        f"{cell(r[col], 90)} | {cell(r['verdict'], 120)} |\n")
    outputs = {name: hashlib.sha256(open(os.path.join(gdir, name), 'rb').read()).hexdigest()
               for name in ('ALL-RESULTS.csv', 'MISSING-CANDIDATES.md')}
    manifest = {'generation': gen, 'predecessor': predecessor, 'rows': len(rows), 'inputs': digests,
                'outputs': outputs}
    with open(os.path.join(gdir, 'MANIFEST.json'), 'w', encoding='utf-8') as m:
        json.dump(manifest, m, indent=1)
    for name, digest in outputs.items():
        if hashlib.sha256(open(os.path.join(gdir, name), 'rb').read()).hexdigest() != digest:
            print(f'ERROR: {name} changed after writing; CURRENT not moved.')
            sys.exit(2)
    now = open(cur_path).read().strip() if os.path.exists(cur_path) else None
    if now != predecessor:
        print(f'ERROR: CURRENT moved to {now} during this run; not committing {gen}.')
        sys.exit(2)
    tmp = cur_path + f'.{gen}.tmp'
    with open(tmp, 'w') as t:
        t.write(f'generations/{gen}\n')
    os.replace(tmp, cur_path)
    for legacy in ('ALL-RESULTS.csv', 'MISSING-CANDIDATES.md', 'ALL-RESULTS.meta.json'):
        if os.path.exists(os.path.join(folder, legacy)):
            print(f'NOTE: {legacy} at the folder root is a legacy view; the register is generations/{gen}/ (CURRENT).')

    names = ('Critical', 'High', 'Medium', 'Low-Medium', 'Low', 'Informational')
    by_sev = collections.Counter(names[sev_rank(r['proposed'])] if sev_rank(r['proposed']) < 9 else 'other'
                                 for r in cand)
    print(f'published generations/{gen}: rows {len(rows)}',
          dict(collections.Counter(st(r) for r in rows.values())))
    print('candidates', len(cand), dict(by_sev), '| with a condition', sum(1 for r in cand if present(r['condition'])),
          '| partly filed', len(part), '| disputed known', len(disputed), '| criterion 17 checks', len(c17))


if __name__ == '__main__':
    main()
