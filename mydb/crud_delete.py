class DeleteMixin:
    def delete(self, key: str) -> None:
        """
        Delete a record by key; raises error if key does not exist.
        """
        if key not in self.data:
            raise KeyError(f"Key '{key}' not found.")
        del self.data[key]
        self._index = self._rebuild_index()
        if not self._in_txn:
            self._atomic_save()

    def delete_many(self, keys: list) -> None:
        """
        Delete multiple records in one call.
        
        Example:
            db.delete_many(["u1", "u2"])
        """
        if not isinstance(keys, (list, tuple, set)):
            raise TypeError("Keys must be provided as a list, tuple, or set.")
        for key in keys:
            self.delete(key)
