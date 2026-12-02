"""Pocket Ledger, day 2: exact money amounts with Decimal."""

from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def to_amount(text):
    """Turn typed text such as "12.5" into an exact amount in cents: Decimal("12.50").

    Halves round away from zero: "2.665" becomes 2.67.
    """
    amount = Decimal(text)
    if not amount.is_finite():
        raise ValueError(f"not a money amount: {text!r}")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def format_expense(day, description, category, amount):
    """Return one aligned ledger line, for example:

    2026-03-14  lunch        #food        12.50
    """
    return f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"


def format_total(total):
    """Return the total line, with the amount under the expense amounts."""
    return f"{'TOTAL':<34} {total:>8.2f}"


def main():
    day = "2026-03-14"
    lunch = to_amount("12.5")
    sticker = to_amount("0.1")
    stamp = to_amount("0.2")

    print("Pocket Ledger")
    print(format_expense(day, "lunch", "food", lunch))
    print(format_expense(day, "sticker", "gifts", sticker))
    print(format_expense(day, "stamp", "post", stamp))
    print(format_total(lunch + sticker + stamp))
    print(f"float   0.1 + 0.2 = {0.1 + 0.2}")
    print(f"Decimal 0.1 + 0.2 = {sticker + stamp}")


if __name__ == "__main__":
    main()
