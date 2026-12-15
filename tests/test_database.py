"""Tests for AcceleratedSQLiteWrapper."""

import pytest

from fast_crewai.database import _RUST_AVAILABLE, AcceleratedSQLiteWrapper


def _db(tmp_path):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "memories.db"), use_rust=False)
    db.save_memory("Raised prices by 50% in Q3", {}, "2026-01-01T00:00:00", 1.0)
    db.save_memory("Raised prices by 50 dollars", {}, "2026-01-02T00:00:00", 1.0)
    db.save_memory("Renamed user_id column", {}, "2026-01-03T00:00:00", 1.0)
    db.save_memory("Renamed userXid column", {}, "2026-01-04T00:00:00", 1.0)
    db.save_memory(r"Escaped a\b path", {}, "2026-01-05T00:00:00", 1.0)
    return db


def _descriptions(results):
    return sorted(row["task_description"] for row in results)


def test_python_search_treats_percent_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories("50%")
    assert _descriptions(results) == ["Raised prices by 50% in Q3"]


def test_python_search_treats_underscore_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories("user_id")
    assert _descriptions(results) == ["Renamed user_id column"]


def test_python_search_treats_backslash_literally(tmp_path):
    results = _db(tmp_path)._python_search_memories(r"a\b")
    assert _descriptions(results) == [r"Escaped a\b path"]


def test_python_search_still_matches_substrings(tmp_path):
    results = _db(tmp_path)._python_search_memories("Raised prices")
    assert _descriptions(results) == [
        "Raised prices by 50 dollars",
        "Raised prices by 50% in Q3",
    ]


def test_python_search_matches_whole_tokens(tmp_path):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "tokens.db"), use_rust=False)
    for index, text in enumerate(["aa", "ba", "a", "alpha a beta"]):
        db.save_memory(text, {}, f"2026-01-01T00:00:{index:02d}", 1.0)

    results = db.search_memories_fts("a")

    assert _descriptions(results) == ["a", "alpha a beta"]


@pytest.mark.parametrize(
    ("text", "query"),
    [
        ("auth", "AUTH"),
        ("café", "cafe"),
        ("cafe", "café"),
        ("CAFÉ", "cafe"),
        ("cafe\u0301", "cafe"),
    ],
)
def test_python_search_matches_fts_case_and_diacritics(tmp_path, text, query):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "unicode.db"), use_rust=False)
    db.save_memory(text, {}, "2026-01-01T00:00:00", 1.0)

    results = db.search_memories_fts(query)

    assert _descriptions(results) == [text]


# The type of "id" must not depend on whether the Rust extension is used.
# (The ids avoid the word "rust": conftest.py would otherwise mark these tests
# rust_required and skip them.)
_BACKENDS = [
    pytest.param(False, id="pure-python"),
    pytest.param(
        True,
        id="native-extension",
        marks=pytest.mark.skipif(not _RUST_AVAILABLE, reason="Rust extension not built"),
    ),
]


@pytest.mark.parametrize("use_rust", _BACKENDS)
def test_search_memories_fts_returns_int_ids(tmp_path, use_rust):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "ids.db"), use_rust=use_rust)
    assert db.implementation == ("rust" if use_rust else "python")
    db.save_memory("Deploy the billing service", {}, "2026-01-01T00:00:00", 1.0)

    results = db.search_memories_fts("billing")

    assert results
    assert all(type(row["id"]) is int for row in results), results


@pytest.mark.parametrize("use_rust", _BACKENDS)
def test_get_all_memories_returns_int_ids(tmp_path, use_rust):
    db = AcceleratedSQLiteWrapper(str(tmp_path / "ids.db"), use_rust=use_rust)
    db.save_memory("Deploy the billing service", {}, "2026-01-01T00:00:00", 1.0)
    db.save_memory("Rotate the API keys", {}, "2026-01-02T00:00:00", 1.0)

    results = db.get_all_memories()

    assert len(results) == 2
    assert all(type(row["id"]) is int for row in results), results
