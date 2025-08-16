from pathlib import Path
from typing import Dict, Any, Optional
import shutil
import os

from .loader import load_data, atomic_save, rebuild_index
from .transactions import TransactionsMixin
from .crud_insert import InsertMixin
from .crud_get import GetMixin
from .crud_update import UpdateMixin
from .crud_delete import DeleteMixin
from .query import QueryMixin
from .backup import BackupMixin  # ✅ Backup features

class MyDB(
    TransactionsMixin,
    InsertMixin,
    GetMixin,
    UpdateMixin,
    DeleteMixin,
    QueryMixin,
    BackupMixin
):
    def __init__(
        self,
        data_file: Path | str = "mydb.json",
        max_backups: int = 5,
        max_backup_size_mb: int = 50
    ):
        self.data_path = Path(data_file)
        self.data: Dict[str, Dict[str, Any]] = {}
        self._in_txn: bool = False
        self._snapshot: Optional[Dict[str, Dict[str, Any]]] = None
        self._index: Dict[Any, Any] = {}

        self.MAX_BACKUPS = max_backups
        self.MAX_BACKUP_SIZE_MB = max_backup_size_mb

        self.data = load_data(self.data_path)
        self._index = rebuild_index(self.data)

    # ✅ Override GetMixin.get to return None instead of raising KeyError
    def get(self, key: str) -> Optional[dict]:
        return self.data.get(key)

    def _rebuild_index(self) -> dict:
        return rebuild_index(self.data)

    def _atomic_save(self) -> None:
        try:
            self.auto_backup()
        except Exception as e:
            print(f"⚠ Auto-backup failed: {e}")
        atomic_save(self.data_path, self.data)

    # ✅ Added backup and restore methods
    def backup(self, backup_path: Path | str = None):
        """Backup the database file to a specified location or ./backups folder."""
        if backup_path is None:
            os.makedirs("backups", exist_ok=True)
            backup_path = Path("backups") / "backup.json"
        else:
            backup_path = Path(backup_path)
        shutil.copy2(self.data_path, backup_path)

    def restore(self, backup_path: Path | str = None):
        """Restore the database file from a specified backup file."""
        if backup_path is None:
            backup_path = Path("backups") / "backup.json"
        else:
            backup_path = Path(backup_path)
        shutil.copy2(backup_path, self.data_path)
        self.data = load_data(self.data_path)
        self._index = rebuild_index(self.data)

    def stats(self) -> dict:
        return {
            "records": len(self.data),
            "data_file": str(self.data_path),
            "in_transaction": self._in_txn,
            "max_backups": self.MAX_BACKUPS,
            "max_backup_size_mb": self.MAX_BACKUP_SIZE_MB
        }
