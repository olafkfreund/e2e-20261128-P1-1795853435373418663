"""Unit and CLI tests for the wordfreq package."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run_module(args: list[str], stdin: str = "") -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin,
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


# --- count_words -----------------------------------------------------------


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Hello HELLO hello") == [("hello", 3)]


def test_count_words_breaks_ties_alphabetically() -> None:
    # Equal counts fall back to ascending word order, regardless of input order.
    assert count_words("zeta alpha beta beta zeta") == [
        ("beta", 2),
        ("zeta", 2),
        ("alpha", 1),
    ]
    assert count_words("b a") == [("a", 1), ("b", 1)]
    assert count_words("a b") == [("a", 1), ("b", 1)]


def test_count_words_ignore_case_false_preserves_case() -> None:
    assert count_words("Apple apple APPLE", ignore_case=False) == [
        ("APPLE", 1),
        ("Apple", 1),
        ("apple", 1),
    ]


def test_count_words_only_matches_ascii_alphanumeric_tokens() -> None:
    assert count_words("don't café 42 x_y") == [
        ("42", 1),
        ("caf", 1),
        ("don", 1),
        ("t", 1),
        ("x", 1),
        ("y", 1),
    ]


def test_count_words_min_len_filters_short_tokens() -> None:
    assert count_words("a an the cat", min_len=3) == [("cat", 1), ("the", 1)]


def test_count_words_top_limits_results() -> None:
    assert count_words("a a b b c", top=2) == [("a", 2), ("b", 2)]
    assert count_words("a a b", top=0) == []


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []
    assert count_words("!!! ...") == []


def test_count_words_rejects_invalid_min_len() -> None:
    with pytest.raises(ValueError, match="min_len must be >= 1"):
        count_words("text", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match="top must be >= 0"):
        count_words("text", top=-1)


# --- format_table ----------------------------------------------------------


def test_format_table_empty_returns_empty_string() -> None:
    assert format_table([]) == ""


def test_format_table_has_no_trailing_newline() -> None:
    assert format_table([("apple", 3)]) == "apple\t3"


# --- main: output formatting -----------------------------------------------


def test_cli_tsv_output_ends_with_single_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "beta\t2\nalpha\t1\n"


def test_cli_empty_tsv_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("   ", encoding="utf-8")
    assert main([str(sample)]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_json_output_is_array_with_single_trailing_newline(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--json"]) == 0
    assert capsys.readouterr().out == (
        '[{"word": "beta", "count": 2}, {"word": "alpha", "count": 1}]\n'
    )


def test_cli_json_empty_input_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("", encoding="utf-8")
    assert main([str(sample), "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


# --- main: flags -----------------------------------------------------------


def test_cli_lowercases_by_default(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Apple apple APPLE apple", encoding="utf-8")
    assert main([str(sample)]) == 0
    assert capsys.readouterr().out == "apple\t4\n"


def test_cli_case_sensitive_keeps_case_distinct(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("Apple apple APPLE apple", encoding="utf-8")
    assert main([str(sample), "--case-sensitive"]) == 0
    assert capsys.readouterr().out == "apple\t2\nAPPLE\t1\nApple\t1\n"


def test_cli_top_zero_succeeds_with_no_rows(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--top", "0"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_top_zero_json_prints_empty_array(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta alpha beta", encoding="utf-8")
    assert main([str(sample), "--top", "0", "--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


# --- main: stdin -----------------------------------------------------------


def test_cli_reads_stdin_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("beta alpha beta\n"))
    assert main([]) == 0
    assert capsys.readouterr().out == "beta\t2\nalpha\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO("gamma"))
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "gamma\t1\n"


# --- main: argument validation and errors ----------------------------------


def test_cli_rejects_negative_top(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta", encoding="utf-8")
    assert main([str(sample), "--top", "-1"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "top must be >= 0" in captured.err


def test_cli_rejects_zero_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta", encoding="utf-8")
    assert main([str(sample), "--min-len", "0"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "min_len must be >= 1" in captured.err


def test_cli_rejects_non_integer_top(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta", encoding="utf-8")
    assert main([str(sample), "--top", "many"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_rejects_unknown_option(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("beta", encoding="utf-8")
    assert main([str(sample), "--no-such-flag"]) == 2
    assert capsys.readouterr().err != ""


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err


def test_cli_invalid_utf8_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "binary.txt"
    sample.write_bytes(b"\xff\xfe\x00")
    assert main([str(sample)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err


# --- python -m wordfreq ----------------------------------------------------


def test_python_m_wordfreq_reads_stdin_and_ends_with_single_newline() -> None:
    result = _run_module([], stdin="beta alpha beta\n")
    assert result.returncode == 0
    assert result.stdout == "beta\t2\nalpha\t1\n"
    assert result.stderr == ""


def test_python_m_wordfreq_json_output() -> None:
    result = _run_module(["--json"], stdin="beta")
    assert result.returncode == 0
    assert result.stdout == '[{"word": "beta", "count": 1}]\n'
    assert json.loads(result.stdout) == [{"word": "beta", "count": 1}]


def test_python_m_wordfreq_case_sensitive_flag() -> None:
    result = _run_module(["--case-sensitive"], stdin="Beta beta")
    assert result.returncode == 0
    assert result.stdout == "Beta\t1\nbeta\t1\n"


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = _run_module([str(tmp_path / "missing.txt")])
    assert result.returncode == 2
    assert result.stdout == ""
    assert "cannot read" in result.stderr


def test_python_m_wordfreq_rejects_negative_top() -> None:
    result = _run_module(["--top", "-1"], stdin="beta")
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""


def test_python_m_wordfreq_empty_tsv_writes_nothing() -> None:
    result = _run_module(["--top", "0"], stdin="beta alpha")
    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""
