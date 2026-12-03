# Day 3: Working with Text: Parsing an Expense Line

So far every amount in Pocket Ledger has been typed into the source code by you, the programmer. Real users type a line like `12.50 lunch #food`, and the program has to work out which part is the money, which part is the note and which part is the category. Today you write `parse_line()`, which turns one typed line into `(Decimal("12.50"), "lunch", "food")`. The one idea: **decide the shape of the input first, then take it apart with a few string methods, and turn each piece into its proper type straight away.**

By the end, `python main.py` parses three typed lines, one of them full of stray spaces, and prints:

```text
Pocket Ledger
2026-03-14  lunch        #food        12.50
2026-03-14  bus to work  #travel       3.20
2026-03-14  pencils #2   #office       1.50
TOTAL                                 17.20
```

All behaviour below is Python 3.12, the course version.

## Write the format down before the code

Parsing bugs usually come from a format nobody wrote down. So here is Pocket Ledger's, in three rules:

| Part | Rule | Example |
|------|------|---------|
| Amount | the first word | `12.50` |
| Category | the last word, only if it starts with `#` | `#food` |
| Description | every word in between | `lunch with Sam` |

Why the *last* word and not "any word with a `#`"? Because people write `pencils #2` and `gift for #1 fan`. With the last-word rule, `1.5 pencils #2 #office` comes out as the note `pencils #2` and the category `office`, and a `#` in the middle of a note is just text.

{{diagram:line-anatomy}}

## parse_line(): one line of code per rule

Here is the whole function from [main.py](code/main.py):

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

Each line maps back to the format table:

| Code | What it does |
|------|--------------|
| `line.split()` | Splits on any run of whitespace, so doubled spaces, tabs and the trailing newline vanish. `"12.50  lunch".split(" ")` would keep an empty string: `["12.50", "", "lunch"]`. |
| `if not words:` | A blank line splits to `[]`, which counts as false, so it stops with a clear `ValueError` before `words[0]` can raise `IndexError`. |
| `to_amount(words[0])` | **Amount rule.** Day 2's `to_amount()` turns text into a `Decimal` with exactly two decimals. A word first, as in `lunch 12.50 #food`, raises `decimal.InvalidOperation`. |
| `words[-1].startswith("#")` | **Category rule.** `-1` counts from the end; `startswith` returns `False` on an empty string instead of raising. |
| `words[-1][1:].lower()` | The slice `[1:]` drops the `#` and never raises (`"#"[1:]` is `""`). `lower()` makes `#Food` and `#food` one category; the description keeps its case. |
| `" ".join(words[1:])` | **Description rule.** After the tag is dropped with `words[:-1]`, everything past the amount is glued back with single spaces, so `bus to   work` becomes `bus to work`. |

`return amount, description, category` hands back a **tuple**, a fixed group of values in order, and the caller unpacks it in one line:

```python
amount, description, category = parse_line("12.5 lunch #Food")
print(format_expense(day, description, category, amount))
```

Tuples work by position only, and `format_expense` wants the amount last while `parse_line` returns it first, so the order is easy to mix up; Day 7 replaces the tuple with named fields.

## What the tests pin down

The test file grows from 20 to 35 tests. Most feed `parse_line()` one awkward line each:

| Typed line | Result |
|------------|--------|
| `"12.50 lunch #food"` | `(Decimal("12.50"), "lunch", "food")` |
| `"  3.2   bus to   work\t#travel \n"` | `(Decimal("3.20"), "bus to work", "travel")` |
| `"12 Lunch with Sam #Food"` | `(Decimal("12.00"), "Lunch with Sam", "food")` |
| `"1.5 pencils #2 #office"` | `(Decimal("1.50"), "pencils #2", "office")` |
| `"4 coffee"` | `(Decimal("4.00"), "coffee", "")` |
| `"5 #1 fan mug"` | `(Decimal("5.00"), "#1 fan mug", "")` |
| `"4 #coffee"` | `(Decimal("4.00"), "", "coffee")` |
| `""`, `"   "`, `"\n"` | `ValueError` |
| `"lunch 12.50 #food"` | `decimal.InvalidOperation` |

A line without a tag gets the category `""` for now; tomorrow that becomes a default category. The other new tests pin the string behaviour `parse_line()` relies on, such as `split(" ")` versus `split()` and slices versus indexes; the guide lists them all.

Here is the whitespace test, the one that would catch a switch to `split(" ")`:

```python
def test_parse_line_ignores_extra_whitespace():
    line = "  3.2   bus to   work\t#travel \n"
    assert parse_line(line) == (Decimal("3.20"), "bus to work", "travel")
```

## How you know it worked

| Command | Success looks like |
|---------|--------------------|
| `python main.py` | the five lines at the top, ending with a TOTAL of `17.20` |
| `python -m pytest -v` | `35 passed`, every test name followed by `PASSED` |

## Takeaway

Before you parse any text, write its format as a short list of rules, then make each rule one line of code: `split()` for words, an index or slice for position, `startswith` to recognise a marker, and a conversion function for each value. Tomorrow, the same `parse_line()` runs over a whole list of lines.
