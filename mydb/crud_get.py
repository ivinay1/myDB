import json

class GetMixin:
    def get(self, key: str) -> dict:
        if key not in self.data:
            raise KeyError(f"Key '{key}' not found.")
        return json.loads(json.dumps(self.data[key]))
