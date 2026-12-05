#!/usr/bin/env python3
"""Condense filed issues from one or more trackers into GH-FILED.md for validators and judges.

Usage: python3 -I condense_issues.py <out.md> <label>=<issues.json> [<label>=<issues.json> ...]
Each issues.json is `gh issue list -R <owner/repo> --state all --limit 1000 --json number,title,body,state,labels`.
Every block is labelled with its tracker, so a finding filed in any tracker counts as filed.
Always pass --limit (gh lists only 30 issues by default) and check that the count matches the tracker.
The condensed text is for search. Before deciding that a finding is a duplicate, read the full issue.
"""
import json
import re
import sys


def section(body, name, limit):
    m = re.search(r'#+\s*' + name + r'[^\n]*\n(.*?)(?=\n#+\s|\Z)', body, re.S | re.I)
    return re.sub(r'\s+', ' ', m.group(1)).strip()[:limit] if m else '?'


def describe(body):
    for name in ('Description', 'Summary', 'Root cause', 'Vulnerability', 'Details', 'Impact'):
        text = section(body, name, 900)
        if text != '?':
            return text
    return re.sub(r'\s+', ' ', body).strip()[:900] or '?'


def main():
    out, pairs = sys.argv[1], sys.argv[2:]
    if not pairs or any('=' not in p for p in pairs):
        sys.exit(__doc__)
    blocks, counts = [], []
    for pair in pairs:
        label, path = pair.split('=', 1)
        issues = json.load(open(path))
        counts.append(f'{label}: {len(issues)}')
        for i in sorted(issues, key=lambda x: x['number']):
            body = i.get('body') or ''
            state = f" [{i['state']}]" if i.get('state') else ''
            labels = ', '.join(l['name'] for l in i.get('labels') or []) or '-'
            loc = section(body, 'Location', 400)
            if loc == '?':
                loc = section(body, 'Affected code', 400)
            blocks.append(f"### {label} #{i['number']}{state}: {i['title']}\n"
                          f"Labels: {labels}\n"
                          f"Location: {loc}\n"
                          f"Description: {describe(body)}\n")
    open(out, 'w').write(f"# Already filed ({', '.join(counts)})\n\n"
                         "Condensed for search; read the full issue before deciding that a finding duplicates it.\n\n"
                         + '\n'.join(blocks))
    print(f"{', '.join(counts)} -> {out}")


if __name__ == '__main__':
    main()
