import unittest

from balance.balance import Balance
from balance.balance_observer import (
    IBalanceObserver,
    LowBalanceAlertObserver,
    PrintBalanceObserver,
    PrintObserver,
)
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory

INCOME = TransactionCategory.INCOME
EXPENSE = TransactionCategory.EXPENSE


class TestObserverInterface(unittest.TestCase):

    def test_interface_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            IBalanceObserver()

    def test_print_balance_observer_is_an_alias_of_print_observer(self):
        self.assertIs(PrintBalanceObserver, PrintObserver)


class TestPrintObserver(unittest.TestCase):

    def test_prints_transaction_and_new_balance(self):
        messages = []
        observer = PrintObserver(output=messages.append)

        observer.update(1375, Transaction(1200, INCOME))

        self.assertEqual(
            messages,
            [
                "Transaction($1200, category='TransactionCategory.INCOME') "
                "-> balance: $1,375.00"
            ],
        )

    def test_prints_when_registered_on_the_balance(self):
        balance = Balance.get_instance()
        balance.reset()
        balance.clear_observers()
        messages = []
        balance.register_observer(PrintObserver(output=messages.append))

        balance.apply_transaction(Transaction(50, INCOME))
        balance.apply_transaction(Transaction(20, EXPENSE))
        balance.clear_observers()

        self.assertEqual(len(messages), 2)
        self.assertTrue(messages[1].endswith("balance: $30.00"))


class TestLowBalanceAlertObserver(unittest.TestCase):

    def setUp(self):
        self.messages = []
        self.observer = LowBalanceAlertObserver(
            threshold=100, output=self.messages.append
        )

    def test_no_alert_above_the_threshold(self):
        self.observer.update(150, Transaction(150, INCOME))
        self.assertFalse(self.observer.alert_triggered)
        self.assertEqual(self.messages, [])

    def test_no_alert_exactly_at_the_threshold(self):
        self.observer.update(100, Transaction(100, INCOME))
        self.assertFalse(self.observer.alert_triggered)

    def test_alert_message_is_emitted_below_the_threshold(self):
        self.observer.update(40, Transaction(60, EXPENSE))
        self.assertTrue(self.observer.alert_triggered)
        self.assertEqual(
            self.messages,
            ["ALERT: balance $40.00 is below the $100.00 threshold!"],
        )

    def test_alert_clears_when_balance_recovers(self):
        self.observer.update(40, Transaction(60, EXPENSE))
        self.observer.update(240, Transaction(200, INCOME))
        self.assertFalse(self.observer.alert_triggered)
        self.assertEqual(len(self.messages), 1)

    def test_negative_balance_triggers_an_alert(self):
        self.observer.update(-30, Transaction(30, EXPENSE))
        self.assertTrue(self.observer.alert_triggered)

    def test_starts_without_an_alert(self):
        self.assertFalse(self.observer.alert_triggered)


if __name__ == "__main__":
    unittest.main()
