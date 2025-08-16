import pytest
from mydb.mydb import MyDB

@pytest.fixture
def db(tmp_path):
    db = MyDB(tmp_path / "testdb.json")
    db.insert("u1", {"name": "Alice", "age": 25, "city": "NY"})
    db.insert("u2", {"name": "Bob", "age": 30, "city": "Boston"})
    db.insert("u3", {"name": "Charlie", "age": 22, "city": "Chicago"})
    return db

def test_gte_query(db):
    results = db.query(age__gte=25)
    assert "u1" in results and "u2" in results

def test_contains_query(db):
    results = db.query(name__contains="li")
    assert "u1" in results and "u3" in results

def test_between_query(db):
    results = db.query(age__between=(23, 30))
    assert "u1" in results and "u2" in results
