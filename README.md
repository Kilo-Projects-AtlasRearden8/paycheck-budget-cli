# Paycheck Budget CLI

Budget by paycheck, not by calendar month. A tiny, local-first Python command-line
tool for hourly and shift workers with irregular hours and weekly or biweekly pay.

Track income, bills, and spending buckets in a single local JSON file. No accounts,
no API keys, no subscriptions, no internet required.

Built by Asdale Dynamics, LLC — practical, beginner-friendly tools for people who
want software that just works, locally and privately.

## Who this is for

Hourly and shift workers (nurses, retail, warehouse, food service, and anyone paid
weekly or biweekly with variable hours) who budget by paycheck instead of by the
calendar month. If your paycheck lands on Friday and you need to know which bills
and grocery runs it has to cover before the next one, this is for you.

## Usage

Clone or download this folder, then run with Python 3:

```bash
python3 paycheck_budget.py --help
```

Record a paycheck:

```bash
python3 paycheck_budget.py add-income 1200.00 2026-12-04 "Nov 29 - Dec 5"
```

Record a bill:

```bash
python3 paycheck_budget.py add-bill Rent 900.00 2026-12-01
```

Create a spending bucket:

```bash
python3 paycheck_budget.py add-bucket Groceries 200.00
```

Record spending against a bucket (by name or ID):

```bash
python3 paycheck_budget.py spend Groceries 45.50
```

Mark a bill as paid:

```bash
python3 paycheck_budget.py pay-bill 1
```

List everything:

```bash
python3 paycheck_budget.py list
```

Show a paycheck-period summary:

```bash
python3 paycheck_budget.py summary
```

Use a different data file:

```bash
python3 paycheck_budget.py --data my_budget.json summary
```

## Where data lives

All data is stored in a plain JSON file (`paycheck_data.json` by default, in the
folder where you run the tool). You can back it up, move it, or delete it anytime.
Nothing is ever sent anywhere.

## Tests

Run the offline test suite:

```bash
python3 -m unittest discover -v
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

## Credit

Built and published by Asdale Dynamics, LLC (Indiana, formed October 2026) —
beginner-friendly AI education, books, guides, and practical tools.
Find more at dylanasdale.github.io.
