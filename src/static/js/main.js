let currentSessionId = null;
let currentFilename = null;

document.addEventListener('DOMContentLoaded', () => {
    const uploadArea = document.getElementById('uploadArea');
    const fileInput = document.getElementById('fileInput');
    const selectBtn = document.getElementById('selectBtn');
    const processBtn = document.getElementById('processBtn');
    const fileInfo = document.getElementById('fileInfo');

    selectBtn.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('click', () => fileInput.click());

    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            fileInput.files = e.dataTransfer.files;
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            handleFileSelect(fileInput.files[0]);
        }
    });

    processBtn.addEventListener('click', startProcessing);

    document.getElementById('reportBtn').addEventListener('click', openReport);
    document.getElementById('downloadBtn').addEventListener('click', downloadCleaned);
    document.getElementById('historyBtn').addEventListener('click', loadHistory);
    document.getElementById('clearMemoryBtn').addEventListener('click', clearMemory);
});

function handleFileSelect(file) {
    if (!file.name.endsWith('.csv')) {
        alert('请选择 CSV 文件');
        return;
    }
    document.getElementById('fileInfo').textContent = `已选择: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    document.getElementById('processBtn').disabled = false;
    currentFilename = file.name;
    uploadFile(file);
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    try {
        const res = await fetch('/upload', { method: 'POST', body: formData });
        const data = await res.json();
        if (data.error) {
            alert(data.error);
            return;
        }
        currentSessionId = data.session_id;
    } catch (err) {
        alert('上传失败: ' + err.message);
    }
}

async function startProcessing() {
    if (!currentSessionId) {
        alert('请先上传文件');
        return;
    }
    const processBtn = document.getElementById('processBtn');
    const progressSection = document.getElementById('progressSection');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultSection = document.getElementById('resultSection');

    processBtn.disabled = true;
    progressSection.style.display = 'block';
    resultSection.style.display = 'none';
    progressFill.style.width = '0%';

    progressFill.style.width = '30%';
    progressText.textContent = '正在分析数据...';

    try {
        const res = await fetch('/process', { method: 'POST' });
        const data = await res.json();

        progressFill.style.width = '80%';
        progressText.textContent = '正在生成结果...';

        if (data.error) {
            progressText.textContent = '处理失败: ' + data.error;
            progressFill.style.width = '100%';
            progressFill.style.background = '#dc2626';
            processBtn.disabled = false;
            return;
        }

        displayResults(data);
        progressFill.style.width = '100%';
        progressText.textContent = '处理完成！';
        setTimeout(() => {
            progressSection.style.display = 'none';
        }, 1000);

    } catch (err) {
        progressText.textContent = '处理失败: ' + err.message;
        progressFill.style.background = '#dc2626';
        progressFill.style.width = '100%';
    } finally {
        processBtn.disabled = false;
    }
}

function displayResults(data) {
    const resultSection = document.getElementById('resultSection');
    resultSection.style.display = 'block';

    const logList = document.getElementById('cleaningLog');
    logList.innerHTML = '';
    data.cleaning_log.forEach(log => {
        const li = document.createElement('li');
        li.textContent = log;
        logList.appendChild(li);
    });

    const statsContent = document.getElementById('statsContent');
    const statsGrid = document.getElementById('statsGrid');
    statsGrid.innerHTML = '';

    const basic = data.stats?.basic_stats || {};
    const summary = data.summary || {};

    const statItems = [
        { label: '原始行数', value: summary.original_shape?.[0] || 'N/A' },
        { label: '原始列数', value: summary.original_shape?.[1] || 'N/A' },
        { label: '清洗后行数', value: summary.current_shape?.[0] || 'N/A' },
        { label: '清洗后列数', value: summary.current_shape?.[1] || 'N/A' },
    ];
    statItems.forEach(item => {
        const div = document.createElement('div');
        div.className = 'stat-card';
        div.innerHTML = `<div class="stat-value">${item.value}</div><div class="stat-label">${item.label}</div>`;
        statsGrid.appendChild(div);
    });

    const chartsGrid = document.getElementById('chartsGrid');
    chartsGrid.innerHTML = '';
    if (data.charts) {
        Object.entries(data.charts).forEach(([name, path]) => {
            const img = document.createElement('img');
            img.src = `/download/${currentSessionId}/${path}`;
            img.alt = name;
            img.title = name;
            chartsGrid.appendChild(img);
        });
    }

    loadPreview();
}

async function loadPreview() {
    const container = document.getElementById('previewTable');
    if (!currentSessionId) return;
    try {
        const res = await fetch(`/preview/${currentSessionId}/cleaned.csv`);
        const data = await res.json();
        if (data.error) {
            container.innerHTML = `<p class="error">${data.error}</p>`;
            return;
        }
        let html = '<table><thead><tr>';
        data.columns.forEach(col => { html += `<th>${col}</th>`; });
        html += '</tr></thead><tbody>';
        data.rows.forEach(row => {
            html += '<tr>';
            data.columns.forEach(col => { html += `<td>${row[col] ?? ''}</td>`; });
            html += '</tr>';
        });
        html += '</tbody></table>';
        html += `<p style="margin-top:8px;color:#6b7280;font-size:0.85em">显示前 ${data.rows.length} 行，共 ${data.total_rows} 行</p>`;
        container.innerHTML = html;
    } catch (err) {
        container.innerHTML = '<p class="error">加载预览失败</p>';
    }
}

function openReport() {
    if (currentSessionId) {
        window.open(`/download/${currentSessionId}/report.html`, '_blank');
    }
}

function downloadCleaned() {
    if (currentSessionId) {
        const a = document.createElement('a');
        a.href = `/download/${currentSessionId}/cleaned.csv`;
        a.download = currentFilename ? currentFilename.replace('.csv', '_cleaned.csv') : 'cleaned.csv';
        a.click();
    }
}

async function loadHistory() {
    const section = document.getElementById('historySection');
    const content = document.getElementById('historyContent');
    section.style.display = section.style.display === 'none' ? 'block' : 'none';
    if (section.style.display === 'none') return;
    try {
        const res = await fetch('/history');
        const data = await res.json();
        content.innerHTML = '';
        if (data.summary) {
            const summaryHtml = `
                <div class="stats-grid" style="margin-bottom:16px">
                    <div class="stat-card"><div class="stat-value">${data.summary.total_records}</div><div class="stat-label">总记录</div></div>
                    <div class="stat-card"><div class="stat-value">${data.summary.success}</div><div class="stat-label">成功</div></div>
                    <div class="stat-card"><div class="stat-value">${data.summary.failed}</div><div class="stat-label">失败</div></div>
                </div>
            `;
            content.innerHTML += summaryHtml;
        }
        if (data.recent && data.recent.length > 0) {
            data.recent.reverse().forEach(item => {
                const div = document.createElement('div');
                div.className = 'history-item';
                const statusClass = item.status === 'failed' ? 'status-failed' : '';
                div.innerHTML = `
                    <div><span class="action">${item.action}</span>
                    <span class="${statusClass}">[${item.status}]</span></div>
                    <div class="timestamp">${item.timestamp}</div>
                    <div class="detail">${JSON.stringify(item.detail || '')}</div>
                `;
                content.appendChild(div);
            });
        } else {
            content.innerHTML += '<p style="color:#6b7280">暂无处理记录</p>';
        }
    } catch (err) {
        content.innerHTML = '<p class="error">加载历史失败</p>';
    }
}

async function clearMemory() {
    if (!confirm('确定清除所有处理记忆？')) return;
    try {
        await fetch('/memory/clear', { method: 'POST' });
        document.getElementById('historyContent').innerHTML = '<p style="color:#6b7280">记忆已清除</p>';
    } catch (err) {
        alert('清除失败');
    }
}
