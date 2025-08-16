import pytest
import os
from mydb.mydb import MyDB

@pytest.fixture
def db(tmp_path):
    db = MyDB(tmp_path / "testdb.json")
    db.insert("u1", {"name": "Alice"})
    return db

def test_backup_and_restore(db, tmp_path):
    backup_file = tmp_path / "backup.json"
    db.backup(backup_file)
    db.delete("u1")
    assert db.get("u1") is None

    db.restore(backup_file)
    assert db.get("u1") is not None
