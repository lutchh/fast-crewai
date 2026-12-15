"""Property-based parity tests for the Python and accelerated implementations."""

import json
import tempfile
from pathlib import Path

import pytest
from hypothesis import HealthCheck, example, given, settings
from hypothesis import strategies as st

from fast_crewai.database import _RUST_AVAILABLE as DATABASE_RUST_AVAILABLE
from fast_crewai.database import AcceleratedSQLiteWrapper
from fast_crewai.serialization import _RUST_AVAILABLE as SERIALIZATION_RUST_AVAILABLE
from fast_crewai.serialization import AgentMessage, RustSerializer

pytestmark = pytest.mark.skipif(
    not (DATABASE_RUST_AVAILABLE and SERIALIZATION_RUST_AVAILABLE),
    reason="Rust extension not built; run `maturin develop` before running parity tests",
)

_TEXT = st.text(alphabet=st.characters(blacklist_categories=("Cs",)))
_TIMESTAMPS = st.integers(min_value=-(2**63), max_value=2**63 - 1)
_MESSAGES = st.fixed_dictionaries(
    {
        "id": _TEXT,
        "sender": _TEXT,
        "recipient": _TEXT,
        "content": _TEXT,
        "timestamp": _TIMESTAMPS,
    }
)
# Single Latin-script words avoid FTS5 query syntax while exercising diacritic folding.
_WORD_ALPHABET = "abcdefghijklmnopqrstuvwxyzäáàâéèêëíìîïóòôöúùûüçñ"
_WORD = st.text(alphabet=_WORD_ALPHABET, min_size=1, max_size=12)
_MEMORY_TEXT = st.lists(_WORD, min_size=1, max_size=8).map(" ".join)
_MEMORY_LISTS = st.lists(_MEMORY_TEXT, max_size=20)
_DATABASE_SETTINGS = settings(
    max_examples=50,
    deadline=None,
    # Each generated input gets its own directory below the shared tmp_path.
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _make_database_pair(
    tmp_path: Path,
) -> tuple[AcceleratedSQLiteWrapper, AcceleratedSQLiteWrapper]:
    directory = Path(tempfile.mkdtemp(dir=tmp_path))
    python_db = AcceleratedSQLiteWrapper(str(directory / "python.db"), use_rust=False)
    native_db = AcceleratedSQLiteWrapper(str(directory / "native.db"), use_rust=True)
    assert python_db.implementation == "python"
    assert native_db.implementation == "rust"
    return python_db, native_db


def _save_memories(
    python_db: AcceleratedSQLiteWrapper,
    native_db: AcceleratedSQLiteWrapper,
    texts: list[str],
) -> None:
    for index, text in enumerate(texts):
        memory = {
            "task_description": text,
            "metadata": {"index": index},
            "datetime": f"2026-01-01T00:00:{index:02d}",
            "score": index + 0.5,
        }
        python_db.save_memory(**memory)
        native_db.save_memory(**memory)
        assert native_db.implementation == "rust"


def _assert_memory_row_types(rows: list[dict]) -> None:
    for row in rows:
        assert type(row["id"]) is int
        assert type(row["task_description"]) is str
        assert type(row["metadata"]) is dict
        assert type(row["datetime"]) is str
        assert type(row["score"]) is float


@given(message=_MESSAGES)
@example(
    message={
        "id": "",
        "sender": "",
        "recipient": "",
        "content": "",
        "timestamp": -(2**63),
    }
)
@example(
    message={
        "id": "message-🚀",
        "sender": "Gönderen",
        "recipient": "受信者",
        "content": "Merhaba, dünya! 🌍",
        "timestamp": 2**63 - 1,
    }
)
def test_agent_message_parity(message: dict) -> None:
    python_message = AgentMessage(**message, use_rust=False)
    native_message = AgentMessage(**message, use_rust=True)
    assert python_message.implementation == "python"
    if message["timestamp"] >= 0:
        assert native_message.implementation == "rust"

    python_json = python_message.to_json()
    native_json = native_message.to_json()
    assert json.loads(python_json) == message
    assert json.loads(native_json) == message

    for use_rust, json_string in ((False, python_json), (True, native_json)):
        restored = AgentMessage.from_json(json_string, use_rust=use_rust)
        if use_rust and message["timestamp"] >= 0:
            assert restored.implementation == "rust"
        assert json.loads(restored.to_json()) == message


@settings(deadline=None)
@given(messages=st.lists(_MESSAGES, max_size=10))
def test_serializer_batch_parity(messages: list[dict]) -> None:
    python_json = RustSerializer(use_rust=False).serialize_batch(messages)
    native_json = RustSerializer(use_rust=True).serialize_batch(messages)

    assert [json.loads(item) for item in python_json] == messages
    assert [json.loads(item) for item in native_json] == messages

    for use_rust, json_strings in ((False, python_json), (True, native_json)):
        restored = RustSerializer(use_rust=use_rust).deserialize_batch(json_strings)
        assert restored == messages


@_DATABASE_SETTINGS
@given(texts=_MEMORY_LISTS)
def test_get_all_memories_parity(tmp_path: Path, texts: list[str]) -> None:
    python_db, native_db = _make_database_pair(tmp_path)
    _save_memories(python_db, native_db, texts)

    limit = max(1, len(texts))
    python_rows = python_db.get_all_memories(limit=limit)
    native_rows = native_db.get_all_memories(limit=limit)

    assert native_db.implementation == "rust"
    _assert_memory_row_types(python_rows)
    _assert_memory_row_types(native_rows)
    assert python_rows == native_rows


@_DATABASE_SETTINGS
@given(texts=_MEMORY_LISTS, query=_WORD)
@example(texts=["aa"], query="a")
@example(texts=["café"], query="cafe")
@example(texts=["cafe"], query="café")
def test_search_memories_parity(tmp_path: Path, texts: list[str], query: str) -> None:
    python_db, native_db = _make_database_pair(tmp_path)
    _save_memories(python_db, native_db, texts)

    limit = max(1, len(texts))
    python_rows = python_db.search_memories_fts(query, limit=limit)
    native_rows = native_db.search_memories_fts(query, limit=limit)

    assert native_db.implementation == "rust"
    assert all(type(row["id"]) is int for row in python_rows + native_rows)
    assert {row["id"] for row in python_rows} == {row["id"] for row in native_rows}
