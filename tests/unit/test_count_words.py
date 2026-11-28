# AC#1: count_words extracts tokens, lowercases, ignore_case, min_len, sorts by (-count, word)
#
# Criterion: count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# preserves case with ignore_case=False, filters by min_len, and sorts by
# (-count, word).

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alnum_tokens_splitting_on_punctuation():
    result = count_words("hello, world! 123 foo_bar-baz")
    words = [word for word, _ in result]
    assert sorted(words) == sorted(["hello", "world", "123", "foo", "bar", "baz"])


def test_count_words_ignores_non_alnum_characters_in_tokens():
    result = count_words("it's a test-case")
    words = [word for word, _ in result]
    assert sorted(words) == sorted(["it", "s", "a", "test", "case"])


def test_count_words_lowercases_by_default_merges_case_variants():
    result = count_words("Hello HELLO hello")
    assert result == [("hello", 3)]


def test_count_words_preserves_case_when_ignore_case_false():
    result = count_words("Hello hello HELLO", ignore_case=False)
    assert result == [("HELLO", 1), ("Hello", 1), ("hello", 1)]


def test_count_words_filters_tokens_shorter_than_min_len():
    result = count_words("a bb ccc dddd", min_len=3)
    assert result == [("ccc", 1), ("dddd", 1)]


def test_count_words_min_len_applies_to_token_length_inclusive():
    result = count_words("ab abc", min_len=2)
    assert sorted(word for word, _ in result) == ["ab", "abc"]


def test_count_words_sorts_by_descending_count():
    result = count_words("b a b c a b")
    assert result == [("b", 3), ("a", 2), ("c", 1)]


@pytest.mark.parametrize(
    "text,expected",
    [
        ("z y x", [("x", 1), ("y", 1), ("z", 1)]),
        ("beta alpha", [("alpha", 1), ("beta", 1)]),
    ],
    ids=["single-letters-tie-alphabetical", "words-tie-alphabetical"],
)
def test_count_words_breaks_count_ties_by_word_ascending(text, expected):
    assert count_words(text) == expected
