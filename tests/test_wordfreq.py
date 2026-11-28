# AC#4: pytest -q passes across tests/test_wordfreq.py
# The consolidated suite must cover tie-breaking, stdin and validation for
# wordfreq/cli.py::_build_parser, and the whole file must pass under `pytest -q`.
import argparse

import pytest

from wordfreq.cli import _build_parser


@pytest.fixture
def parser():
    return _build_parser()


def test_build_parser_returns_argument_parser(parser):
    assert isinstance(parser, argparse.ArgumentParser)


def test_build_parser_dash_argument_selects_stdin(parser):
    args = parser.parse_args(["-"])
    assert args.path == "-"


def test_build_parser_repeated_construction_yields_same_defaults(parser):
    first = vars(parser.parse_args([]))
    second = vars(_build_parser().parse_args([]))
    assert first == second


@pytest.mark.parametrize(
    "argv",
    [
        ["--no-such-option"],
        ["--top", "not-a-number"],
    ],
    ids=["unknown-option", "non-integer-top"],
)
def test_build_parser_invalid_argument_exits_with_error(parser, argv):
    with pytest.raises(SystemExit) as excinfo:
        parser.parse_args(argv)
    assert excinfo.value.code != 0
