# balance_observer.py

from abc import ABC, abstractmethod
from typing import Callable

from balance.currency import format_currency


class IBalanceObserver(ABC):
    """Observer interface: anything that wants to hear about balance changes."""

    @abstractmethod
    def update(self, balance, transaction):
        """Handle a balance update.

        Args:
            balance: the new net balance (a number).
            transaction: the Transaction that caused the change.
        """


class PrintObserver(IBalanceObserver):
    """Prints a line every time the balance changes.

    The output function is injected (dependency injection), so tests can
    collect the messages instead of writing to the console.
    """

    def __init__(self, output: Callable[[str], None] = print):
        self._output = output

    def update(self, balance, transaction):
        """Print balance update message."""
        self._output(f"{transaction} -> balance: {format_currency(balance)}")


class LowBalanceAlertObserver(IBalanceObserver):
    """Raises an alert while the balance is below ``threshold``."""

    def __init__(self, threshold, output: Callable[[str], None] = print):
        self.threshold = threshold
        self.alert_triggered = False
        self._output = output

    def update(self, balance, transaction):
        """Alert if balance drops below threshold.

        ``alert_triggered`` follows the balance: it is True while the balance
        is below the threshold and goes back to False once it recovers.
        """
        self.alert_triggered = balance < self.threshold
        if self.alert_triggered:
            self._output(
                f"ALERT: balance {format_currency(balance)} is below the "
                f"{format_currency(self.threshold)} threshold!"
            )


# The assignment text calls the printing observer "PrintBalance"; keep both names.
PrintBalanceObserver = PrintObserver
