# AC#1: count_words raises ValueError('min_len must be >= 1') for min_len < 1,
# ValueError('top must be >= 0') for top < 0, and top=0 returns an empty list.

import pytest

from wordfreq.cli import count_words


SAMPLE_TEXT = "the quick brown fox jumps over the lazy dog the fox"


@pytest.mark.parametrize(
    "min_len",
    [0, -1, -10],
    ids=["zero", "minus_one", "minus_ten"],
)
def test_count_words_min_len_below_one_raises_value_error(min_len):
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=min_len, top=5)
    assert str(excinfo.value) == "min_len must be >= 1"


@pytest.mark.parametrize(
    "top",
    [-1, -5],
    ids=["minus_one", "minus_five"],
)
def test_count_words_top_negative_raises_value_error(top):
    with pytest.raises(ValueError) as excinfo:
        count_words(SAMPLE_TEXT, min_len=1, top=top)
    assert str(excinfo.value) == "top must be >= 0"


def test_count_words_top_zero_returns_empty_list():
    result = count_words(SAMPLE_TEXT, min_len=1, top=0)
    assert result == []
