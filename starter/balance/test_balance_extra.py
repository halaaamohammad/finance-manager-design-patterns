import unittest
from unittest.mock import Mock

from balance.balance import Balance
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory

INCOME = TransactionCategory.INCOME
EXPENSE = TransactionCategory.EXPENSE


class TestBalanceSingleton(unittest.TestCase):

    def setUp(self):
        self._original = Balance._instance

    def tearDown(self):
        Balance._instance = self._original

    def test_direct_instantiation_is_rejected_when_instance_exists(self):
        Balance.get_instance()
        with self.assertRaises(RuntimeError):
            Balance()

    def test_get_instance_creates_the_instance_lazily(self):
        Balance._instance = None
        created = Balance.get_instance()
        self.assertIsInstance(created, Balance)
        self.assertIs(Balance.get_instance(), created)

    def test_first_direct_instantiation_becomes_the_singleton(self):
        Balance._instance = None
        direct = Balance()
        self.assertIs(Balance.get_instance(), direct)
        with self.assertRaises(RuntimeError):
            Balance()


class TestBalanceValidation(unittest.TestCase):

    def setUp(self):
        self.balance = Balance.get_instance()
        self.balance.reset()
        self.balance.clear_observers()

    def test_invalid_amounts_are_rejected(self):
        bad_amounts = [0, -5, "10", None, True, float("nan"), float("inf")]
        for amount in bad_amounts:
            for operation in (
                self.balance.add_income,
                self.balance.add_expense,
            ):
                with self.subTest(amount=amount, operation=operation.__name__):
                    with self.assertRaises(ValueError):
                        operation(amount)
        self.assertEqual(self.balance.get_balance(), 0.0)

    def test_float_amounts_are_accepted(self):
        self.balance.add_income(10.5)
        self.balance.add_expense(0.25)
        self.assertAlmostEqual(self.balance.get_balance(), 10.25)

    def test_summary_formats_positive_and_negative_balances(self):
        self.balance.add_income(1234.5)
        self.assertEqual(self.balance.summary(), "Net balance: $1,234.50")
        self.balance.reset()
        self.balance.add_expense(40)
        self.assertEqual(self.balance.summary(), "Net balance: -$40.00")


class TestBalanceObservers(unittest.TestCase):

    def setUp(self):
        self.balance = Balance.get_instance()
        self.balance.reset()
        self.balance.clear_observers()
        self.observer = Mock()

    def tearDown(self):
        self.balance.clear_observers()

    def test_registered_observer_is_notified_with_balance_and_transaction(
        self,
    ):
        self.balance.register_observer(self.observer)
        transaction = Transaction(80, INCOME)

        self.balance.apply_transaction(transaction)

        self.observer.update.assert_called_once_with(80, transaction)

    def test_every_observer_is_notified(self):
        second = Mock()
        self.balance.register_observer(self.observer)
        self.balance.register_observer(second)

        self.balance.apply_transaction(Transaction(10, INCOME))

        self.observer.update.assert_called_once()
        second.update.assert_called_once()

    def test_registering_twice_notifies_only_once(self):
        self.balance.register_observer(self.observer)
        self.balance.register_observer(self.observer)

        self.balance.apply_transaction(Transaction(10, INCOME))

        self.observer.update.assert_called_once()

    def test_removed_observer_is_no_longer_notified(self):
        self.balance.register_observer(self.observer)
        self.balance.remove_observer(self.observer)

        self.balance.apply_transaction(Transaction(10, INCOME))

        self.observer.update.assert_not_called()

    def test_removing_an_unknown_observer_is_harmless(self):
        self.balance.remove_observer(self.observer)

    def test_reset_keeps_observers_registered(self):
        self.balance.register_observer(self.observer)
        self.balance.reset()

        self.balance.apply_transaction(Transaction(10, INCOME))

        self.observer.update.assert_called_once()

    def test_failed_transaction_changes_nothing_and_notifies_nobody(self):
        self.balance.register_observer(self.observer)

        with self.assertRaises(ValueError):
            self.balance.apply_transaction(Transaction(-5, EXPENSE))

        self.assertEqual(self.balance.get_balance(), 0.0)
        self.observer.update.assert_not_called()

    def test_add_income_alone_does_not_notify(self):
        # Observers receive a Transaction, so only apply_transaction notifies.
        self.balance.register_observer(self.observer)
        self.balance.add_income(10)
        self.observer.update.assert_not_called()

    def test_observer_may_unsubscribe_while_being_notified(self):
        self.observer.update.side_effect = (
            lambda balance, transaction: self.balance.remove_observer(
                self.observer
            )
        )
        other = Mock()
        self.balance.register_observer(self.observer)
        self.balance.register_observer(other)

        self.balance.apply_transaction(Transaction(10, INCOME))

        other.update.assert_called_once()


if __name__ == "__main__":
    unittest.main()
