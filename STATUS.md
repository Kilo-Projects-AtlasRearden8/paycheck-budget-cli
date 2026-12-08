STATUS
======

What was built
--------------
Paycheck Budget CLI: a small, local-first Python command-line tool that helps
hourly and shift workers budget by paycheck instead of by the calendar month.

Features:
- Record income (paychecks) with amount, date, and optional pay-period label
- Record bills with name, amount, due date, and paid/unpaid status
- Create spending buckets with an allocated amount
- Record spending against a bucket (by name or ID); shows remaining and % used
- List command: shows all income, bills, and buckets
- Summary command: total income, pending bills with totals, bucket balances,
  and an overspent flag on buckets below zero
- All data stored in one plain JSON file (default: paycheck_data.json in the
  current folder). Pass --data to use a different file.
- No accounts, no API keys, no subscriptions, no internet. Works offline.

Files
-----
- paycheck_budget.py   - CLI implementation (stdlib only, Python 3)
- test_paycheck_budget.py - offline unit tests (unittest, 10 tests)
- README.md            - usage with copy-paste commands
- LICENSE              - MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- idea.md              - product idea and verdict
- STATUS.md            - this file

Credit
------
Built and published by Asdale Dynamics, LLC (Indiana, formed October 2026).
More at dylanasdale.github.io.

How to run
----------
python3 paycheck_budget.py --help
python3 paycheck_budget.py add-income 1200.00 2026-12-04 "Nov 29 - Dec 5"
python3 paycheck_budget.py add-bill Rent 900.00 2026-12-01
python3 paycheck_budget.py add-bucket Groceries 200.00
python3 paycheck_budget.py spend Groceries 45.50
python3 paycheck_budget.py pay-bill 1
python3 paycheck_budget.py list
python3 paycheck_budget.py summary

Verification results
--------------------
- python3 -m unittest discover : 10 tests, OK (bucket math, bill pay, income
  totals, money formatting, edge cases)
- End-to-end smoke test: add income, add bill, add bucket, spend, pay bill,
  list, and summary all run correctly; changes persist to the JSON data file.

Known gaps
----------
- Pay periods are free-text labels, not enforced date ranges.
- Bills are not automatically assigned to a paycheck period.
- Single local JSON file; no sync across devices (by design, local-first).
- Currency formatting is USD-only.
- No GUI; command-line only.
