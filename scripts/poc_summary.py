#!/usr/bin/env python3
"""Summarize `forge test --json` output: files, tests, passes, and every non-passing test.

Usage: python3 -I poc_summary.py <forge-json-output>
The file may start with compiler noise; parsing starts at the first '{'.
"""
import json
import sys


def main():
    raw = open(sys.argv[1], encoding='utf-8', errors='replace').read()
    data = json.loads(raw[raw.find('{'):])
    total = passed = 0
    files, bad = set(), []
    for suite, result in data.items():
        path = suite.split(':')[0]
        files.add(path)
        for test, r in result.get('test_results', {}).items():
            total += 1
            if r.get('status') == 'Success':
                passed += 1
            else:
                bad.append((path, test, r.get('status'), (r.get('reason') or '')[:120]))
    print(f'files {len(files)}  tests {total}  pass {passed}  not passing {len(bad)}')
    for path, test, status, reason in bad:
        print(f'  {status:8} {path} :: {test}  {reason}')


if __name__ == '__main__':
    main()
