# Guide: Day 2, numbers that handle money

Start from a copy of your Day 1 `code/` folder: `requirements.txt`, `main.py` and `test_main.py`. You will change `main.py` and `test_main.py`; `requirements.txt` stays `pytest==8.3.4`. Run every command from inside `code/`.

## Step 1: Install the test runner

```bash
pip install -r requirements.txt
```

Nothing new to install: `decimal` ships with Python.

## Step 2: Import Decimal and define a cent

At the top of `main.py`, under the docstring, add:

```python
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")
```

`CENT` is a template for `quantize`: "two places after the decimal point". It is built from the string `"0.01"`, never the float `0.01`.

## Step 3: Write to_amount()

```python
def to_amount(text):
    """Turn typed text such as "12.5" into an exact amount in cents: Decimal("12.50").

    Halves round away from zero: "2.665" becomes 2.67.
    """
    amount = Decimal(text)
    if not amount.is_finite():
        raise ValueError(f"not a money amount: {text!r}")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)
```

- `Decimal(text)` parses the digits exactly. It also accepts `"NaN"` and `"Infinity"`, so the `is_finite()` check turns those into a `ValueError`.
- `quantize(CENT, rounding=ROUND_HALF_UP)` rounds to two places, with halves going away from zero. Leave out `rounding=` and you get `ROUND_HALF_EVEN` instead.

## Step 4: Add a total line

`format_expense` stays as it was; its `.2f` spec formats a `Decimal` just like a float. Below it, add:

```python
def format_total(total):
    """Return the total line, with the amount under the expense amounts."""
    return f"{'TOTAL':<34} {total:>8.2f}"
```

An expense line is 43 characters with the amount in the last 8. `TOTAL` padded to 34, one space, then 8 for the amount gives the same 43, so the amounts line up.

## Step 5: Use amounts in main()

Replace `main()` with:

```python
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
```

Keep the `if __name__ == "__main__":` guard at the bottom. Run it:

```bash
python main.py
```

Expected output:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
2026-03-14  sticker      #gifts        0.10
2026-03-14  stamp        #post         0.20
TOTAL                                 12.80
float   0.1 + 0.2 = 0.30000000000000004
Decimal 0.1 + 0.2 = 0.30
```

## Step 6: Update the imports in the tests

At the top of `test_main.py`:

```python
import importlib
import math
from decimal import Decimal, InvalidOperation

import pytest

import main
from main import CENT, format_expense, format_total, to_amount
```

Change the first test to pass a real amount, and replace the old `main()` output test (it now prints seven lines; Step 9 has the new one):

```python
def test_format_expense_builds_aligned_line():
    line = format_expense("2026-03-14", "lunch", "food", to_amount("12.5"))
    assert line == "2026-03-14  lunch        #food        12.50"
```

## Step 7: Test to_amount()

```python
def test_to_amount_pads_to_cents():
    assert to_amount("12.5") == Decimal("12.50")
    assert str(to_amount("12.5")) == "12.50"
    assert str(to_amount("3")) == "3.00"


def test_equal_decimals_can_print_differently():
    assert Decimal("12.5") == Decimal("12.50")
    assert str(Decimal("12.5")) != str(Decimal("12.50"))


def test_to_amount_rounds_half_up():
    assert to_amount("2.665") == Decimal("2.67")
    assert to_amount("0.005") == Decimal("0.01")
    assert to_amount("12.499") == Decimal("12.50")


def test_default_quantize_rounds_half_to_even():
    assert Decimal("2.665").quantize(CENT) == Decimal("2.66")
    assert Decimal("2.675").quantize(CENT) == Decimal("2.68")
```

The `str()` checks matter: `==` on Decimals ignores trailing zeros, so only the printed text proves the amount has two places.

Then the bad inputs. `with pytest.raises(SomeError):` passes only if the code inside raises that error:

```python
def test_to_amount_ignores_surrounding_spaces():
    assert to_amount("  12.5 ") == Decimal("12.50")


def test_to_amount_rejects_nan_and_infinity():
    for text in ["NaN", "Infinity", "-inf"]:
        with pytest.raises(ValueError):
            to_amount(text)


def test_to_amount_rejects_words():
    with pytest.raises(InvalidOperation):
        to_amount("twelve")
```

## Step 8: Compare float and Decimal totals

```python
def test_float_point_one_plus_point_two_is_not_point_three():
    assert 0.1 + 0.2 != 0.3
    assert 0.1 + 0.2 == 0.30000000000000004
    assert to_amount("0.1") + to_amount("0.2") == Decimal("0.30")


def test_ten_dimes_make_a_dollar_only_with_decimal():
    total = 0.0
    for _ in range(10):
        total += 0.1
    assert total == 0.9999999999999999
    assert total != 1.0
    assert sum([to_amount("0.1")] * 10) == Decimal("1.00")


def test_float_rounds_two_point_six_seven_five_down():
    assert round(2.675, 2) == 2.67
    assert f"{2.675:.2f}" == "2.67"
    assert to_amount("2.675") == Decimal("2.68")


def test_decimal_from_float_keeps_the_float_error():
    assert Decimal(0.1) != Decimal("0.1")
    assert str(Decimal(0.1)) == "0.1000000000000000055511151231257827021181583404541015625"


def test_float_to_whole_cents_loses_a_cent():
    assert 4.35 * 100 == 434.99999999999994
    assert int(4.35 * 100) == 434
    assert int(to_amount("4.35") * 100) == 435


def test_decimal_refuses_float_but_accepts_int():
    with pytest.raises(TypeError):
        to_amount("1.10") + 0.1
    assert to_amount("1.10") + 2 == Decimal("3.10")
    assert to_amount("2.50") * 3 == Decimal("7.50")


def test_float_compares_with_a_tolerance():
    assert math.isclose(0.1 + 0.2, 0.3)
```

`int()` does not round, it drops everything after the point, which is why the float cents test lands on `434`.

## Step 9: Test the total line and the new output

```python
def test_format_total_lines_up_with_amounts():
    expense = format_expense("2026-03-14", "lunch", "food", to_amount("12.5"))
    total = format_total(Decimal("12.80"))
    assert total == "TOTAL" + " " * 33 + "12.80"
    assert len(total) == len(expense)


def test_main_prints_ledger_and_comparison(capsys):
    main.main()
    out = capsys.readouterr().out
    assert out == (
        "Pocket Ledger\n"
        "2026-03-14  lunch        #food        12.50\n"
        "2026-03-14  sticker      #gifts        0.10\n"
        "2026-03-14  stamp        #post         0.20\n"
        "TOTAL" + " " * 33 + "12.80\n"
        "float   0.1 + 0.2 = 0.30000000000000004\n"
        "Decimal 0.1 + 0.2 = 0.30\n"
    )
```

`" " * 33` builds 33 spaces, which is easier to get right than counting them by eye. Keep `test_amount_always_has_two_decimals`, `test_long_description_is_not_cut` and `test_importing_main_prints_nothing` from Day 1 unchanged.

## Step 10: Check your work

```bash
python -m pytest -v
```

Success is `20 passed` with every test marked `PASSED`. Then:

```bash
python main.py
```

It prints the seven lines from Step 5. The full files are [main.py](code/main.py) and [test_main.py](code/test_main.py).
