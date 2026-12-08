"""Tests for paycheck_budget bucket math and core operations."""

import unittest

import paycheck_budget as pb


class BucketMathTests(unittest.TestCase):
    def test_remaining_after_spend(self):
        data = pb.empty_data()
        pb.add_bucket(data, "Groceries", 200.00)
        pb.spend(data, data["buckets"][0]["id"], 45.50)
        bucket = data["buckets"][0]
        self.assertEqual(pb.bucket_remaining(bucket), 15450)  # cents
        self.assertEqual(pb.dollars(pb.bucket_remaining(bucket)), 154.50)

    def test_multiple_spends(self):
        data = pb.empty_data()
        pb.add_bucket(data, "Groceries", 100.00)
        bid = data["buckets"][0]["id"]
        pb.spend(data, bid, 30.00)
        pb.spend(data, bid, 20.00)
        self.assertEqual(pb.dollars(pb.bucket_remaining(data["buckets"][0])), 50.00)

    def test_spend_exceeds_allocation_shows_negative(self):
        data = pb.empty_data()
        pb.add_bucket(data, "Fun", 10.00)
        bid = data["buckets"][0]["id"]
        pb.spend(data, bid, 25.00)
        self.assertEqual(pb.dollars(pb.bucket_remaining(data["buckets"][0])), -15.00)

    def test_pct_used(self):
        data = pb.empty_data()
        pb.add_bucket(data, "Groceries", 200.00)
        pb.spend(data, data["buckets"][0]["id"], 50.00)
        self.assertEqual(pb.bucket_pct_used(data["buckets"][0]), 25)

    def test_pct_used_zero_allocation(self):
        data = pb.empty_data()
        pb.add_bucket(data, "Empty", 0.00)
        self.assertEqual(pb.bucket_pct_used(data["buckets"][0]), 0)

    def test_spend_unknown_bucket_returns_none(self):
        data = pb.empty_data()
        self.assertIsNone(pb.spend(data, 999, 10.00))


class BillTests(unittest.TestCase):
    def test_pay_bill_marks_paid(self):
        data = pb.empty_data()
        pb.add_bill(data, "Rent", 900.00, "2026-12-01")
        bill = pb.pay_bill(data, data["bills"][0]["id"])
        self.assertTrue(bill["paid"])
        self.assertEqual(pb.pending_bills_total(data), 0)

    def test_pay_bill_unknown_returns_none(self):
        data = pb.empty_data()
        self.assertIsNone(pb.pay_bill(data, 42))


class IncomeTests(unittest.TestCase):
    def test_total_income(self):
        data = pb.empty_data()
        pb.add_income(data, 1000.00, "2026-12-04")
        pb.add_income(data, 500.00, "2026-12-11")
        self.assertEqual(pb.dollars(pb.total_income(data)), 1500.00)


class MoneyFormattingTests(unittest.TestCase):
    def test_cents_round_trip(self):
        self.assertEqual(pb.dollars(pb.cents("123.45")), 123.45)
        self.assertEqual(pb.fmt_money(pb.cents(1234.56)), "$1,234.56")


if __name__ == "__main__":
    unittest.main()
