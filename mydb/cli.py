import json
from mydb.mydb import MyDB

def main():
    db = MyDB("mydb_data.json")  # Change path if needed

    print("📦 MyDB CLI")
    print("Type 'help' for available commands. Type 'exit' to quit.")

    while True:
        try:
            raw = input("> ").strip()
            if not raw:
                continue

            cmd_parts = raw.split(" ", 1)
            cmd = cmd_parts[0].lower()

            # --- Exit ---
            if cmd in ("exit", "quit"):
                print("👋 Goodbye!")
                break

            # --- Help ---
            if cmd == "help":
                print("""
Available Commands:
  insert <key> <json>             Insert a new record
  get <key>                       Retrieve a record
  update <key> <json>             Update an existing record
  delete <key>                    Delete a record
  query <criteria_json>           Search with criteria (Python dict style)
  backup                          Save a backup file
  restore                         Restore from backup
  exit / quit                     Exit the CLI
""")
                continue

            # --- Insert ---
            if cmd == "insert":
                if len(cmd_parts) < 2:
                    print("⚠ Usage: insert <key> <json>")
                    continue
                key, json_data = cmd_parts[1].split(" ", 1)
                db.insert(key, json.loads(json_data))
                print(f"✅ Inserted {key}")
                continue

            # --- Get ---
            if cmd == "get":
                key = cmd_parts[1]
                result = db.get(key)
                print(result if result else "⚠ Not found")
                continue

            # --- Update ---
            if cmd == "update":
                key, json_data = cmd_parts[1].split(" ", 1)
                db.update(key, json.loads(json_data))
                print(f"✅ Updated {key}")
                continue

            # --- Delete ---
            if cmd == "delete":
                key = cmd_parts[1]
                db.delete(key)
                print(f"✅ Deleted {key}")
                continue

            # --- Query ---
            if cmd == "query":
                criteria = json.loads(cmd_parts[1])
                results = db.query(**criteria)
                print(json.dumps(results, indent=2))
                continue

            # --- Backup ---
            if cmd == "backup":
                db.backup()
                print("💾 Backup created.")
                continue

            # --- Restore ---
            if cmd == "restore":
                db.restore()
                print("♻️ Database restored from backup.")
                continue

            print("⚠ Unknown command. Type 'help'.")

        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
