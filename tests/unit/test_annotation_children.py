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


def test_grouped_child_attributes(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep attributes together in the requested order, even with empty groups and orphans."""
    monkeypatch.chdir(tmp_path)
    source = "source"
    Output("sentence", source_file=source).write([(0, 3), (6, 7), (8, 10)])
    Output("token", source_file=source).write([(0, 1), (2, 3), (4, 5), (8, 9)])
    Output("token:word", source_file=source).write(["a", "b", "c", "d"])
    Output("token:pos", source_file=source).write(["NN", "VB", "AB", "JJ"])

    sentence = Annotation("sentence", source_file=source)
    token = Annotation("token", source_file=source)
    pos = Annotation("token:pos", source_file=source)
    word = Annotation("token:word", source_file=source)

    groups = sentence.get_child_attributes(token, (pos, word))
    assert [list(group) for group in groups] == [[("NN", "a"), ("VB", "b")], [], [("JJ", "d")]]

    indexed_groups = sentence.get_child_attributes(token, iter((pos, word)), append_orphans=True, with_indices=True)
    assert [list(group) for group in indexed_groups] == [
        [(0, ("NN", "a")), (1, ("VB", "b"))],
        [],
        [(3, ("JJ", "d"))],
        [(2, ("AB", "c"))],
    ]

    with pytest.raises(ValueError, match="all on the child annotation"):
        sentence.get_child_attributes(token, (Annotation("paragraph:id", source_file=source),))
