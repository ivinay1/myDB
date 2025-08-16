class InsertMixin:
    def insert(self, key: str, record: dict) -> None:
        """
        Insert a new record; raises an error if key already exists.
        """
        if not isinstance(record, dict):
            raise TypeError("Record must be a dictionary.")
        if key in self.data:
            raise KeyError(f"Key '{key}' already exists.")
        self.data[key] = record
        self._index = self._rebuild_index()
        if not self._in_txn:
            self._atomic_save()

    def insert_many(self, records: dict) -> None:
        """
        Insert multiple records in one call.
        'records' should be a dict of key: record_dict pairs.
        
        Example:
            db.insert_many({
                "u1": {"name": "Alice", "age": 25},
                "u2": {"name": "Bob", "age": 30}
            })
        """
        if not isinstance(records, dict):
            raise TypeError("Records must be a dictionary of {key: record_dict} pairs.")
        for key, record in records.items():
            self.insert(key, record)
