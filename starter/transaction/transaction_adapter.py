# transaction_adapter.py

from transaction.transaction import Transaction
from transaction.transaction_category import TransactionCategory

# Maps the type labels used by external systems to our own categories.
_CATEGORY_BY_EXTERNAL_TYPE = {
    "income": TransactionCategory.INCOME,
    "expense": TransactionCategory.EXPENSE,
}


class TransactionAdapter:
    """Adapter: makes a third-party transaction usable as a Transaction.

    The external object only needs ``amount`` and ``typ`` attributes, so the
    same adapter works for any provider that follows that shape.
    """

    def __init__(self, external_transaction):
        self.external_transaction = external_transaction

    def to_transaction(self) -> Transaction:
        """Convert an external transaction to a standard Transaction.

        Raises:
            ValueError: if the external object lacks ``amount``/``typ`` or
                its type is not one we understand.
        """
        try:
            amount = self.external_transaction.amount
            external_type = self.external_transaction.typ
        except AttributeError as error:
            raise ValueError(
                "External transaction must provide 'amount' and 'typ'."
            ) from error

        category = _CATEGORY_BY_EXTERNAL_TYPE.get(str(external_type).lower())
        if category is None:
            raise ValueError(
                f"Unsupported external transaction type: {external_type!r}."
            )
        return Transaction(amount, category)
