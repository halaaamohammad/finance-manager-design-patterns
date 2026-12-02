# balance.py

import math
import threading
from numbers import Real
from typing import List, Optional

from balance.balance_observer import IBalanceObserver
from balance.currency import format_currency
from transaction.transaction_category import TransactionCategory


class Balance:
    """Singleton balance; also the Subject of the Observer pattern."""

    _instance: Optional["Balance"] = None
    _lock = threading.Lock()

    def __init__(self):
        """Initialize the balance. Prevent direct instantiation."""
        if Balance._instance is not None:
            raise RuntimeError(
                "Balance is a singleton; use Balance.get_instance()."
            )
        self._balance = 0.0
        self._observers: List[IBalanceObserver] = []
        Balance._instance = self

    @classmethod
    def get_instance(cls) -> "Balance":
        """Return the single Balance, created on first use (thread-safe)."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls()
        return cls._instance

    # --- Observer pattern: subject side ---

    def register_observer(self, observer: IBalanceObserver) -> None:
        """Subscribe ``observer`` to balance changes (once only)."""
        if observer not in self._observers:
            self._observers.append(observer)

    def remove_observer(self, observer: IBalanceObserver) -> None:
        """Unsubscribe ``observer`` (ignored if it was not registered)."""
        if observer in self._observers:
            self._observers.remove(observer)

    def clear_observers(self) -> None:
        """Remove every registered observer."""
        self._observers.clear()

    def _notify_observers(self, transaction) -> None:
        # Iterate over a copy so observers may unsubscribe while notified.
        for observer in list(self._observers):
            observer.update(self._balance, transaction)

    # --- Balance operations ---

    @staticmethod
    def _validate_amount(amount) -> None:
        """Raise ValueError unless ``amount`` is a finite number above zero."""
        is_number = isinstance(amount, Real) and not isinstance(amount, bool)
        if not is_number or not math.isfinite(amount) or amount <= 0:
            raise ValueError(
                f"Amount must be a positive number, got {amount!r}."
            )

    def reset(self):
        """Reset the net balance to zero (observers stay registered)."""
        self._balance = 0.0

    def add_income(self, amount):
        """Add income to the balance."""
        self._validate_amount(amount)
        self._balance += amount

    def add_expense(self, amount):
        """Subtract expense from the balance."""
        self._validate_amount(amount)
        self._balance -= amount

    def apply_transaction(self, transaction):
        """
        Apply a Transaction to update the balance, then notify observers.

        Args:
            transaction (Transaction): The transaction to apply.

        Raises:
            ValueError: if the amount is invalid or the category unsupported.
        """
        if transaction.category == TransactionCategory.INCOME:
            self.add_income(transaction.amount)
        elif transaction.category == TransactionCategory.EXPENSE:
            self.add_expense(transaction.amount)
        else:
            raise ValueError(
                f"Unsupported transaction category: {transaction.category!r}."
            )
        self._notify_observers(transaction)

    def get_balance(self):
        """Get the current net balance."""
        return self._balance

    def summary(self):
        """Return a summary string of the net balance."""
        return f"Net balance: {format_currency(self._balance)}"
