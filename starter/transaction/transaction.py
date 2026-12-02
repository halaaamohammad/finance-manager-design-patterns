# transaction.py

from transaction.transaction_category import TransactionCategory


class Transaction:
    """Represents a financial transaction with an amount and category."""

    def __init__(self, amount, category: TransactionCategory):
        self.amount = amount
        self.category = category

    def inverse(self) -> "Transaction":
        """Return the transaction that cancels this one out.

        Used by the Command pattern to undo an applied transaction.

        Raises:
            ValueError: if the category is not INCOME or EXPENSE.
        """
        if self.category == TransactionCategory.INCOME:
            return Transaction(self.amount, TransactionCategory.EXPENSE)
        if self.category == TransactionCategory.EXPENSE:
            return Transaction(self.amount, TransactionCategory.INCOME)
        raise ValueError(
            f"Cannot invert a transaction of category {self.category!r}."
        )

    def __str__(self):
        return f"Transaction(${self.amount}, category='{self.category}')"

    def __repr__(self):
        return f"Transaction({self.amount!r}, {self.category!r})"

    def __eq__(self, other):
        if not isinstance(other, Transaction):
            return NotImplemented
        return self.amount == other.amount and self.category == other.category

    def __hash__(self):
        return hash((self.amount, self.category))
