import pandas as pd
import os
from datetime import datetime


class DataProcessor:
    def __init__(self):
        self.df = None
        self.original_shape = None
        self.cleaning_log = []

    def load(self, filepath):
        self.df = pd.read_csv(filepath)
        self.original_shape = self.df.shape
        self.cleaning_log = [f"加载文件: {os.path.basename(filepath)}"]
        self.cleaning_log.append(f"原始数据: {self.df.shape[0]} 行, {self.df.shape[1]} 列")
        return self.df

    def check_column_names(self, standard_columns=None):
        issues = []
        if standard_columns:
            missing = set(standard_columns) - set(self.df.columns)
            extra = set(self.df.columns) - set(standard_columns)
            if missing:
                issues.append(f"缺少标准列: {missing}")
            if extra:
                issues.append(f"存在额外列: {extra}")
        has_spaces = [c for c in self.df.columns if ' ' in c or c != c.strip()]
        if has_spaces:
            issues.append(f"列名含空格或前后空白: {has_spaces}")
            self.df.columns = self.df.columns.str.strip().str.replace(' ', '_')
            issues.append("已自动清理列名中的空格")
        return issues

    def check_missing_values(self):
        missing_counts = self.df.isnull().sum()
        missing = missing_counts[missing_counts > 0]
        issues = []
        if not missing.empty:
            for col, count in missing.items():
                issues.append(f"列 '{col}' 缺失 {count} 个值")
            self.cleaning_log.append(f"缺失值处理: {dict(missing)}")
        else:
            self.cleaning_log.append("缺失值检查: 无缺失值")
        return issues

    def handle_missing_values(self, strategy='drop'):
        before = self.df.isnull().sum().sum()
        if before == 0:
            return
        if strategy == 'drop':
            self.df = self.df.dropna()
        elif strategy == 'fill_forward':
            self.df = self.df.ffill()
        elif strategy == 'fill_zero':
            self.df = self.df.fillna(0)
        elif strategy == 'fill_mean':
            numeric_cols = self.df.select_dtypes(include='number').columns
            self.df[numeric_cols] = self.df[numeric_cols].fillna(self.df[numeric_cols].mean())
        after = self.df.isnull().sum().sum()
        self.cleaning_log.append(f"缺失值: 处理前 {before} 个, 处理后 {after} 个 (策略: {strategy})")

    def check_duplicates(self, subset=None):
        dups = self.df.duplicated(subset=subset, keep='first')
        count = dups.sum()
        if count > 0:
            self.cleaning_log.append(f"发现 {count} 条重复行")
        else:
            self.cleaning_log.append("重复值检查: 无重复行")
        return count

    def remove_duplicates(self, subset=None):
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=subset, keep='first')
        after = len(self.df)
        removed = before - after
        if removed > 0:
            self.cleaning_log.append(f"移除 {removed} 条重复行")

    def check_outliers(self, column, method='iqr', factor=1.5):
        if column not in self.df.columns:
            return 0, []
        if not pd.api.types.is_numeric_dtype(self.df[column]):
            return 0, []
        data = self.df[column].dropna()
        if method == 'iqr':
            Q1 = data.quantile(0.25)
            Q3 = data.quantile(0.75)
            IQR = Q3 - Q1
            lower = Q1 - factor * IQR
            upper = Q3 + factor * IQR
            outliers = self.df[(self.df[column] < lower) | (self.df[column] > upper)]
            count = len(outliers)
            if count > 0:
                self.cleaning_log.append(
                    f"异常值检查: 列 '{column}' 发现 {count} 个异常值 "
                    f"(范围: [{lower:.2f}, {upper:.2f}])"
                )
            return count, outliers
        return 0, []

    def handle_outliers(self, column, method='cap', factor=1.5):
        if column not in self.df.columns:
            return
        if not pd.api.types.is_numeric_dtype(self.df[column]):
            return
        data = self.df[column].dropna()
        Q1 = data.quantile(0.25)
        Q3 = data.quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - factor * IQR
        upper = Q3 + factor * IQR
        before = ((self.df[column] < lower) | (self.df[column] > upper)).sum()
        if method == 'cap':
            self.df[column] = self.df[column].clip(lower, upper)
        elif method == 'remove':
            self.df = self.df[(self.df[column] >= lower) & (self.df[column] <= upper)]
        after = ((self.df[column] < lower) | (self.df[column] > upper)).sum()
        self.cleaning_log.append(
            f"异常值处理: 列 '{column}' 处理前 {before} 个, 处理后 {after} 个 (策略: {method})"
        )

    def check_data_types(self, type_map=None):
        issues = []
        if type_map:
            for col, dtype in type_map.items():
                if col in self.df.columns:
                    try:
                        self.df[col] = self.df[col].astype(dtype)
                        issues.append(f"列 '{col}' 已转换为 {dtype}")
                    except (ValueError, TypeError) as e:
                        issues.append(f"列 '{col}' 类型转换失败: {e}")
        return issues

    def run_pipeline(self, filepath, output_dir='output'):
        self.load(filepath)
        self.check_column_names()
        self.check_missing_values()
        self.handle_missing_values(strategy='fill_mean')
        self.check_duplicates()
        self.remove_duplicates()
        numeric_cols = self.df.select_dtypes(include='number').columns
        for col in numeric_cols:
            self.check_outliers(col)
            self.handle_outliers(col, method='cap')
        os.makedirs(output_dir, exist_ok=True)
        output_path = os.path.join(output_dir, 'cleaned.csv')
        self.df.to_csv(output_path, index=False)
        self.cleaning_log.append(f"清洗完成 -> {output_path}")
        return output_path

    def get_summary(self):
        return {
            'original_shape': self.original_shape,
            'current_shape': self.df.shape if self.df is not None else None,
            'columns': list(self.df.columns) if self.df is not None else [],
            'dtypes': {str(k): str(v) for k, v in self.df.dtypes.items()} if self.df is not None else {},
            'cleaning_log': self.cleaning_log,
        }
