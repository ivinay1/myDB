# 📦 MyDB

**MyDB** is a minimal custom database engine written in Python for learning DBMS concepts.  
It’s designed to help you understand how databases work internally — including CRUD operations, indexing, query filtering, transactions, and backups — all from scratch.

---

## 🚀 Features
- **CRUD operations** (`insert`, `get`, `update`, `delete`)
- **Search & filtering** with support for:
  - Exact matches
  - Partial matches (`contains`, `startswith`, `endswith`, `like`)
  - Ranges (`gte`, `lte`, `between`)
  - Multiple conditions with AND/OR
  - Sorting & limiting results
- **Persistence** to JSON file
- **Indexing** for fast lookups
- **Transactions** with `BEGIN`, `COMMIT`, and `ROLLBACK`
- **Backup & restore** functionality
- **Interactive CLI** with JSON-based queries

---

## 🛠 Installation

1️⃣ **Clone the repository**
```bash
git clone https://github.com/<yourusername>/mydb.git
cd mydb_project

2️⃣ Create a virtual environment

python -m venv venv
# Windows
.\venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

3️⃣ Install in editable mode

pip install -e .

💻 Usage

Start the CLI:

mydb-cli

Type help to see available commands.

Command	Description	Example
insert <key> <json>	Insert a record	insert user1 {"name": "Alice", "age": 25}
get <key>	Retrieve a record	get user1
update <key> <json>	Update a record	update user1 {"age": 26}
delete <key>	Delete a record	delete user1
query <criteria_json>	Search with filters	query {"age__gte": 20, "sort_by": "age"}
backup	Create a backup	backup
restore	Restore from backup	restore
exit	Quit CLI	exit

🔍 Query Examples
# All users where age >= 20
query {"age__gte": 20}

# Users whose name contains "Ali"
query {"name__contains": "Ali"}

# Age between 20 and 30, sorted by age, limit 2
query {"age__between": [20, 30], "sort_by": "age", "limit": 2}

# Age >= 30 OR city starts with "N"
query {"age__gte": 30, "city__startswith": "N", "logic": "OR"}

🧪 Tests

Run all tests:

pytest -v

Example output:

tests/test_backup_restore.py::test_backup_and_restore PASSED
tests/test_crud.py::test_insert_and_get PASSED
tests/test_crud.py::test_update PASSED
tests/test_crud.py::test_delete PASSED
tests/test_query.py::test_gte_query PASSED
tests/test_query.py::test_contains_query PASSED
tests/test_query.py::test_between_query PASSED
tests/test_transactions.py::test_commit_and_rollback PASSED