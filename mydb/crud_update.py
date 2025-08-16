class UpdateMixin:
    def update(self, key: str, record: dict) -> None:
        """
        Update an existing record; raises error if key does not exist.
        """
        if not isinstance(record, dict):
            raise TypeError("Record must be a dictionary.")
        if key not in self.data:
            raise KeyError(f"Key '{key}' not found.")
        self.data[key] = record
        self._index = self._rebuild_index()
        if not self._in_txn:
            self._atomic_save()

    def update_many(self, updates: dict) -> None:
        """
        Update multiple records in one call.
        'updates' should be a dict of key: record_dict pairs.
        
        Example:
            db.update_many({
                "u1": {"name": "Alice", "age": 26},
                "u2": {"name": "Bob", "age": 31}
            })
        """
        if not isinstance(updates, dict):
            raise TypeError("Updates must be a dictionary of {key: record_dict} pairs.")
        for key, record in updates.items():
            self.update(key, record)
