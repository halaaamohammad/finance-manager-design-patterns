# transaction_command.py

from abc import ABC, abstractmethod


class Command(ABC):
    """Command interface: an action that can be executed and undone."""

    @abstractmethod
    def execute(self) -> None:
        """Perform the action."""

    @abstractmethod
    def undo(self) -> None:
        """Reverse the action."""


class ApplyTransactionCommand(Command):
    """Applies a Transaction to a balance, and knows how to take it back.

    The balance is injected (dependency injection), so the command works with
    the real Balance singleton or with a test double. All it needs is an object
    with an ``apply_transaction(transaction)`` method.
    """

    def __init__(self, balance, transaction):
        self._balance = balance
        self._transaction = transaction

    def execute(self) -> None:
        """Apply the transaction to the balance."""
        self._balance.apply_transaction(self._transaction)

    def undo(self) -> None:
        """Cancel the transaction by applying its inverse."""
        self._balance.apply_transaction(self._transaction.inverse())
