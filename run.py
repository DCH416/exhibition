import os
import uuid
import shutil
from flask import Flask, render_template, request, jsonify, send_from_directory, session

from src.data_processor import DataProcessor
from src.statistics import StatisticsAnalyzer
from src.visualizer import Visualizer
from src.report_generator import ReportGenerator
from src.memory import Memory

app = Flask(__name__, template_folder='src/templates', static_folder='src/static')
app.secret_key = os.urandom(24).hex()

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

memory = Memory()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': '未选择文件'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400
    if not file.filename.endswith('.csv'):
        return jsonify({'error': '仅支持 CSV 文件'}), 400

    session_id = str(uuid.uuid4())[:8]
    upload_path = os.path.join(UPLOAD_FOLDER, f'{session_id}_{file.filename}')
    file.save(upload_path)

    session['session_id'] = session_id
    session['filename'] = file.filename
    session['upload_path'] = upload_path

    memory.add_record('upload', {'filename': file.filename, 'session_id': session_id})

    return jsonify({
        'message': '上传成功',
        'session_id': session_id,
        'filename': file.filename,
    })


@app.route('/process', methods=['POST'])
def process_data():
    upload_path = session.get('upload_path')
    filename = session.get('filename', 'unknown.csv')
    if not upload_path or not os.path.exists(upload_path):
        return jsonify({'error': '请先上传文件'}), 400

    session_id = session.get('session_id', 'unknown')
    output_dir = os.path.join(OUTPUT_FOLDER, session_id)
    charts_dir = os.path.join(output_dir, 'charts')
    os.makedirs(charts_dir, exist_ok=True)

    try:
        processor = DataProcessor()
        processor.run_pipeline(upload_path, output_dir=output_dir)
        cleaned_path = os.path.join(output_dir, 'cleaned.csv')
        cleaned_df = processor.df

        analyzer = StatisticsAnalyzer(cleaned_df)
        stats_results = analyzer.run_all()
        group_stats = {}
        if 'region' in cleaned_df.columns and 'quantity' in cleaned_df.columns:
            group_stats = analyzer.group_stats('region', 'quantity', 'sum')
        if 'date' in cleaned_df.columns and 'quantity' in cleaned_df.columns:
            ts = analyzer.time_series_analysis('date', 'quantity')

        visualizer = Visualizer(output_dir=charts_dir)
        chart_files = visualizer.generate_all(
            cleaned_df,
            date_col='date' if 'date' in cleaned_df.columns else None,
            region_col='region' if 'region' in cleaned_df.columns else None,
            sales_col='quantity' if 'quantity' in cleaned_df.columns else None,
        )

        chart_paths = {}
        for name, filepath in chart_files.items():
            rel_path = os.path.relpath(filepath, output_dir)
            chart_paths[name] = rel_path

        reporter = ReportGenerator(output_dir=output_dir)
        report_path = reporter.generate_html(
            f'数据分析报告 - {filename}',
            processor.cleaning_log,
            stats_results,
            chart_paths,
            filename='report.html',
        )

        summary = processor.get_summary()
        memory.add_record('process', {'session_id': session_id, 'status': 'success'})

        return jsonify({
            'message': '处理完成',
            'cleaning_log': processor.cleaning_log,
            'stats': stats_results,
            'charts': chart_paths,
            'report': 'report.html',
            'summary': summary,
        })

    except Exception as e:
        memory.add_record('process', {'session_id': session_id, 'error': str(e)}, status='failed')
        return jsonify({'error': f'处理失败: {str(e)}'}), 500


@app.route('/download/<session_id>/<path:filename>')
def download_file(session_id, filename):
    directory = os.path.join(OUTPUT_FOLDER, session_id)
    return send_from_directory(directory, filename)


@app.route('/history')
def get_history():
    summary = memory.get_summary()
    recent = memory.get_recent(10)
    return jsonify({'summary': summary, 'recent': recent})


@app.route('/memory/clear', methods=['POST'])
def clear_memory():
    memory.clear()
    return jsonify({'message': '记忆已清除'})


@app.route('/preview/<session_id>/<path:filename>')
def preview_file(session_id, filename):
    filepath = os.path.join(OUTPUT_FOLDER, session_id, filename)
    if not os.path.exists(filepath):
        return jsonify({'error': '文件不存在'}), 404
    if filename.endswith('.csv'):
        import pandas as pd
        df = pd.read_csv(filepath)
        return jsonify({
            'columns': list(df.columns),
            'rows': df.head(20).to_dict(orient='records'),
            'total_rows': len(df),
        })
    return send_from_directory(os.path.join(OUTPUT_FOLDER, session_id), filename)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
