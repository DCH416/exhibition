import os
from datetime import datetime


class ReportGenerator:
    def __init__(self, output_dir='output'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_markdown(self, title, cleaning_summary, stats_results, charts_info, filename='report.md'):
        lines = []
        lines.append(f"# {title}")
        lines.append(f"\n> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("\n---")
        lines.append("\n## 1. 数据清洗报告\n")
        for log in cleaning_summary:
            lines.append(f"- {log}")
        if stats_results:
            basic = stats_results.get('basic_stats', {})
            lines.append(f"\n## 2. 基础统计\n")
            lines.append(f"- 总行数: {basic.get('row_count', 'N/A')}")
            lines.append(f"- 总列数: {basic.get('column_count', 'N/A')}")
            lines.append(f"- 数值列: {basic.get('numeric_columns', [])}")
            lines.append(f"- 类别列: {basic.get('categorical_columns', [])}")
            corr = stats_results.get('correlation', {})
            if corr and 'error' not in corr:
                lines.append(f"\n## 3. 相关性分析\n")
                lines.append(f"- 已计算 {len(corr)} 个数值列的相关性矩阵")
        if charts_info:
            lines.append(f"\n## 4. 可视化图表\n")
            for name, path in charts_info.items():
                lines.append(f"- [{name}]({path})")
        lines.append(f"\n## 5. 结论\n")
        lines.append("数据处理流程已完成，结果文件见上方链接。")
        content = '\n'.join(lines)
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        return filepath

    def generate_html(self, title, cleaning_summary, stats_results, charts_info, filename='report.html'):
        md_path = self.generate_markdown(title, cleaning_summary, stats_results, charts_info, 'temp_report.md')
        html = []
        html.append('<!DOCTYPE html>')
        html.append('<html lang="zh-CN">')
        html.append('<head><meta charset="UTF-8">')
        html.append(f'<title>{title}</title>')
        html.append('<style>')
        html.append('body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;'
                    'max-width:900px;margin:0 auto;padding:20px;line-height:1.6;color:#333}')
        html.append('h1{color:#1a56db;border-bottom:2px solid #1a56db;padding-bottom:10px}')
        html.append('h2{color:#2563eb;margin-top:30px}')
        html.append('h3{color:#374151}')
        html.append('ul{list-style:none;padding:0}')
        html.append('li{padding:4px 0;color:#555}')
        html.append('li::before{content:"▸";color:#1a56db;margin-right:8px}')
        html.append('a{color:#2563eb;text-decoration:none}')
        html.append('a:hover{text-decoration:underline}')
        html.append('.meta{color:#888;font-size:0.9em}')
        html.append('</style></head><body>')
        html.append(f'<h1>{title}</h1>')
        html.append(f'<p class="meta">生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>')
        html.append('<hr>')
        html.append('<h2>1. 数据清洗报告</h2><ul>')
        for log in cleaning_summary:
            html.append(f'<li>{log}</li>')
        html.append('</ul>')
        if stats_results:
            basic = stats_results.get('basic_stats', {})
            html.append('<h2>2. 基础统计</h2><ul>')
            html.append(f'<li>总行数: {basic.get("row_count", "N/A")}</li>')
            html.append(f'<li>总列数: {basic.get("column_count", "N/A")}</li>')
            html.append(f'<li>数值列: {basic.get("numeric_columns", [])}</li>')
            html.append(f'<li>类别列: {basic.get("categorical_columns", [])}</li>')
            html.append('</ul>')
        if charts_info:
            html.append('<h2>3. 可视化图表</h2>')
            for name, path in charts_info.items():
                if path and not path.startswith('data:'):
                    html.append(f'<p><img src="../{path}" alt="{name}" style="max-width:100%;margin:10px 0"></p>')
                else:
                    html.append(f'<p><img src="{path}" alt="{name}" style="max-width:100%;margin:10px 0"></p>')
        html.append('<h2>4. 结论</h2>')
        html.append('<p>数据处理流程已完成。</p>')
        html.append('</body></html>')
        content = '\n'.join(html)
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        os.remove(os.path.join(self.output_dir, 'temp_report.md'))
        return filepath
