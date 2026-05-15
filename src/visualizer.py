import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import pandas as pd
import os
import base64
from io import BytesIO


plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


class Visualizer:
    def __init__(self, output_dir='output/charts'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _save_or_encode(self, filename, fmt='png', dpi=100):
        if filename:
            filepath = os.path.join(self.output_dir, filename)
            plt.savefig(filepath, dpi=dpi, bbox_inches='tight', format=fmt)
            plt.close()
            return filepath
        else:
            buf = BytesIO()
            plt.savefig(buf, dpi=dpi, bbox_inches='tight', format='png')
            plt.close()
            buf.seek(0)
            return base64.b64encode(buf.read()).decode('utf-8')

    def distribution(self, df, column, filename=None):
        if column not in df.columns:
            return None
        fig, axes = plt.subplots(1, 2, figsize=(12, 4))
        data = df[column].dropna()
        axes[0].hist(data, bins=20, edgecolor='white', color='steelblue')
        axes[0].set_title(f'{column} 分布直方图')
        axes[0].set_xlabel(column)
        axes[0].set_ylabel('频数')
        axes[1].boxplot(data, vert=True, patch_artist=True,
                        boxprops=dict(facecolor='lightblue'))
        axes[1].set_title(f'{column} 箱线图')
        axes[1].set_ylabel(column)
        plt.tight_layout()
        return self._save_or_encode(filename)

    def bar_chart(self, df, category_col, value_col=None, filename=None):
        if category_col not in df.columns:
            return None
        fig, ax = plt.subplots(figsize=(10, 5))
        if value_col and value_col in df.columns:
            data = df.groupby(category_col)[value_col].sum().sort_values(ascending=False)
        else:
            data = df[category_col].value_counts()
        colors = plt.cm.Blues(np.linspace(0.4, 0.8, len(data)))
        data.plot(kind='bar', ax=ax, color=colors, edgecolor='white')
        ax.set_title(f'{category_col} 统计')
        ax.set_xlabel(category_col)
        ax.set_ylabel('数量')
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        return self._save_or_encode(filename)

    def time_series(self, df, date_col, value_col, filename=None):
        if date_col not in df.columns or value_col not in df.columns:
            return None
        plot_df = df.copy()
        plot_df[date_col] = pd.to_datetime(plot_df[date_col], errors='coerce')
        plot_df = plot_df.dropna(subset=[date_col])
        daily = plot_df.groupby(pd.Grouper(key=date_col, freq='D'))[value_col].sum()
        fig, ax = plt.subplots(figsize=(12, 4))
        ax.plot(daily.index, daily.values, marker='o', linestyle='-',
                color='steelblue', linewidth=1.5, markersize=4)
        ax.fill_between(daily.index, daily.values, alpha=0.15, color='steelblue')
        ax.set_title(f'{value_col} 时间趋势')
        ax.set_xlabel('日期')
        ax.set_ylabel(value_col)
        ax.tick_params(axis='x', rotation=45)
        plt.tight_layout()
        return self._save_or_encode(filename)

    def correlation_heatmap(self, df, filename=None):
        numeric = df.select_dtypes(include='number')
        if numeric.shape[1] < 2:
            return None
        corr = numeric.corr()
        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(corr, annot=True, cmap='Blues', fmt='.2f',
                    linewidths=0.5, ax=ax, cbar_kws={'shrink': 0.8})
        ax.set_title('相关性热力图')
        plt.tight_layout()
        return self._save_or_encode(filename)

    def pie_chart(self, df, column, filename=None):
        if column not in df.columns:
            return None
        data = df[column].value_counts()
        fig, ax = plt.subplots(figsize=(6, 6))
        colors = plt.cm.Blues(np.linspace(0.3, 0.8, len(data)))
        wedges, texts, autotexts = ax.pie(
            data.values, labels=data.index, autopct='%1.1f%%',
            colors=colors, startangle=90
        )
        ax.set_title(f'{column} 占比')
        plt.tight_layout()
        return self._save_or_encode(filename)

    def region_sales(self, df, region_col, sales_col, filename=None):
        return self.bar_chart(df, region_col, sales_col, filename)

    def generate_all(self, df, date_col=None, region_col=None, sales_col=None):
        results = {}
        numeric_cols = df.select_dtypes(include='number').columns
        for col in numeric_cols[:3]:
            result = self.distribution(df, col, f'dist_{col}.png')
            if result:
                results[f'dist_{col}'] = result
        cat_cols = df.select_dtypes(exclude='number').columns
        for col in cat_cols[:3]:
            result = self.bar_chart(df, col, filename=f'bar_{col}.png')
            if result:
                results[f'bar_{col}'] = result
        if len(numeric_cols) >= 2:
            result = self.correlation_heatmap(df, 'correlation.png')
            if result:
                results['correlation'] = result
        if date_col and sales_col:
            result = self.time_series(df, date_col, sales_col, 'time_series.png')
            if result:
                results['time_series'] = result
        if region_col and sales_col:
            result = self.region_sales(df, region_col, sales_col, 'region_sales.png')
            if result:
                results['region_sales'] = result
        return results
