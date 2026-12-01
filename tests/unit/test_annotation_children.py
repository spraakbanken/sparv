"""Tests for reading grouped annotation values."""

from pathlib import Path

import pytest

from sparv.api import Annotation, Output


def test_indexed_child_values(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep global token positions when some tokens are outside sentences."""
    monkeypatch.chdir(tmp_path)
    source = "source"
    Output("sentence", source_file=source).write([(0, 3), (6, 7), (8, 10)])
    Output("token", source_file=source).write([(0, 1), (2, 3), (4, 5), (8, 9), (11, 12)])
    Output("token:pos", source_file=source).write(["NN", "VB", "AB", "NN", "JJ"])

    sentence = Annotation("sentence", source_file=source)
    pos = Annotation("token:pos", source_file=source)
    expected = [[(0, "NN"), (1, "VB")], [], [(3, "NN")]]

    assert [list(group) for group in sentence.get_child_values(pos)] == [[t[1] for t in group] for group in expected]
    assert [list(group) for group in sentence.get_child_values(pos, with_indices=True)] == expected

    assert [list(group) for group in sentence.get_child_values(pos, append_orphans=True, with_indices=True)] == [
        *expected,
        [(2, "AB"), (4, "JJ")],
    ]
