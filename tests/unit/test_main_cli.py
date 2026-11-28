# AC#3: main reads stdin by default, honors flags, trailing newline rules, --top 0 succeeds.
# Verify main reads stdin by default and for '-', honors --case-sensitive/--top/--min-len/--json,
# terminates TSV and JSON with newline, writes nothing for empty TSV, and --top 0 returns 0 with no rows.

import io
import json

import pytest

from wordfreq.cli import main


@pytest.fixture
def stdin_text(monkeypatch):
    """Replace sys.stdin with an in-memory text stream and return a setter."""

    def _set(text):
        monkeypatch.setattr("sys.stdin", io.StringIO(text))

    return _set


def _tsv_rows(out):
    return [line.split("\t") for line in out.splitlines() if line]


def test_main_default_reads_stdin_produces_counts(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main([])

    rows = _tsv_rows(capsys.readouterr().out)
    assert ["apple", "2"] in rows


def test_main_dash_argument_reads_stdin_produces_counts(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main(["-"])

    rows = _tsv_rows(capsys.readouterr().out)
    assert ["apple", "2"] in rows


def test_main_case_sensitive_flag_splits_case_variants(stdin_text, capsys):
    stdin_text("Hello hello\n")

    main(["--case-sensitive"])

    words = {row[0] for row in _tsv_rows(capsys.readouterr().out)}
    assert words == {"Hello", "hello"}


def test_main_default_folds_case_variants_together(stdin_text, capsys):
    stdin_text("Hello hello\n")

    main([])

    words = {row[0] for row in _tsv_rows(capsys.readouterr().out)}
    assert words == {"hello"}


def test_main_top_flag_limits_rows(stdin_text, capsys):
    stdin_text("a a a b b c\n")

    main(["--top", "2"])

    rows = _tsv_rows(capsys.readouterr().out)
    assert len(rows) == 2


def test_main_min_len_flag_excludes_short_words(stdin_text, capsys):
    stdin_text("an apple is tasty\n")

    main(["--min-len", "4"])

    words = {row[0] for row in _tsv_rows(capsys.readouterr().out)}
    assert words == {"apple", "tasty"}


def test_main_json_flag_emits_parseable_json(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main(["--json"])

    data = json.loads(capsys.readouterr().out)
    assert data is not None


def test_main_json_output_ends_with_newline(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main(["--json"])

    assert capsys.readouterr().out.endswith("\n")


def test_main_tsv_output_ends_with_newline(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main([])

    assert capsys.readouterr().out.endswith("\n")


def test_main_empty_stdin_tsv_writes_nothing(stdin_text, capsys):
    stdin_text("")

    main([])

    assert capsys.readouterr().out == ""


def test_main_top_zero_returns_zero_exit_code(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    result = main(["--top", "0"])

    assert result == 0


def test_main_top_zero_emits_no_rows(stdin_text, capsys):
    stdin_text("apple apple banana\n")

    main(["--top", "0"])

    assert _tsv_rows(capsys.readouterr().out) == []
