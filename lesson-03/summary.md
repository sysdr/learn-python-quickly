# Summary: Day 3, Parsing an Expense Line

**Taught:** writing an input format down as rules before coding it; `str.split()` with no argument (splits on any whitespace run, ignores both ends, `"   ".split()` is `[]`) versus `split(" ")` (keeps `""` for each extra space); indexes (`words[0]`, `words[-1]`) raise `IndexError` past the end while slices (`[1:]`, `[:-1]`) never do; `startswith` (safe on `""`); `lower()` on the category only; `" ".join(words)`; returning a tuple and unpacking it.

**Key habit:** convert each piece of typed text to its real type at the moment it is parsed, and pin surprising string behaviour in tests.

**Built (code/):**
- `main.py`
  - `CENT`, `to_amount(text)`, `format_expense(...)`, `format_total(total)` unchanged from Day 2.
  - `parse_line(line) -> (Decimal, str, str)`: `words = line.split()`; blank line raises `ValueError`; `to_amount(words[0])` is the amount (a word first raises `decimal.InvalidOperation`); if the last word starts with `#`, the category is `words[-1][1:].lower()` and the tag is dropped; otherwise category is `""`; description is `" ".join(words[1:])`, case kept. `"1.5 pencils #2 #office"` gives `(Decimal("1.50"), "pencils #2", "office")`.
  - `main()` parses `"12.5 lunch #Food"`, `"  3.2   bus to work   #travel  "`, `"1.5 pencils #2 #office"` with three repeated unpack-and-print blocks and prints `Pocket Ledger`, three aligned lines dated 2026-03-14 and `TOTAL` 17.20.
- `test_main.py`: 35 tests (Day 2's 19 kept, plus 16 for parse_line, string behaviour and main output).
- `requirements.txt`: `pytest==8.3.4`.

**Next:** main() repeats itself for each line, and a missing tag leaves the category `""`; a loop and a default category fix both. The tuple's positional order (amount first, but last in `format_expense`) is easy to mix up.
