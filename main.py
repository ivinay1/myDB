import time
from mydb import MyDB

if __name__ == "__main__":
    db = MyDB(max_backups=3, max_backup_size_mb=10)
    print("Initial stats:", db.stats())

    # Inserts
    db.insert("u1", {"name": "Alice", "age": 25, "city": "NY"})
    db.insert("u2", {"name": "Bob", "age": 30, "city": "LA"})
    db.insert("u3", {"name": "Charlie", "age": 25, "city": "NY"})

    print("Query age=25:", db.query(age=25))

    # Batch insert
    db.insert_many({
        "u4": {"name": "Diana", "age": 40, "city": "Chicago"},
        "u5": {"name": "Eve", "age": 35, "city": "Miami"}
    })

    # Batch update
    db.update_many({
        "u1": {"name": "Alice", "age": 26, "city": "NY"},
        "u2": {"name": "Bob", "age": 31, "city": "LA"}
    })

    # Transaction
    try:
        with db.transaction():
            db.insert("u6", {"name": "Frank", "age": 28, "city": "Seattle"})
            db.insert("u7", {"name": "Grace", "age": 32, "city": "Boston"})
            db.insert("u1", {"name": "Duplicate", "age": 99})
    except Exception as e:
        print("Transaction failed:", e)

    # Manual backup
    print("\n--- Exporting database ---")
    backup_file = db.export()
    print(f"Database exported to: {backup_file}")

    # Restore (overwrite)
    db.import_data(backup_file, merge=False)
    print("Database after overwrite import:", db.query())

    # Restore (merge)
    db.insert("u8", {"name": "Helen", "age": 29, "city": "Austin"})
    db.import_data(backup_file, merge=True)
    print("Database after merge import:", db.query())

    # Scheduled auto-backup test
    print("\n--- Starting scheduled auto-backups ---")
    db.start_auto_backup_schedule(interval_minutes=0.05)  # Every 3 seconds
    time.sleep(10)  # Let it run a few times
    db.stop_auto_backup_schedule()

    print("\nFinal Backup Folder State:")
    db.backup_summary()

    print("\nFinal stats:", db.stats())
    print("All records:", db.query())
