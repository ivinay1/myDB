import pytest
from mydb.mydb import MyDB

@pytest.fixture
def db(tmp_path):
    return MyDB(tmp_path / "testdb.json")

def test_commit_and_rollback(db):
    db.begin()
    db.insert("u1", {"name": "Alice"})
    db.commit()
    assert "u1" in db.data

    db.begin()
    db.insert("u2", {"name": "Bob"})
    db.rollback()
    assert "u2" not in db.data
