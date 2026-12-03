import importlib
import math
from decimal import Decimal, InvalidOperation

import pytest

import main
from main import CENT, format_expense, format_total, parse_line, to_amount


def test_format_expense_builds_aligned_line():
    line = format_expense("2026-03-14", "lunch", "food", to_amount("12.5"))
    assert line == "2026-03-14  lunch        #food        12.50"


def test_amount_always_has_two_decimals():
    assert format_expense("2026-03-14", "bus", "travel", 3).endswith("    3.00")
    assert format_expense("2026-03-14", "tea", "food", 9.999).endswith("   10.00")


def test_long_description_is_not_cut():
    line = format_expense("2026-03-14", "birthday present", "gifts", 40)
    assert "birthday present #gifts" in line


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


def test_to_amount_ignores_surrounding_spaces():
    assert to_amount("  12.5 ") == Decimal("12.50")


def test_to_amount_rejects_nan_and_infinity():
    for text in ["NaN", "Infinity", "-inf"]:
        with pytest.raises(ValueError):
            to_amount(text)


def test_to_amount_rejects_words():
    with pytest.raises(InvalidOperation):
        to_amount("twelve")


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


def test_format_total_lines_up_with_amounts():
    expense = format_expense("2026-03-14", "lunch", "food", to_amount("12.5"))
    total = format_total(Decimal("12.80"))
    assert total == "TOTAL" + " " * 33 + "12.80"
    assert len(total) == len(expense)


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


def test_split_with_a_separator_keeps_empty_strings():
    assert "12.50  lunch".split(" ") == ["12.50", "", "lunch"]
    assert "12.50  lunch".split() == ["12.50", "lunch"]
    assert " 12.50 ".split(" ") == ["", "12.50", ""]
    assert "   ".split() == []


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


def test_importing_main_prints_nothing(capsys):
    importlib.reload(main)
    assert capsys.readouterr().out == ""
