import pytest
from mydb.mydb import MyDB

@pytest.fixture
def db(tmp_path):
    """Create a temporary DB file for testing."""
    return MyDB(tmp_path / "testdb.json")

def test_insert_and_get(db):
    db.insert("u1", {"name": "Alice", "age": 25})
    assert db.get("u1") == {"name": "Alice", "age": 25}

def test_update(db):
    db.insert("u1", {"name": "Alice", "age": 25})
    db.update("u1", {"age": 26})
    assert db.get("u1")["age"] == 26

def test_delete(db):
    db.insert("u1", {"name": "Alice"})
    db.delete("u1")
    assert db.get("u1") is None
