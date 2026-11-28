# AC#3: return 2 with non-empty stderr on invalid arguments or missing files
# (negative --top, --min-len 0, non-integer args, missing files).

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the cat and the dog\n", encoding="utf-8")
    return path


@pytest.fixture
def missing_file(tmp_path):
    return tmp_path / "does_not_exist.txt"


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda f: [str(f), "--top", "-1"],
        lambda f: [str(f), "--top", "-10"],
    ],
    ids=["top_minus_one", "top_minus_ten"],
)
def test_main_negative_top_returns_two_with_stderr(sample_file, capsys, argv_builder):
    exit_code = main(argv_builder(sample_file))
    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err != ""


def test_main_min_len_zero_returns_two_with_stderr(sample_file, capsys):
    exit_code = main([str(sample_file), "--min-len", "0"])
    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err != ""


@pytest.mark.parametrize(
    "argv_builder",
    [
        lambda f: [str(f), "--top", "abc"],
        lambda f: [str(f), "--top", "3.5"],
        lambda f: [str(f), "--min-len", "xyz"],
    ],
    ids=["top_non_integer_word", "top_float", "min_len_non_integer_word"],
)
def test_main_non_integer_argument_returns_two_with_stderr(sample_file, capsys, argv_builder):
    exit_code = main(argv_builder(sample_file))
    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err != ""


def test_main_missing_input_file_returns_two_with_stderr(missing_file, capsys):
    exit_code = main([str(missing_file)])
    captured = capsys.readouterr()
    assert exit_code == 2
    assert captured.err != ""
