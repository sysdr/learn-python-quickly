# Guide: Day 3, parsing an expense line

Start from a copy of your Day 2 `code/` folder: `requirements.txt`, `main.py` and `test_main.py`. You will change `main.py` and `test_main.py`; `requirements.txt` stays `pytest==8.3.4`. Run every command from inside `code/`.

## Step 1: Install the test runner

```bash
pip install -r requirements.txt
```

Nothing new to install: every string method in this lesson is built into Python.

## Step 2: Update the module docstring

Change the first line of `main.py` to describe today's job:

```python
"""Pocket Ledger, day 3: turn a typed line into an amount, a note and a category."""
```

The imports, `CENT` and `to_amount()` stay exactly as they were on Day 2.

## Step 3: Write parse_line()

Add this function directly below `to_amount()`:

```python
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
```

- `line.split()` has no argument on purpose: it treats any run of spaces, tabs or newlines as one separator and ignores them at both ends.
- `words[-1]` is the last word. `[1:]` slices off the `#`, and `.lower()` makes `#Food` and `#food` one category.
- `words[:-1]` is every word except the last, so the tag does not leak into the description.
- The `return` line builds a tuple of three values.

`format_expense()` and `format_total()` stay unchanged.

## Step 4: Parse typed lines in main()

Replace `main()` with:

```python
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
```

Each `parse_line(...)` call returns a tuple, and `amount, description, category = ...` unpacks it into three names. The Day 2 float comparison lines are gone; that lesson is pinned by its tests. Keep the `if __name__ == "__main__":` guard at the bottom and run:

```bash
python main.py
```

Expected output:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
2026-03-14  bus to work  #travel       3.20
2026-03-14  pencils #2   #office       1.50
TOTAL                                 17.20
```

The messy spacing in the second line and the capital in `#Food` have both disappeared.

## Step 5: Import parse_line in the tests

In `test_main.py`, change the `from main import` line to:

```python
from main import CENT, format_expense, format_total, parse_line, to_amount
```

Delete `test_main_prints_ledger_and_comparison`; Step 8 replaces it. Keep every other Day 2 test.

## Step 6: Test parse_line()

Add these at the end of `test_main.py`:

```python
def test_parse_line_splits_amount_note_and_tag():
    assert parse_line("12.50 lunch #food") == (Decimal("12.50"), "lunch", "food")


def test_parse_line_returns_a_tuple_you_can_unpack():
    result = parse_line("12.5 lunch #food")
    assert type(result) is tuple
    assert len(result) == 3
    amount, description, category = result
    assert str(amount) == "12.50"
    assert description == "lunch"
    assert category == "food"


def test_parse_line_ignores_extra_whitespace():
    line = "  3.2   bus to   work\t#travel \n"
    assert parse_line(line) == (Decimal("3.20"), "bus to work", "travel")
```

Comparing against a whole tuple checks all three parts in one `assert`. In the whitespace test, `\t` is a tab and `\n` a newline, the characters a file or a terminal would hand you.

Then the edge cases of the format:

```python
def test_parse_line_lowercases_only_the_category():
    assert parse_line("12 Lunch with Sam #Food") == (Decimal("12.00"), "Lunch with Sam", "food")
    assert parse_line("12 lunch #FOOD")[2] == "food"


def test_only_the_last_word_can_be_the_category():
    assert parse_line("1.5 pencils #2 #office") == (Decimal("1.50"), "pencils #2", "office")


def test_parse_line_without_a_tag_gives_an_empty_category():
    assert parse_line("4 coffee") == (Decimal("4.00"), "coffee", "")
    assert parse_line("5 #1 fan mug") == (Decimal("5.00"), "#1 fan mug", "")


def test_parse_line_with_only_a_tag_gives_an_empty_description():
    assert parse_line("4 #coffee") == (Decimal("4.00"), "", "coffee")


def test_parse_line_rejects_a_blank_line():
    for line in ["", "   ", "\n"]:
        with pytest.raises(ValueError):
            parse_line(line)


def test_parse_line_needs_the_amount_first():
    with pytest.raises(InvalidOperation):
        parse_line("lunch 12.50 #food")
```

`[2]` picks the third item of the tuple, the category. The last test passes because `to_amount("lunch")` raises `InvalidOperation`, exactly as on Day 2.

## Step 7: Pin the string behaviour

These tests do not call your code; they record how Python's strings behave, so the surprises live in the test suite:

```python
def test_split_with_a_separator_keeps_empty_strings():
    assert "12.50  lunch".split(" ") == ["12.50", "", "lunch"]
    assert "12.50  lunch".split() == ["12.50", "lunch"]
    assert " 12.50 ".split(" ") == ["", "12.50", ""]
    assert "   ".split() == []
```

```python
def test_strip_removes_characters_not_a_suffix():
    assert "  lunch \n".strip() == "lunch"
    assert "12.50 food #food".rstrip(" #food") == "12.50"
    assert "12.50 food #food".removesuffix(" #food") == "12.50 food"


def test_slices_never_raise_but_indexes_do():
    tag = "#food"
    assert tag[0] == "#"
    assert tag[-1] == "d"
    assert tag[1:] == "food"
    assert "2026-03-14"[:4] == "2026"
    assert "2026-03-14"[5:7] == "03"
    assert "#"[1:] == ""
    with pytest.raises(IndexError):
        ""[0]


def test_startswith_is_safe_on_an_empty_string():
    assert "".startswith("#") is False
    assert "#food".startswith("#")
    assert "@home".startswith(("#", "@"))


def test_string_methods_return_new_strings():
    tag = "#Food"
    tag.lower()
    assert tag == "#Food"
    tag = tag.lower()
    assert tag == "#food"


def test_casefold_matches_more_than_lower():
    assert "Straße".lower() != "STRASSE".lower()
    assert "Straße".casefold() == "STRASSE".casefold() == "strasse"
```

`ß` is a non-ASCII character; Python reads source files as UTF-8, so save `test_main.py` as UTF-8 (the default in every modern editor).

## Step 8: Test the new output

```python
def test_main_prints_parsed_ledger(capsys):
    main.main()
    out = capsys.readouterr().out
    assert out == (
        "Pocket Ledger\n"
        "2026-03-14  lunch        #food        12.50\n"
        "2026-03-14  bus to work  #travel       3.20\n"
        "2026-03-14  pencils #2   #office       1.50\n"
        "TOTAL" + " " * 33 + "17.20\n"
    )
```

`test_importing_main_prints_nothing` from Day 1 stays as it is and still passes.

## Step 9: Check your work

```bash
python -m pytest -v
```

Success is `35 passed` with every test marked `PASSED`. Then:

```bash
python main.py
```

It prints the five lines from Step 4. The full files are [main.py](code/main.py) and [test_main.py](code/test_main.py).
