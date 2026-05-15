import json
import os
from datetime import datetime


class Memory:
    def __init__(self, storage_dir='memory'):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        self.history = []
        self._load()

    def _get_path(self):
        return os.path.join(self.storage_dir, 'session_history.json')

    def _load(self):
        path = self._get_path()
        if os.path.exists(path):
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.history = []

    def _save(self):
        with open(self._get_path(), 'w', encoding='utf-8') as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def add_record(self, action, detail=None, status='success'):
        record = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'detail': detail,
            'status': status,
        }
        self.history.append(record)
        self._save()

    def get_recent(self, n=5):
        return self.history[-n:] if self.history else []

    def get_all(self):
        return self.history

    def get_by_action(self, action):
        return [r for r in self.history if r['action'] == action]

    def get_summary(self):
        total = len(self.history)
        success = sum(1 for r in self.history if r['status'] == 'success')
        failed = sum(1 for r in self.history if r['status'] == 'failed')
        return {
            'total_records': total,
            'success': success,
            'failed': failed,
            'recent': self.get_recent(3),
        }

    def clear(self):
        self.history = []
        self._save()
