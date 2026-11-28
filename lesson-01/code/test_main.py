import importlib

import main
from main import format_expense


def test_format_expense_builds_aligned_line():
    line = format_expense("2026-03-14", "lunch", "food", 12.5)
    assert line == "2026-03-14  lunch        #food        12.50"


def test_amount_always_has_two_decimals():
    assert format_expense("2026-03-14", "bus", "travel", 3).endswith("    3.00")
    assert format_expense("2026-03-14", "tea", "food", 9.999).endswith("   10.00")


def test_long_description_is_not_cut():
    line = format_expense("2026-03-14", "birthday present", "gifts", 40)
    assert "birthday present #gifts" in line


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
