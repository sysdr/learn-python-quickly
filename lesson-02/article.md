# Day 2: Numbers That Handle Money: int, float and Decimal

Yesterday's ledger stored the lunch as the float `12.5`. It printed fine, but floats cannot hold most money amounts exactly, and the error shows up the moment you add a few of them. Today Pocket Ledger gets one new function, `to_amount()`, that turns typed text like `"12.5"` into the exact amount `Decimal("12.50")`. The one idea: **money enters your program as text and becomes a `Decimal` straight away, never a float.**

Here is what `python main.py` prints by the end:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
2026-03-14  sticker      #gifts        0.10
2026-03-14  stamp        #post         0.20
TOTAL                                 12.80
float   0.1 + 0.2 = 0.30000000000000004
Decimal 0.1 + 0.2 = 0.30
```

The last two lines are the whole lesson in miniature. Every result in this article comes from Python 3.12, the course version.

## Why 0.1 + 0.2 is not 0.3

A float stores numbers in binary. Just as 1/3 never ends in decimal (0.3333…), 1/10 never ends in binary, so `0.1` is stored as the nearest binary fraction.

You can see the stored value by asking `Decimal` to copy the float digit for digit:

```python
Decimal(0.1)
# Decimal('0.1000000000000000055511151231257827021181583404541015625')
```

`0.2` is slightly off too. Add the two and the errors pile up, so the sum lands just above the float Python uses for `0.3`, and prints as `0.30000000000000004`.

## Where it bites real money

The tests pin four failures you would actually hit in a ledger:

| Float code | Result | What you expected |
|------------|--------|-------------------|
| `0.1 + 0.2 == 0.3` | `False` | `True` |
| `total += 0.1`, ten times (ten 10-cent items) | `0.9999999999999999` | `1.0` |
| `round(2.675, 2)` and `f"{2.675:.2f}"` | `2.67` | `2.68` |
| `int(4.35 * 100)`, converting to whole cents | `434` | `435` |

The last two rows are the sneaky ones. `2.675` is stored as `2.67499999…`, so `round()` and `.2f` both go down. `4.35 * 100` comes out as `434.99999999999994`, and `int()` simply drops everything after the point. Nothing crashes, the output looks tidy, and a cent is gone.

If you must compare two floats, use `math.isclose(0.1 + 0.2, 0.3)`, which allows a tiny tolerance. That is fine for measurements, but a ledger that is "close" to balancing is not balanced.

{{diagram:two-paths}}

## to_amount(): text in, exact cents out

`Decimal` from the standard `decimal` module stores base-10 digits, so `Decimal("0.1")` is exactly one tenth. The key is building it from **text**: `Decimal(0.1)` would faithfully copy the float's error, and the tests check that `Decimal(0.1) != Decimal("0.1")`.

```python
CENT = Decimal("0.01")


def to_amount(text):
    """Turn typed text such as "12.5" into an exact amount in cents: Decimal("12.50").

    Halves round away from zero: "2.665" becomes 2.67.
    """
    amount = Decimal(text)
    if not amount.is_finite():
        raise ValueError(f"not a money amount: {text!r}")
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)
```

`quantize(CENT)` means "round to the same number of decimal places as `0.01`". Every amount leaves `to_amount()` with exactly two places: `"12.5"` becomes `12.50`, `"3"` becomes `3.00`, and `"12.499"` becomes `12.50`. Surrounding spaces are fine, because `Decimal` strips them itself.

A `Decimal` remembers its decimal places: `Decimal("12.5") == Decimal("12.50")` is `True`, yet `str()` gives `12.5` and `12.50`. Quantizing on the way in means `str()` of any amount from `to_amount()` already shows two places.

## Pick the rounding rule on purpose

`quantize` has a default rule, and it is probably not the one you expect:

| Call | `"2.665"` | `"2.675"` |
|------|-----------|-----------|
| `quantize(CENT)` (default, `ROUND_HALF_EVEN`) | `2.66` | `2.68` |
| `quantize(CENT, rounding=ROUND_HALF_UP)` | `2.67` | `2.68` |

`ROUND_HALF_EVEN`, often called banker's rounding, sends an exact half to the even neighbour, so over many values the roundings cancel out. `ROUND_HALF_UP` sends halves away from zero, which is what most people do by hand. Neither is wrong; the bug is not knowing which one you got. Writing `rounding=` in the call makes the rule visible in code review.

## One door for money

Because `to_amount()` is the one place money comes in, it also turns away text that is not an amount. `Decimal` happily accepts `"NaN"` and `"Infinity"`, which would poison every total they touch, so `is_finite()` turns those into a `ValueError`. Words like `"twelve"` already make `Decimal` raise `decimal.InvalidOperation`.

Once amounts are `Decimal`, Python stops you from mixing them with floats: `to_amount("1.10") + 0.1` raises `TypeError`. Whole numbers are welcome, so `to_amount("2.50") * 3` is `7.50`.

## Choosing int, float or Decimal

| Kind of number | Type | Why |
|----------------|------|-----|
| Counts: items, line numbers, days | `int` | exact, and unlimited in size |
| Money typed or read as text | `Decimal` | exact base-10 digits, explicit rounding |
| Money stored or sent as whole cents | `int` | `1250` means 12.50; many payment APIs, Stripe's among them, send amounts this way |
| Measurements: distance, time, percentages for a chart | `float` | fast, and tiny errors do not matter |

Converting to cents is safe only from a `Decimal`: `int(to_amount("4.35") * 100)` is `435`, while the float version gave `434`.

## Prove it with pytest

The test file grows from 5 to 20 tests. Most check `to_amount()` one input at a time, and a few put float and Decimal totals side by side. Here is the ten-dimes case:

```python
def test_ten_dimes_make_a_dollar_only_with_decimal():
    total = 0.0
    for _ in range(10):
        total += 0.1
    assert total == 0.9999999999999999
    assert total != 1.0
    assert sum([to_amount("0.1")] * 10) == Decimal("1.00")
```

The float loop adds one dime at a time, the way a running balance does; `[to_amount("0.1")] * 10` builds a list of ten dimes for `sum()` to add. These tests document Python's own behaviour as well as your code, so the next time someone asks whether float is really a problem for money, the answer is a passing test.

## How you know it worked

| Command | Success looks like |
|---------|--------------------|
| `python main.py` | the seven lines at the top, ending with `Decimal 0.1 + 0.2 = 0.30` |
| `python -m pytest -v` | `20 passed`, every test name followed by `PASSED` |

## Takeaway

Find the place where money enters your program and convert it there: text to `Decimal`, quantized to cents, rounding rule written out. Every total after that point is exact.
