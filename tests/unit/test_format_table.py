# AC#2: format_table formats rows as word\tcount lines separated by \n and returns '' for empty input
import pytest

from wordfreq.cli import format_table


def test_format_table_two_rows_joined_with_newline_and_tab_separated():
    rows = [("hello", 3), ("world", 1)]
    assert format_table(rows) == "hello\t3\nworld\t1"


def test_format_table_no_trailing_newline_after_last_row():
    rows = [("alpha", 5), ("beta", 2), ("gamma", 1)]
    assert not format_table(rows).endswith("\n")


@pytest.mark.parametrize(
    "rows,expected",
    [
        ([("the", 10)], "the\t10"),
        ([("a", 1), ("b", 2)], "a\t1\nb\t2"),
        ([("x", 0), ("y", 100)], "x\t0\ny\t100"),
    ],
    ids=["single_row", "two_rows_small_counts", "zero_and_large_counts"],
)
def test_format_table_rows_formatted_as_word_tab_count(rows, expected):
    assert format_table(rows) == expected


def test_format_table_empty_input_returns_empty_string():
    assert format_table([]) == ""
