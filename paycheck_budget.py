#!/usr/bin/env python3
"""Paycheck Budget CLI.

Budget by paycheck, not by calendar month. For hourly and shift workers with
variable income. All data is stored in a local JSON file. No accounts, no API
keys, no internet required.

Usage:
    python paycheck_budget.py add-income 1200.00 2026-12-04 "Nov 29 - Dec 5"
    python paycheck_budget.py add-bill Rent 900.00 2026-12-01
    python paycheck_budget.py add-bucket Groceries 200.00
    python paycheck_budget.py spend Groceries 45.50
    python paycheck_budget.py list
    python paycheck_budget.py summary
"""

import argparse
import json
import os
import sys
from datetime import date, datetime

DEFAULT_DATA_FILE = "paycheck_data.json"


def empty_data():
    return {"income": [], "bills": [], "buckets": []}


def load_data(path):
    if not os.path.exists(path):
        return empty_data()
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    data.setdefault("income", [])
    data.setdefault("bills", [])
    data.setdefault("buckets", [])
    return data


def save_data(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def next_id(items):
    return max([item.get("id", 0) for item in items], default=0) + 1


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def cents(amount):
    return int(round(float(amount) * 100))


def dollars(cents_value):
    return round(cents_value / 100, 2)


def fmt_money(cents_value):
    return "${:,.2f}".format(dollars(cents_value))


# --- Pure operations on the in-memory data structure -------------------------

def add_income(data, amount, when, period=None):
    entry = {
        "id": next_id(data["income"]),
        "amount_cents": cents(amount),
        "date": str(when),
        "period": period or "",
    }
    data["income"].append(entry)
    return entry


def add_bill(data, name, amount, due, paid=False):
    entry = {
        "id": next_id(data["bills"]),
        "name": name,
        "amount_cents": cents(amount),
        "due": str(due),
        "paid": bool(paid),
    }
    data["bills"].append(entry)
    return entry


def pay_bill(data, bill_id):
    for bill in data["bills"]:
        if bill["id"] == bill_id:
            bill["paid"] = True
            return bill
    return None


def add_bucket(data, name, allocated):
    entry = {
        "id": next_id(data["buckets"]),
        "name": name,
        "allocated_cents": cents(allocated),
        "spent_cents": 0,
    }
    data["buckets"].append(entry)
    return entry


def find_bucket(data, bucket_id):
    for bucket in data["buckets"]:
        if bucket["id"] == bucket_id:
            return bucket
    return None


def spend(data, bucket_id, amount):
    bucket = find_bucket(data, bucket_id)
    if bucket is None:
        return None
    bucket["spent_cents"] += cents(amount)
    return bucket


def bucket_remaining(bucket):
    return bucket["allocated_cents"] - bucket["spent_cents"]


def bucket_pct_used(bucket):
    if bucket["allocated_cents"] <= 0:
        return 0
    return round(bucket["spent_cents"] * 100 / bucket["allocated_cents"])


def total_income(data):
    return sum(item["amount_cents"] for item in data["income"])


def pending_bills(data):
    return [b for b in data["bills"] if not b["paid"]]


def pending_bills_total(data):
    return sum(b["amount_cents"] for b in pending_bills(data))


# --- CLI ---------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        description="Budget by paycheck, not by calendar month.",
    )
    parser.add_argument(
        "--data",
        default=DEFAULT_DATA_FILE,
        help="Path to the local JSON data file (default: paycheck_data.json)",
    )
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("add-income", help="Record a paycheck")
    p.add_argument("amount", type=float)
    p.add_argument("date", help="YYYY-MM-DD")
    p.add_argument("period", nargs="?", default="", help="Pay period label, e.g. 'Nov 29 - Dec 5'")

    p = sub.add_parser("add-bill", help="Record a bill")
    p.add_argument("name")
    p.add_argument("amount", type=float)
    p.add_argument("due", help="YYYY-MM-DD")

    p = sub.add_parser("pay-bill", help="Mark a bill as paid")
    p.add_argument("bill_id", type=int)

    p = sub.add_parser("add-bucket", help="Create a spending bucket")
    p.add_argument("name")
    p.add_argument("amount", type=float, help="Amount allocated to this bucket")

    p = sub.add_parser("spend", help="Record spending against a bucket")
    p.add_argument("bucket", help="Bucket name or ID")
    p.add_argument("amount", type=float)

    p = sub.add_parser("list", help="List income, bills, and buckets")

    p = sub.add_parser("summary", help="Show paycheck-period summary")

    return parser


def cmd_add_income(args, data):
    when = parse_date(args.date)
    entry = add_income(data, args.amount, when, args.period)
    print("Added income: {} on {}".format(fmt_money(entry["amount_cents"]), entry["date"]))


def cmd_add_bill(args, data):
    due = parse_date(args.due)
    entry = add_bill(data, args.name, args.amount, due)
    print("Added bill: {} - {} due {}".format(entry["id"], entry["name"], entry["due"]))


def cmd_pay_bill(args, data):
    bill = pay_bill(data, args.bill_id)
    if bill is None:
        print("Bill {} not found.".format(args.bill_id))
        return False
    print("Marked bill {} '{}' as paid.".format(bill["id"], bill["name"]))
    return True


def cmd_add_bucket(args, data):
    entry = add_bucket(data, args.name, args.amount)
    print("Created bucket '{}' with {} allocated.".format(entry["name"], fmt_money(entry["allocated_cents"])))


def cmd_spend(args, data):
    bucket = find_bucket(data, args.bucket) if str(args.bucket).isdigit() else None
    if bucket is None:
        for b in data["buckets"]:
            if b["name"].lower() == args.bucket.lower():
                bucket = b
                break
    if bucket is None:
        print("Bucket '{}' not found.".format(args.bucket))
        return False
    updated = spend(data, bucket["id"], args.amount)
    remaining = bucket_remaining(updated)
    print("Spent {} from '{}'. Remaining: {} ({}% used).".format(
        fmt_money(cents(args.amount)), updated["name"], fmt_money(remaining), bucket_pct_used(updated)))
    return True


def cmd_list(args, data):
    print("Income:")
    if not data["income"]:
        print("  (none)")
    for item in data["income"]:
        print("  {} {} on {} {}".format(
            item["id"], fmt_money(item["amount_cents"]), item["date"],
            "- [{}]".format(item["period"]) if item["period"] else ""))
    print("Bills:")
    if not data["bills"]:
        print("  (none)")
    for bill in data["bills"]:
        status = "paid" if bill["paid"] else "due"
        print("  {} {} - {} ({})".format(bill["id"], bill["name"], bill["due"], status))
    print("Buckets:")
    if not data["buckets"]:
        print("  (none)")
    for bucket in data["buckets"]:
        print("  {} {}: allocated {}, spent {}, remaining {} ({}% used)".format(
            bucket["id"], bucket["name"], fmt_money(bucket["allocated_cents"]),
            fmt_money(bucket["spent_cents"]), fmt_money(bucket_remaining(bucket)),
            bucket_pct_used(bucket)))


def cmd_summary(args, data):
    income = total_income(data)
    bills = pending_bills(data)
    bills_total = pending_bills_total(data)
    print("Paycheck budget summary")
    print("  Total income recorded: {}".format(fmt_money(income)))
    print("  Bills pending: {} ({})".format(len(bills), fmt_money(bills_total)))
    for bill in bills:
        print("    - {} due {} {}".format(bill["name"], bill["due"], fmt_money(bill["amount_cents"])))
    print("  Buckets:")
    if not data["buckets"]:
        print("    (none)")
    for bucket in data["buckets"]:
        remaining = bucket_remaining(bucket)
        flag = "  <-- overspent" if remaining < 0 else ""
        print("    {}: {} remaining of {} allocated ({}% used){}".format(
            bucket["name"], fmt_money(remaining), fmt_money(bucket["allocated_cents"]),
            bucket_pct_used(bucket), flag))


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 1
    data = load_data(args.data)
    if args.command == "add-income":
        cmd_add_income(args, data)
    elif args.command == "add-bill":
        cmd_add_bill(args, data)
    elif args.command == "pay-bill":
        if not cmd_pay_bill(args, data):
            return 1
    elif args.command == "add-bucket":
        cmd_add_bucket(args, data)
    elif args.command == "spend":
        if not cmd_spend(args, data):
            return 1
    elif args.command == "list":
        cmd_list(args, data)
    elif args.command == "summary":
        cmd_summary(args, data)
    save_data(args.data, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
