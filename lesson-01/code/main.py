"""Pocket Ledger, day 1: print one formatted expense line."""


def format_expense(day, description, category, amount):
    """Return one aligned ledger line, for example:

    2026-03-14  lunch        #food        12.50
    """
    return f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"


def main():
    day = "2026-03-14"
    description = "lunch"
    category = "food"
    amount = 12.5

    print("Pocket Ledger")
    print(format_expense(day, description, category, amount))


if __name__ == "__main__":
    main()
