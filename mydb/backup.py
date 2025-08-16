import json
import threading
import time
from pathlib import Path
from datetime import datetime

class BackupMixin:
    """
    Mixin providing backup and restore functionality for MyDB.
    Includes manual export/import, automatic backups before saving,
    and optional scheduled backups.
    """
    BACKUP_DIR = Path("backups")   # Folder to store auto-backups
    MAX_BACKUPS = 5                # Keep last N auto-backups
    MAX_BACKUP_SIZE_MB = 50        # Max total size of backup folder in MB
    _backup_thread = None
    _stop_backup_event = None

    def export(self, file_path: str | Path = None) -> Path:
        """Export the database to a JSON backup file."""
        if not file_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = Path(f"mydb_backup_{timestamp}.json")
        else:
            file_path = Path(file_path)

        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2, sort_keys=True)
        return file_path

    def import_data(self, file_path: str | Path, merge: bool = False) -> None:
        """Import data from a JSON backup file."""
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"Backup file {file_path} does not exist.")

        with file_path.open("r", encoding="utf-8") as f:
            new_data = json.load(f)

        if not isinstance(new_data, dict):
            raise ValueError("Backup file must contain a JSON object.")

        if merge:
            self.data.update(new_data)
        else:
            self.data = new_data

        self._index = self._rebuild_index()
        self._atomic_save()

    def auto_backup(self) -> Path:
        """Automatically create a timestamped backup in BACKUP_DIR."""
        self.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.BACKUP_DIR / f"mydb_auto_{timestamp}.json"

        with backup_path.open("w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2, sort_keys=True)

        self.cleanup_old_backups()
        self.backup_summary()
        return backup_path

    def cleanup_old_backups(self) -> None:
        """Enforce MAX_BACKUPS and MAX_BACKUP_SIZE_MB limits."""
        backups = sorted(
            self.BACKUP_DIR.glob("mydb_auto_*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )

        for old_backup in backups[self.MAX_BACKUPS:]:
            try:
                old_backup.unlink()
            except Exception as e:
                print(f"⚠ Could not delete old backup {old_backup}: {e}")

        def folder_size_mb(path: Path) -> float:
            return sum(f.stat().st_size for f in path.glob("*") if f.is_file()) / (1024 * 1024)

        while folder_size_mb(self.BACKUP_DIR) > self.MAX_BACKUP_SIZE_MB and backups:
            oldest = backups.pop()
            try:
                oldest.unlink()
                print(f"🗑 Deleted {oldest} to maintain size limit")
            except Exception as e:
                print(f"⚠ Could not delete old backup {oldest}: {e}")

    def backup_summary(self) -> None:
        """Display number of backups and their total size."""
        backups = list(self.BACKUP_DIR.glob("*.json"))
        total_size = sum(b.stat().st_size for b in backups) / (1024 * 1024)
        print(f"📦 Backup folder contains {len(backups)} file(s), total size: {total_size:.2f} MB")

    # ---------------- Scheduled Backup ----------------
    def start_auto_backup_schedule(self, interval_minutes: int):
        """Start background thread for periodic backups."""
        if self._backup_thread and self._backup_thread.is_alive():
            print("⚠ Auto-backup schedule is already running.")
            return

        self._stop_backup_event = threading.Event()

        def backup_loop():
            while not self._stop_backup_event.is_set():
                print(f"⏳ Scheduled backup running... ({datetime.now()})")
                self.auto_backup()
                self._stop_backup_event.wait(interval_minutes * 60)

        self._backup_thread = threading.Thread(target=backup_loop, daemon=True)
        self._backup_thread.start()
        print(f"✅ Auto-backup schedule started (every {interval_minutes} minutes).")

    def stop_auto_backup_schedule(self):
        """Stop the background backup thread."""
        if self._stop_backup_event:
            self._stop_backup_event.set()
            if self._backup_thread:
                self._backup_thread.join()
            print("🛑 Auto-backup schedule stopped.")
