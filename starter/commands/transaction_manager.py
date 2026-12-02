# transaction_manager.py

from typing import List

from commands.transaction_command import ApplyTransactionCommand, Command


class TransactionManager:
    """Invoker of the Command pattern: applies transactions with undo and redo."""

    def __init__(self, balance):
        self._balance = balance
        self._undo_stack: List[Command] = []
        self._redo_stack: List[Command] = []

    @property
    def can_undo(self) -> bool:
        """True if there is a transaction that can be undone."""
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        """True if there is an undone transaction that can be redone."""
        return bool(self._redo_stack)

    def apply(self, transaction) -> None:
        """Apply ``transaction`` and remember it so it can be undone.

        If applying fails the history is left untouched. A new transaction
        clears the redo history, as in most editors.
        """
        command = ApplyTransactionCommand(self._balance, transaction)
        command.execute()
        self._undo_stack.append(command)
        self._redo_stack.clear()

    def undo(self) -> bool:
        """Undo the most recent transaction. Returns False if there is none."""
        if not self._undo_stack:
            return False
        command = self._undo_stack.pop()
        command.undo()
        self._redo_stack.append(command)
        return True

    def redo(self) -> bool:
        """Re-apply the most recently undone transaction. False if none."""
        if not self._redo_stack:
            return False
        command = self._redo_stack.pop()
        command.execute()
        self._undo_stack.append(command)
        return True
