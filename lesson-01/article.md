# Day 1: Your First Script: Running Python and Printing Results

By the end of today you will have a Python file that prints a line from an expense tracker, and a test that proves the line is right. The one idea that makes this possible: **build the text in a function that returns it, and print it somewhere else.** That line is the first brick of Pocket Ledger, the command-line expense tracker this course builds.

Here is the output you are aiming for:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
```

## The starting point: a script that prints

When you type `python main.py`, the `python` program (the *interpreter*) reads your file top to bottom and runs each line. Anything passed to `print()` appears in your terminal. A *variable* is a name for a value; text in quotes is a *string*, and `12.5` is a *float*, a number with a decimal point:

```python
day = "2026-03-14"
description = "lunch"
category = "food"
amount = 12.5
```

The quick version of the script would `print()` these straight away. It works, but the only way to check it is to run the program and squint at the terminal.

## Build the string: f-strings and format specs

An f-string is a string with an `f` in front. Anything inside `{}` is evaluated and dropped into the text, and the part after the colon is a *format spec*, a tiny layout instruction:

```python
f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"
```

| Spec | Meaning | `"lunch"` / `12.5` becomes |
|------|---------|--------------|
| `:<12` | left-align, pad to at least 12 characters | `"lunch       "` |
| `:<8` | left-align, pad to at least 8 characters | `"food    "` |
| `:>8.2f` | right-align in 8, always 2 decimals | `"   12.50"` |

Two behaviours worth knowing, each pinned by a test:

| Input | Output | Why |
|-------|--------|-----|
| `"birthday present"` (16 chars) in `:<12` | printed in full, rest of the line shifts right | a width is a *minimum*, never a cut |
| `3` and `9.999` in `.2f` | `3.00` and `10.00` | `.2f` always shows two decimals and rounds |

Right-aligned amounts with fixed decimals put every decimal point in the same column, so a list of expenses reads like a statement.

## The habit that makes code testable: return, don't print

`main.py` splits the job in two:

```python
def format_expense(day, description, category, amount):
    """Return one aligned ledger line, for example:

    2026-03-14  lunch        #food        12.50
    """
    return f"{day}  {description:<12} #{category:<8} {amount:>8.2f}"
```

`format_expense` takes values and *returns* a string. It never prints. `main()` holds the hard-coded variables and does the printing. A test can now call `format_expense` with any inputs and compare the result to the exact expected text: no terminal, no captured output, just two strings.

{{diagram:two-callers}}

## The `__name__` guard

The last two lines of `main.py` are:

```python
if __name__ == "__main__":
    main()
```

Python sets `__name__` to `"__main__"` only for the file you run directly. When the test file does `import main`, the name is `"main"`, so `main()` does not run and importing prints nothing. Without the guard, every `import main` would run `main()` and print the two lines as a side effect; the last test checks that this does not happen.

## Prove it with pytest

pytest is a test runner with short rules: files named `test_*.py`, functions named `test_*`, and a plain `assert` for each check.

```python
def test_format_expense_builds_aligned_line():
    line = format_expense("2026-03-14", "lunch", "food", 12.5)
    assert line == "2026-03-14  lunch        #food        12.50"
```

If the assert fails, pytest shows both strings and marks where they differ, so a missing space is easy to spot.

The test file also checks four more facts about the code:

- amounts always show two decimals, rounding when needed (`3` gives `3.00`, `9.999` gives `10.00`);
- a description longer than 12 characters is printed whole;
- `main()` prints exactly the header and the expense line, captured with pytest's built-in `capsys` fixture;
- importing `main` prints nothing, thanks to the `__name__` guard.

## How you know it worked

| Command | Success looks like |
|---------|--------------------|
| `python main.py` | the two lines shown at the top of this article |
| `python -m pytest -v` | `5 passed`, each test name followed by `PASSED` |

Use `python -m pytest` instead of plain `pytest`: it runs pytest with the same Python you use for the script and adds the current folder to the import path, so `import main` always resolves.

## Takeaway

Write the function that builds the text, test that function, and let a thin `main()` do the printing. Any time your code produces output, that split is what lets a test check it.
