# Summary: Day 1, Your First Script

**Taught:** running a Python file with `python main.py`; variables holding strings and a float; f-strings with format specs (`:<12` left-align to a minimum width, `:>8.2f` right-align with two rounded decimals; widths never truncate); the `if __name__ == "__main__":` guard so importing a module does not run it; first pytest tests with plain `assert`, run with `python -m pytest -v`, plus the `capsys` fixture for checking printed output.

**Key habit:** build text in a function that returns a value, test that function, and keep printing in a thin `main()`.

**Built (code/):**
- `main.py`
  - `format_expense(day, description, category, amount) -> str` returns `f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"`.
  - `main()` holds hard-coded values (`"2026-03-14"`, `"lunch"`, `"food"`, `12.5`) and prints `Pocket Ledger` then `2026-03-14  lunch        #food        12.50`.
  - Guarded by `if __name__ == "__main__": main()`.
- `test_main.py`: 5 tests (exact line, two-decimal rounding, long description not cut, `main()` output via `capsys`, import prints nothing via `importlib.reload`).
- `requirements.txt`: `pytest==8.3.4`.

**Known limitation for next lesson:** the amount is a float, which cannot store most money amounts exactly.
