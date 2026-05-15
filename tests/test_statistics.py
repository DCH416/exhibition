import os
import sys
import pytest
import pandas as pd
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.statistics import StatisticsAnalyzer


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'region': ['North', 'South', 'East', 'West', 'North'],
        'product': ['Widget A', 'Widget B', 'Widget A', 'Widget C', 'Widget B'],
        'quantity': [12, 8, 15, 5, 11],
        'unit_price': [19.9, 24.5, 19.9, 32.0, 24.5],
        'customer_id': ['C001', 'C002', 'C003', 'C004', 'C005'],
    })


@pytest.fixture
def df_with_date():
    return pd.DataFrame({
        'date': pd.date_range('2026-05-01', periods=5, freq='D'),
        'region': ['North', 'South', 'East', 'West', 'North'],
        'quantity': [12, 8, 15, 5, 11],
        'unit_price': [19.9, 24.5, 19.9, 32.0, 24.5],
    })


class TestStatisticsAnalyzer:
    def test_basic_stats(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        stats = analyzer.basic_stats()
        assert stats['row_count'] == 5
        assert stats['column_count'] == 5
        assert 'region' in stats['categorical_columns']
        assert 'quantity' in stats['numeric_columns']

    def test_basic_stats_empty_df(self):
        analyzer = StatisticsAnalyzer(None)
        stats = analyzer.basic_stats()
        assert stats == {}

    def test_basic_stats_numeric_summary(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        stats = analyzer.basic_stats()
        assert 'numeric_summary' in stats
        assert 'quantity' in stats['numeric_summary']

    def test_basic_stats_categorical_summary(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        stats = analyzer.basic_stats()
        assert 'categorical_summary' in stats
        assert 'region' in stats['categorical_summary']
        assert stats['categorical_summary']['region']['unique_count'] == 4

    def test_group_stats(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        result = analyzer.group_stats('region', 'quantity', 'sum')
        assert isinstance(result, dict)
        assert 'North' in result

    def test_group_stats_no_agg_col(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        result = analyzer.group_stats('region')
        assert isinstance(result, dict)

    def test_group_stats_missing_column(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        result = analyzer.group_stats('nonexistent')
        assert 'error' in result

    def test_correlation_analysis(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        corr = analyzer.correlation_analysis()
        assert 'error' not in corr
        assert 'quantity' in corr
        assert 'unit_price' in corr

    def test_correlation_analysis_single_column(self):
        df = pd.DataFrame({'a': [1, 2, 3]})
        analyzer = StatisticsAnalyzer(df)
        corr = analyzer.correlation_analysis()
        assert 'error' in corr

    def test_time_series_analysis(self, df_with_date):
        analyzer = StatisticsAnalyzer(df_with_date)
        result = analyzer.time_series_analysis('date', 'quantity')
        assert 'error' not in result
        assert 'total' in result
        assert 'mean' in result
        assert 'max' in result

    def test_time_series_analysis_missing_column(self, df_with_date):
        analyzer = StatisticsAnalyzer(df_with_date)
        result = analyzer.time_series_analysis('nonexistent', 'quantity')
        assert 'error' in result

    def test_run_all(self, sample_df):
        analyzer = StatisticsAnalyzer(sample_df)
        results = analyzer.run_all()
        assert 'basic_stats' in results
        assert 'correlation' in results

    def test_load(self, sample_df):
        analyzer = StatisticsAnalyzer()
        result = analyzer.load(sample_df)
        assert result is analyzer
        assert analyzer.df is not None
