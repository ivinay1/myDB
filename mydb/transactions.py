import json
from contextlib import contextmanager

class TransactionsMixin:
    def begin(self):
        """Start a new transaction by creating a deep copy snapshot of current data."""
        if self._in_txn:
            raise RuntimeError("Transaction already in progress")
        self._snapshot = json.loads(json.dumps(self.data))  # deep copy
        self._in_txn = True

    def commit(self):
        """Save changes made during the transaction to disk."""
        if not self._in_txn:
            raise RuntimeError("No active transaction")
        self._atomic_save()
        self._snapshot = None
        self._in_txn = False

    def rollback(self):
        """Revert changes made during the transaction."""
        if not self._in_txn:
            raise RuntimeError("No active transaction")
        self.data = self._snapshot or {}
        self._index = self._rebuild_index()
        self._snapshot = None
        self._in_txn = False

    @contextmanager
    def transaction(self):
        """
        Context manager for transactions.
        Automatically commits if no error, rolls back if exception occurs.
        
        Example:
            with db.transaction():
                db.insert("u1", {"name": "Alice"})
                db.update("u2", {"name": "Bob"})
        """
        self.begin()
        try:
            yield
            self.commit()
        except Exception:
            self.rollback()
            raise
