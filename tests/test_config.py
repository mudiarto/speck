"""Tests for the loop review setting.

verifies: REQ-LOOP-012@2
"""

import pytest

from speck.config import LoopConfig, parse_config, parse_loop_config


def test_review_defaults_to_no_gates() -> None:
    # verifies: REQ-LOOP-012.5@2
    assert LoopConfig().review == ()
    assert parse_config("").loop.review == ()


def test_review_parses_gates() -> None:
    # verifies: REQ-LOOP-012@2
    assert parse_config('[loop]\nreview = ["design", "code"]').loop.review == ("design", "code")


def test_review_rejects_unknown_gate() -> None:
    # verifies: REQ-LOOP-012@2
    with pytest.raises(ValueError, match="'spec'.*design, code"):
        parse_loop_config({"review": ["spec"]})


def test_review_must_be_a_list() -> None:
    # verifies: REQ-LOOP-012@2
    with pytest.raises(TypeError, match="list of gate names"):
        parse_loop_config({"review": "design"})
