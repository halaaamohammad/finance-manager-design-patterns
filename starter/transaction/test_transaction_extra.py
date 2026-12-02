import unittest

from transaction.external_income_transaction import ExternalFreelanceIncome
from transaction.transaction import Transaction
from transaction.transaction_adapter import TransactionAdapter
from transaction.transaction_category import TransactionCategory

INCOME = TransactionCategory.INCOME
EXPENSE = TransactionCategory.EXPENSE


class TestTransactionExtras(unittest.TestCase):

    def test_transactions_with_different_categories_are_not_equal(self):
        self.assertNotEqual(Transaction(10, INCOME), Transaction(10, EXPENSE))

    def test_transaction_is_not_equal_to_other_types(self):
        self.assertNotEqual(Transaction(10, INCOME), (10, INCOME))

    def test_equal_transactions_have_equal_hashes(self):
        self.assertEqual(
            hash(Transaction(10, INCOME)), hash(Transaction(10, INCOME))
        )
        self.assertEqual(
            len({Transaction(10, INCOME), Transaction(10, INCOME)}), 1
        )

    def test_repr_shows_amount_and_category(self):
        self.assertEqual(
            repr(Transaction(10, INCOME)),
            "Transaction(10, <TransactionCategory.INCOME: 'Income'>)",
        )

    def test_inverse_flips_the_category(self):
        self.assertEqual(
            Transaction(10, INCOME).inverse(), Transaction(10, EXPENSE)
        )
        self.assertEqual(
            Transaction(10, EXPENSE).inverse(), Transaction(10, INCOME)
        )

    def test_inverse_of_inverse_is_the_original(self):
        original = Transaction(7.5, INCOME)
        self.assertEqual(original.inverse().inverse(), original)

    def test_inverse_rejects_unknown_category(self):
        with self.assertRaises(ValueError):
            Transaction(10, object()).inverse()

    def test_category_values(self):
        self.assertEqual(
            {c.name for c in TransactionCategory}, {"INCOME", "EXPENSE"}
        )


class FakeExternalTransaction:
    """Another third-party shape: the adapter is not freelance-only."""

    def __init__(self, amount, typ):
        self.amount = amount
        self.typ = typ


class TestTransactionAdapterExtras(unittest.TestCase):

    def test_amount_and_type_are_converted(self):
        external = ExternalFreelanceIncome(1200.5, "INV-1", "App")
        self.assertEqual(
            TransactionAdapter(external).to_transaction(),
            Transaction(1200.5, INCOME),
        )

    def test_external_invoice_details_do_not_leak_into_the_transaction(self):
        external = ExternalFreelanceIncome(10, "INV-1", "App")
        transaction = TransactionAdapter(external).to_transaction()
        self.assertFalse(hasattr(transaction, "invoice_id"))

    def test_expense_type_is_converted(self):
        adapter = TransactionAdapter(FakeExternalTransaction(30, "Expense"))
        self.assertEqual(adapter.to_transaction(), Transaction(30, EXPENSE))

    def test_unknown_type_is_rejected(self):
        adapter = TransactionAdapter(FakeExternalTransaction(30, "refund"))
        with self.assertRaises(ValueError):
            adapter.to_transaction()

    def test_object_without_required_attributes_is_rejected(self):
        with self.assertRaises(ValueError):
            TransactionAdapter(object()).to_transaction()

    def test_external_freelance_income_keeps_its_details(self):
        external = ExternalFreelanceIncome(500, "INV-9", "Logo design")
        self.assertEqual(
            (
                external.amount,
                external.invoice_id,
                external.description,
                external.typ,
            ),
            (500, "INV-9", "Logo design", "income"),
        )


if __name__ == "__main__":
    unittest.main()
