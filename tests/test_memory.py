import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.memory import Memory


class TestMemory:
    def test_init(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        assert mem.history == []

    def test_add_record(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('upload', {'filename': 'test.csv'}, 'success')
        assert len(mem.history) == 1
        assert mem.history[0]['action'] == 'upload'
        assert mem.history[0]['status'] == 'success'

    def test_add_failed_record(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('process', {'error': 'timeout'}, 'failed')
        assert mem.history[0]['status'] == 'failed'

    def test_get_recent(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        for i in range(5):
            mem.add_record(f'action_{i}', None, 'success')
        recent = mem.get_recent(3)
        assert len(recent) == 3
        assert recent[-1]['action'] == 'action_4'

    def test_get_all(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('a', None, 'success')
        mem.add_record('b', None, 'success')
        assert len(mem.get_all()) == 2

    def test_get_by_action(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('upload', None, 'success')
        mem.add_record('process', None, 'success')
        mem.add_record('upload', None, 'success')
        records = mem.get_by_action('upload')
        assert len(records) == 2

    def test_get_summary(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('a', None, 'success')
        mem.add_record('b', None, 'failed')
        summary = mem.get_summary()
        assert summary['total_records'] == 2
        assert summary['success'] == 1
        assert summary['failed'] == 1

    def test_clear(self, tmp_path):
        mem = Memory(storage_dir=str(tmp_path))
        mem.add_record('a', None, 'success')
        mem.clear()
        assert mem.history == []

    def test_persistence(self, tmp_path):
        mem1 = Memory(storage_dir=str(tmp_path))
        mem1.add_record('upload', {'f': 'test.csv'}, 'success')
        mem2 = Memory(storage_dir=str(tmp_path))
        assert len(mem2.history) == 1
        assert mem2.history[0]['action'] == 'upload'
