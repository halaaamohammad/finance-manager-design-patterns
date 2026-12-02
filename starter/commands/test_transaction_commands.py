import unittest
from unittest.mock import Mock

from balance.balance import Balance
from commands.transaction_command import ApplyTransactionCommand, Command
from commands.transaction_manager import TransactionManager
from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory

INCOME = TransactionCategory.INCOME
EXPENSE = TransactionCategory.EXPENSE


class TestApplyTransactionCommand(unittest.TestCase):
    """The balance is injected, so a Mock is enough: no singleton needed."""

    def setUp(self):
        self.balance = Mock()
        self.transaction = Transaction(75, EXPENSE)
        self.command = ApplyTransactionCommand(self.balance, self.transaction)

    def test_command_interface_cannot_be_instantiated(self):
        with self.assertRaises(TypeError):
            Command()

    def test_execute_applies_the_transaction(self):
        self.command.execute()
        self.balance.apply_transaction.assert_called_once_with(
            self.transaction
        )

    def test_execute_does_nothing_until_called(self):
        self.balance.apply_transaction.assert_not_called()

    def test_undo_applies_the_inverse_transaction(self):
        self.command.undo()
        self.balance.apply_transaction.assert_called_once_with(
            Transaction(75, INCOME)
        )


class TestTransactionManager(unittest.TestCase):

    def setUp(self):
        self.balance = Balance.get_instance()
        self.balance.reset()
        self.balance.clear_observers()
        self.manager = TransactionManager(self.balance)

    def tearDown(self):
        self.balance.clear_observers()

    def test_new_manager_has_nothing_to_undo_or_redo(self):
        self.assertFalse(self.manager.can_undo)
        self.assertFalse(self.manager.can_redo)

    def test_undo_and_redo_on_empty_history_return_false(self):
        self.assertFalse(self.manager.undo())
        self.assertFalse(self.manager.redo())

    def test_apply_updates_the_balance(self):
        self.manager.apply(Transaction(100, INCOME))
        self.manager.apply(Transaction(30, EXPENSE))
        self.assertEqual(self.balance.get_balance(), 70)
        self.assertTrue(self.manager.can_undo)

    def test_undo_restores_the_previous_balance(self):
        self.manager.apply(Transaction(100, INCOME))
        self.manager.apply(Transaction(30, EXPENSE))

        self.assertTrue(self.manager.undo())

        self.assertEqual(self.balance.get_balance(), 100)
        self.assertTrue(self.manager.can_redo)

    def test_redo_reapplies_the_undone_transaction(self):
        self.manager.apply(Transaction(100, INCOME))
        self.manager.undo()

        self.assertTrue(self.manager.redo())

        self.assertEqual(self.balance.get_balance(), 100)
        self.assertFalse(self.manager.can_redo)

    def test_undo_goes_back_one_transaction_at_a_time(self):
        for amount in (10, 20, 30):
            self.manager.apply(Transaction(amount, INCOME))

        self.manager.undo()
        self.assertEqual(self.balance.get_balance(), 30)
        self.manager.undo()
        self.assertEqual(self.balance.get_balance(), 10)
        self.manager.undo()
        self.assertEqual(self.balance.get_balance(), 0)
        self.assertFalse(self.manager.undo())

    def test_new_transaction_clears_the_redo_history(self):
        self.manager.apply(Transaction(100, INCOME))
        self.manager.undo()

        self.manager.apply(Transaction(5, INCOME))

        self.assertFalse(self.manager.can_redo)
        self.assertFalse(self.manager.redo())

    def test_failed_transaction_leaves_history_and_balance_untouched(self):
        self.manager.apply(Transaction(100, INCOME))
        self.manager.undo()

        with self.assertRaises(ValueError):
            self.manager.apply(Transaction(-1, INCOME))

        self.assertEqual(self.balance.get_balance(), 0)
        self.assertFalse(self.manager.can_undo)
        self.assertTrue(self.manager.can_redo)

    def test_undo_notifies_observers_with_the_inverse_transaction(self):
        observer = Mock()
        self.manager.apply(Transaction(100, INCOME))
        self.balance.register_observer(observer)

        self.manager.undo()

        observer.update.assert_called_once_with(0, Transaction(100, EXPENSE))

    def test_manager_works_with_an_injected_fake_balance(self):
        fake_balance = Mock()
        manager = TransactionManager(fake_balance)
        transaction = Transaction(20, INCOME)

        manager.apply(transaction)
        manager.undo()
        manager.redo()

        applied = [
            call.args[0]
            for call in fake_balance.apply_transaction.call_args_list
        ]
        self.assertEqual(
            applied, [transaction, transaction.inverse(), transaction]
        )


if __name__ == "__main__":
    unittest.main()
