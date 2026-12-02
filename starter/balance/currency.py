"""Small helper for showing amounts of money consistently."""


def format_currency(amount: float) -> str:
    """Format ``amount`` as dollars, e.g. 1375 -> '$1,375.00', -40 -> '-$40.00'."""
    sign = "-" if amount < 0 else ""
    return f"{sign}${abs(amount):,.2f}"
