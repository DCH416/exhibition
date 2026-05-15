import pandas as pd
import numpy as np


class StatisticsAnalyzer:
    def __init__(self, df=None):
        self.df = df
        self.results = {}

    def load(self, df):
        self.df = df
        return self

    def basic_stats(self):
        if self.df is None:
            return {}
        numeric = self.df.select_dtypes(include='number')
        categorical = self.df.select_dtypes(exclude='number')
        stats = {
            'row_count': len(self.df),
            'column_count': len(self.df.columns),
            'numeric_columns': list(numeric.columns),
            'categorical_columns': list(categorical.columns),
        }
        if not numeric.empty:
            stats['numeric_summary'] = numeric.describe().to_dict()
        if not categorical.empty:
            stats['categorical_summary'] = {
                col: {
                    'unique_count': self.df[col].nunique(),
                    'top_values': self.df[col].value_counts().head(5).to_dict(),
                    'missing_count': int(self.df[col].isnull().sum()),
                }
                for col in categorical.columns
            }
        self.results['basic_stats'] = stats
        return stats

    def group_stats(self, group_col, agg_col=None, agg_func='mean'):
        if self.df is None:
            return {}
        if group_col not in self.df.columns:
            return {'error': f"列 '{group_col}' 不存在"}
        if agg_col:
            if agg_col not in self.df.columns:
                return {'error': f"列 '{agg_col}' 不存在"}
            result = self.df.groupby(group_col)[agg_col].agg(agg_func).to_dict()
        else:
            numeric = self.df.select_dtypes(include='number').columns
            if len(numeric) == 0:
                return {'error': '没有数值列可聚合'}
            result = self.df.groupby(group_col)[numeric].agg(agg_func).to_dict()
        key = f'group_stats_{group_col}'
        self.results[key] = result
        return result

    def correlation_analysis(self):
        if self.df is None:
            return {}
        numeric = self.df.select_dtypes(include='number')
        if numeric.shape[1] < 2:
            return {'error': '至少需要2个数值列才能计算相关性'}
        corr = numeric.corr()
        self.results['correlation'] = corr.to_dict()
        return corr.to_dict()

    def time_series_analysis(self, date_col, value_col, agg_func='sum'):
        if self.df is None:
            return {}
        if date_col not in self.df.columns or value_col not in self.df.columns:
            return {'error': '日期列或数值列不存在'}
        df = self.df.copy()
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        df = df.dropna(subset=[date_col])
        df['date'] = df[date_col]
        daily = df.groupby(pd.Grouper(key=date_col, freq='D'))[value_col].agg(agg_func)
        result = {
            'date': [str(d.date()) for d in daily.index],
            'value': [float(v) for v in daily.values],
            'total': float(daily.sum()),
            'mean': float(daily.mean()),
            'max': float(daily.max()),
            'min': float(daily.min()),
        }
        self.results['time_series'] = result
        return result

    def run_all(self):
        return {
            'basic_stats': self.basic_stats(),
            'correlation': self.correlation_analysis(),
        }
