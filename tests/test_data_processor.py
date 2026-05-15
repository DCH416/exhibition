import os
import sys
import pytest
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_processor import DataProcessor


@pytest.fixture
def sample_csv(tmp_path):
    data = (
        'date,region,product,quantity,unit_price,customer_id\n'
        '2026-05-01,North,Widget A,12,19.9,C001\n'
        '2026-05-01,South,Widget B,8,24.5,C002\n'
        '2026-05-02,East,Widget A,15,19.9,C003\n'
        '2026-05-02,West,Widget C,5,32.0,C004\n'
        '2026-05-03,North,Widget B,11,24.5,C005\n'
    )
    filepath = os.path.join(tmp_path, 'test_input.csv')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(data)
    return filepath


@pytest.fixture
def sample_with_issues(tmp_path):
    data = (
        'date,region,product,quantity,unit_price,customer_id\n'
        '2026-05-01,North,Widget A,12,19.9,C001\n'
        '2026-05-01,South,Widget B,8,24.5,C002\n'
        '2026-05-02,East,Widget A,15,19.9,C003\n'
        '2026-05-02,West,Widget C,,32.0,C004\n'
        '2026-05-03,North,Widget B,11,24.5,C005\n'
        '2026-05-03,North,Widget B,11,24.5,C005\n'
        '2026-05-04,East,Widget C,200,32.0,C006\n'
    )
    filepath = os.path.join(tmp_path, 'test_dirty.csv')
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(data)
    return filepath


class TestDataProcessor:
    def test_load(self, sample_csv):
        dp = DataProcessor()
        df = dp.load(sample_csv)
        assert df is not None
        assert len(dp.cleaning_log) > 0
        assert dp.original_shape == (5, 6)

    def test_check_missing_values_no_missing(self, sample_csv):
        dp = DataProcessor()
        dp.load(sample_csv)
        issues = dp.check_missing_values()
        assert len(issues) == 0

    def test_check_missing_values_with_missing(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        issues = dp.check_missing_values()
        assert len(issues) > 0
        assert any('quantity' in i for i in issues)

    def test_handle_missing_values_drop(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        dp.handle_missing_values(strategy='drop')
        assert dp.df.isnull().sum().sum() == 0
        assert len(dp.df) == 6

    def test_handle_missing_values_fill_mean(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        dp.handle_missing_values(strategy='fill_mean')
        assert dp.df.isnull().sum().sum() == 0

    def test_check_duplicates(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        count = dp.check_duplicates()
        assert count > 0

    def test_remove_duplicates(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        dp.remove_duplicates()
        assert len(dp.df) == 6

    def test_check_outliers(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        count, outliers = dp.check_outliers('quantity')
        assert count > 0

    def test_handle_outliers_cap(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        dp.handle_outliers('quantity', method='cap')
        assert len(dp.df) == 7

    def test_handle_outliers_remove(self, sample_with_issues):
        dp = DataProcessor()
        dp.load(sample_with_issues)
        dp.handle_outliers('quantity', method='remove')
        assert len(dp.df) < 7

    def test_run_pipeline(self, sample_with_issues):
        dp = DataProcessor()
        output_path = dp.run_pipeline(sample_with_issues, output_dir='test_output')
        assert os.path.exists(output_path)
        cleaned = pd.read_csv(output_path)
        assert len(cleaned) > 0
        assert cleaned.isnull().sum().sum() == 0
        os.remove(output_path)
        os.rmdir('test_output')

    def test_get_summary(self, sample_csv):
        dp = DataProcessor()
        dp.load(sample_csv)
        summary = dp.get_summary()
        assert summary['original_shape'] == (5, 6)
        assert len(summary['columns']) == 6
        assert len(summary['cleaning_log']) > 0
