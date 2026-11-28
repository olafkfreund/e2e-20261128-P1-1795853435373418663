# AC#3: main and `python -m wordfreq` read from stdin, exit 0 or 2 with stderr.
# Verify `python -m wordfreq` run as a subprocess reads stdin, prints TSV/JSON
# with a trailing newline, and exits 2 with stderr output for a missing file.

import json
import subprocess
import sys

import pytest

MODULE = "wordfreq"
TIMEOUT_SECONDS = 30


def _run_wordfreq(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, "-m", MODULE, *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=TIMEOUT_SECONDS,
    )


def _is_json(text):
    try:
        json.loads(text)
    except ValueError:
        return False
    return True


@pytest.fixture
def stdin_sample_text():
    return "the quick brown fox the lazy dog the end\n"


@pytest.fixture
def missing_file_path(tmp_path):
    return tmp_path / "does_not_exist_input.txt"


def test_python_m_wordfreq_reads_stdin_produces_exit_zero(stdin_sample_text):
    result = _run_wordfreq([], stdin_text=stdin_sample_text)
    assert result.returncode == 0


def test_python_m_wordfreq_stdin_output_is_tsv_or_json(stdin_sample_text):
    result = _run_wordfreq([], stdin_text=stdin_sample_text)
    stdout = result.stdout
    is_tsv = all("\t" in line for line in stdout.splitlines() if line.strip())
    assert _is_json(stdout) or is_tsv


def test_python_m_wordfreq_stdin_output_ends_with_trailing_newline(stdin_sample_text):
    result = _run_wordfreq([], stdin_text=stdin_sample_text)
    assert result.stdout.endswith("\n")


def test_python_m_wordfreq_missing_file_exits_two(missing_file_path):
    result = _run_wordfreq([str(missing_file_path)])
    assert result.returncode == 2


def test_python_m_wordfreq_missing_file_writes_stderr(missing_file_path):
    result = _run_wordfreq([str(missing_file_path)])
    assert result.stderr.strip() != ""
