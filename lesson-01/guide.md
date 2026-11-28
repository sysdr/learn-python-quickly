# Guide: Day 1, your first script

You will create three files in one folder, `code/`: `requirements.txt`, `main.py` and `test_main.py`. Run every command from inside that folder.

## Step 1: Pin the test runner

Create `requirements.txt` with one line:

```text
pytest==8.3.4
```

Install it:

```bash
pip install -r requirements.txt
```

Pinning the exact version means everyone runs the same pytest. pip still picks the newest compatible versions of pytest's own dependencies (`pluggy`, `iniconfig`, `packaging`), so those can differ between machines.

## Step 2: Write the formatting function

Create `main.py` and start with the function that builds the line. It returns a string and never prints:

```python
def format_expense(day, description, category, amount):
    """Return one aligned ledger line, for example:

    2026-03-14  lunch        #food        12.50
    """
    return f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"
```

- `{description:<12}` left-aligns the description in at least 12 characters.
- `{category:<8}` does the same for the category in 8.
- `{amount:>8.2f}` right-aligns the amount in 8 characters with exactly 2 decimals.

## Step 3: Add `main()` and the `__name__` guard

Below the function, add the hard-coded variables and the printing:

```python
def main():
    day = "2026-03-14"
    description = "lunch"
    category = "food"
    amount = 12.5

    print("Pocket Ledger")
    print(format_expense(day, description, category, amount))


if __name__ == "__main__":
    main()
```

Run it:

```bash
python main.py
```

Expected output:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
```

If you see nothing at all, check the last two lines: without the call to `main()` the file only defines functions.

## Step 4: Write the first test

Create `test_main.py` next to `main.py`. Start with the imports and one test:

```python
import importlib

import main
from main import format_expense


def test_format_expense_builds_aligned_line():
    line = format_expense("2026-03-14", "lunch", "food", 12.5)
    assert line == "2026-03-14  lunch        #food        12.50"
```

Run the tests:

```bash
python -m pytest -v
```

You should see `test_main.py::test_format_expense_builds_aligned_line PASSED`. Now break it on purpose: delete one space in the expected string and run again. pytest prints both strings and points at the difference. Put the space back.

## Step 5: Pin down the edge cases

Add tests for rounding and for long descriptions:

```python
def test_amount_always_has_two_decimals():
    assert format_expense("2026-03-14", "bus", "travel", 3).endswith("    3.00")
    assert format_expense("2026-03-14", "tea", "food", 9.999).endswith("   10.00")


def test_long_description_is_not_cut():
    line = format_expense("2026-03-14", "birthday present", "gifts", 40)
    assert "birthday present #gifts" in line
```

## Step 6: Test the printing and the guard

`capsys` is a pytest fixture: name it as a parameter and pytest captures everything printed during the test.

```python
def test_main_prints_header_and_expense_line(capsys):
    main.main()
    out = capsys.readouterr().out
    assert out == (
        "Pocket Ledger\n"
        "2026-03-14  lunch        #food        12.50\n"
    )


def test_importing_main_prints_nothing(capsys):
    importlib.reload(main)
    assert capsys.readouterr().out == ""
```

`importlib.reload(main)` runs the module's top level again, exactly as an import would, so the test proves the `__name__` guard keeps `main()` from running on import.

## Step 7: Check your work

```bash
python -m pytest -v
```

Success is `5 passed` with every test marked `PASSED`. Then run the script one last time:

```bash
python main.py
```

It prints the same two lines as in Step 3. The full files are [main.py](code/main.py) and [test_main.py](code/test_main.py).
