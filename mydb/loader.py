from pathlib import Path
import json
from typing import Dict, Any

def load_data(data_path: Path) -> Dict[str, Dict[str, Any]]:
    if data_path.exists():
        with data_path.open("r", encoding="utf-8") as f:
            raw = json.load(f)
        if not isinstance(raw, dict):
            raise ValueError("Data file must contain a top-level JSON object (dict).")
        validated = {}
        for k, v in raw.items():
            if not isinstance(k, str):
                raise ValueError("All keys must be strings.")
            if not isinstance(v, dict):
                raise ValueError(f"Record at key {k!r} must be a JSON object.")
            validated[k] = v
        return validated
    return {}

def atomic_save(data_path: Path, data: dict) -> None:
    tmp = data_path.with_suffix(data_path.suffix + ".tmp")
    data_path.parent.mkdir(parents=True, exist_ok=True)
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.flush()
        import os
        if hasattr(os, "fsync"):
            os.fsync(f.fileno())
    tmp.replace(data_path)

def rebuild_index(data: Dict[str, Dict[str, Any]]) -> dict:
    index = {}
    for key, record in data.items():
        index[key] = 1
        for field, value in record.items():
            idx_key = (field, value)
            if idx_key not in index:
                index[idx_key] = set()
            index[idx_key].add(key)
    return index
