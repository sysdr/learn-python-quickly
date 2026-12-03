"""Pocket Ledger, day 3: turn a typed line into an amount, a note and a category."""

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


def parse_line(line):
    """Split a typed line such as "12.50 lunch #food" into (amount, description, category).

    The first word is the amount. The last word is the category if it starts
    with "#". The words in between are the description. With no tag, the
    category is "".
    """
    words = line.split()
    if not words:
        raise ValueError("empty line: expected something like 12.50 lunch #food")
    amount = to_amount(words[0])
    category = ""
    if words[-1].startswith("#"):
        category = words[-1][1:].lower()
        words = words[:-1]
    description = " ".join(words[1:])
    return amount, description, category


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
    print("Pocket Ledger")

    amount, description, category = parse_line("12.5 lunch #Food")
    print(format_expense(day, description, category, amount))
    total = amount

    amount, description, category = parse_line("  3.2   bus to work   #travel  ")
    print(format_expense(day, description, category, amount))
    total += amount

    amount, description, category = parse_line("1.5 pencils #2 #office")
    print(format_expense(day, description, category, amount))
    total += amount

    print(format_total(total))


if __name__ == "__main__":
    main()
