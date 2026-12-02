# Summary: Day 2, Numbers That Handle Money

**Taught:** floats store base-2 fractions, so `0.1 + 0.2` is `0.30000000000000004`, a running total of ten `0.1`s (`total += 0.1`) is `0.9999999999999999`, `round(2.675, 2)` gives `2.67`, and `int(4.35 * 100)` gives `434`. Type choice: `int` for counts and whole cents, `Decimal` for money from text, `float` for measurements. Money is built as `decimal.Decimal` from **text** (`Decimal(0.1)` copies the float error), then rounded to cents with `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`; without `rounding=`, quantize uses `ROUND_HALF_EVEN`. `Decimal("12.5") == Decimal("12.50")` but they print differently. New pytest tool: `with pytest.raises(Error):`.

**Key habit:** convert money to `Decimal` at the point it enters the program and write the rounding rule explicitly.

**Built (code/):**
- `main.py`
  - `CENT = Decimal("0.01")`.
  - `to_amount(text) -> Decimal`: `Decimal(text)`, raises `ValueError` if not finite (`"NaN"`, `"Infinity"`), returns it quantized to cents half-up. `"12.5"` gives `Decimal("12.50")`; `"twelve"` raises `decimal.InvalidOperation` (not yet handled).
  - `format_expense(day, description, category, amount)` unchanged from Day 1; works with Decimal.
  - `format_total(total)` returns `f"{'TOTAL':<34} {total:>8.2f}"`, 43 characters like an expense line.
  - `main()` prints `Pocket Ledger`, three expense lines (lunch 12.50 #food, sticker 0.10 #gifts, stamp 0.20 #post, all dated 2026-03-14), a TOTAL of 12.80, then `float   0.1 + 0.2 = 0.30000000000000004` and `Decimal 0.1 + 0.2 = 0.30`.
- `test_main.py`: 20 tests (to_amount padding, rounding, bad input; float versus Decimal totals and cents; total alignment; main output; import prints nothing).
- `requirements.txt`: `pytest==8.3.4`.

**Next:** amounts are still hard-coded strings; a typed line like `12.50 lunch #food` must be parsed into amount, description and category.
