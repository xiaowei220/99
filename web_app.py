"""
AI 动画生成器 - Web 应用
基于 Flask 的 Web 界面，替代原 tkinter GUI
运行: python web_app.py
默认端口: 5001
"""

import os
import sys
import uuid
import json
import time
import threading
import tempfile
from pathlib import Path

# 修复 Windows 中文版 GBK 编码问题
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from flask import Flask, render_template_string, request, jsonify, send_file, send_from_directory
from werkzeug.utils import secure_filename

# 导入项目模块
from config_manager import ConfigManager
from animation_engine import AnimationEngine
from presets import get_all_presets, get_presets_by_category

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max upload

# 初始化配置和引擎
config = ConfigManager()
engine = AnimationEngine(config)

# 上传文件临时目录
UPLOAD_DIR = Path(__file__).parent / 'uploads'
UPLOAD_DIR.mkdir(exist_ok=True)

# 任务状态存储
tasks = {}
tasks_lock = threading.Lock()

# ====== HTML 模板 ======
HTML_TEMPLATE = r'''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI 动画生成器</title>
    <style>
        :root {
            --bg: #1e1e2e;
            --fg: #cdd6f4;
            --accent: #89b4fa;
            --accent2: #a6e3a1;
            --warning: #f9e2af;
            --error: #f38ba8;
            --surface: #313244;
            --surface2: #45475a;
            --border: #585b70;
        }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Microsoft YaHei', 'Segoe UI', sans-serif;
            background: var(--bg);
            color: var(--fg);
            min-height: 100vh;
        }
        .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
        
        /* 顶部 */
        .header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 16px 0;
            border-bottom: 1px solid var(--border);
            margin-bottom: 20px;
        }
        .header h1 { color: var(--accent); font-size: 28px; }
        .api-status {
            background: var(--surface);
            padding: 8px 16px;
            border-radius: 8px;
            font-size: 14px;
            font-weight: bold;
        }
        .api-status.configured { color: var(--accent2); }
        .api-status.unconfigured { color: var(--warning); }

        /* 主体布局 */
        .main { display: flex; gap: 20px; min-height: 70vh; }
        .left-panel { flex: 1; display: flex; flex-direction: column; gap: 16px; }
        .right-panel { flex: 1; display: flex; flex-direction: column; gap: 16px; }

        /* 面板 */
        .panel {
            background: var(--surface);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid var(--border);
        }
        .panel h3 {
            color: var(--accent);
            margin-bottom: 12px;
            font-size: 18px;
        }

        /* 表单元素 */
        textarea {
            width: 100%;
            min-height: 150px;
            background: var(--bg);
            color: var(--fg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 12px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 14px;
            resize: vertical;
        }
        textarea:focus { outline: none; border-color: var(--accent); }

        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 14px;
            font-weight: bold;
            transition: all 0.2s;
            font-family: inherit;
        }
        .btn:hover { opacity: 0.85; transform: translateY(-1px); }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        .btn-primary { background: var(--accent); color: var(--bg); }
        .btn-success { background: var(--accent2); color: var(--bg); }
        .btn-warning { background: var(--warning); color: var(--bg); }
        .btn-danger { background: var(--error); color: var(--bg); }
        .btn-sm { padding: 6px 14px; font-size: 12px; }

        .btn-row { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 8px; }

        /* 文件上传 */
        .upload-area {
            border: 2px dashed var(--border);
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            cursor: pointer;
            transition: border-color 0.2s;
        }
        .upload-area:hover { border-color: var(--accent); }
        .upload-area.has-file { border-color: var(--accent2); border-style: solid; }
        #file-input { display: none; }
        .file-name { font-size: 13px; color: var(--accent2); margin-top: 8px; }

        /* 预设 */
        .preset-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
            gap: 8px;
        }
        .preset-btn {
            background: var(--surface2);
            color: var(--fg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px;
            cursor: pointer;
            font-size: 13px;
            text-align: center;
            transition: all 0.2s;
            font-family: inherit;
        }
        .preset-btn:hover { background: var(--accent); color: var(--bg); border-color: var(--accent); }

        /* 代码区 */
        .code-editor {
            width: 100%;
            min-height: 300px;
            background: var(--bg);
            color: var(--fg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 12px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 13px;
            resize: vertical;
            white-space: pre;
            overflow-wrap: normal;
            overflow-x: auto;
        }
        .code-editor:focus { outline: none; border-color: var(--accent); }

        /* 状态栏 */
        .status-bar {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 10px 16px;
            margin-top: 16px;
            font-size: 14px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .status-dot {
            width: 10px; height: 10px;
            border-radius: 50%;
            background: var(--accent2);
        }
        .status-dot.busy { background: var(--warning); animation: pulse 1s infinite; }
        .status-dot.error { background: var(--error); }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.3; }
        }

        /* 进度条 */
        .progress-bar {
            width: 100%;
            height: 4px;
            background: var(--surface2);
            border-radius: 2px;
            overflow: hidden;
            margin-top: 8px;
        }
        .progress-bar .fill {
            height: 100%;
            background: var(--accent);
            width: 0%;
            transition: width 0.3s;
        }

        /* 视频预览 */
        .video-preview {
            width: 100%;
            max-height: 400px;
            border-radius: 8px;
            margin-top: 12px;
            display: none;
        }
        .video-preview.show { display: block; }

        /* 设置面板 */
        .settings-panel {
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.7);
            z-index: 100;
            justify-content: center;
            align-items: center;
        }
        .settings-panel.show { display: flex; }
        .settings-content {
            background: var(--surface);
            border-radius: 16px;
            padding: 30px;
            max-width: 500px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
        }
        .settings-content h2 { color: var(--accent); margin-bottom: 20px; }
        .form-group { margin-bottom: 16px; }
        .form-group label {
            display: block;
            margin-bottom: 6px;
            color: var(--fg);
            font-size: 14px;
        }
        .form-group input, .form-group select {
            width: 100%;
            padding: 10px;
            background: var(--bg);
            color: var(--fg);
            border: 1px solid var(--border);
            border-radius: 8px;
            font-size: 14px;
            font-family: inherit;
        }
        .form-group input:focus, .form-group select:focus {
            outline: none;
            border-color: var(--accent);
        }

        /* 响应式 */
        @media (max-width: 900px) {
            .main { flex-direction: column; }
        }

        /* Toast */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 12px 20px;
            z-index: 200;
            animation: slideIn 0.3s ease;
            max-width: 400px;
        }
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- 顶部 -->
        <div class="header">
            <h1>🎬 AI 动画生成器</h1>
            <div class="api-status {{ 'configured' if configured else 'unconfigured' }}" id="api-status">
                {{ api_status }}
            </div>
        </div>

        <!-- 主体 -->
        <div class="main">
            <!-- 左侧面板 -->
            <div class="left-panel">
                <!-- 文字输入 -->
                <div class="panel">
                    <h3>📝 描述你想要的动画效果</h3>
                    <textarea id="description" placeholder="示例：画一个圆从左边移动到右边，同时改变颜色从红色到蓝色。最后展示一个数学公式 E=mc²。"></textarea>
                    
                    <!-- 图片上传 -->
                    <div class="upload-area" id="upload-area" onclick="document.getElementById('file-input').click()">
                        <span id="upload-text">📷 点击上传参考图片（可选）</span>
                        <div class="file-name" id="file-name"></div>
                    </div>
                    <input type="file" id="file-input" accept="image/*" onchange="handleFileSelect(event)">
                    
                    <div class="btn-row">
                        <button class="btn btn-primary" onclick="generateCode()" id="btn-generate">✨ 生成动画代码</button>
                        <button class="btn btn-sm btn-danger" onclick="clearImage()" id="btn-clear-img" style="display:none">清除图片</button>
                    </div>
                </div>

                <!-- 预设模板 -->
                <div class="panel">
                    <h3>🎬 预设模板（无需 API）</h3>
                    {% for cat_name, presets in categories.items() %}
                    <p style="color:var(--accent2);font-size:14px;margin:8px 0 4px;">▸ {{ cat_name }}</p>
                    <div class="preset-grid">
                        {% for preset in presets %}
                        <button class="preset-btn" onclick="loadPreset('{{ preset.name }}')">{{ preset.name }}</button>
                        {% endfor %}
                    </div>
                    {% endfor %}
                </div>
            </div>

            <!-- 右侧面板 -->
            <div class="right-panel">
                <!-- 代码编辑 -->
                <div class="panel" style="flex:1;display:flex;flex-direction:column;">
                    <h3>💻 生成的 Manim 代码（可编辑）</h3>
                    <textarea class="code-editor" id="code-editor" placeholder="点击「生成动画代码」或选择预设模板..."></textarea>
                    <div class="btn-row">
                        <button class="btn btn-success" onclick="renderAnimation()" id="btn-render">🎬 渲染动画</button>
                        <select id="quality" style="background:var(--bg);color:var(--fg);border:1px solid var(--border);border-radius:8px;padding:8px;font-family:inherit;">
                            <option value="l">低 (480p 快速)</option>
                            <option value="m">中 (720p)</option>
                            <option value="h">高 (1080p)</option>
                            <option value="k">4K</option>
                        </select>
                    </div>
                    
                    <!-- 进度条 -->
                    <div class="progress-bar" id="progress-bar" style="display:none;">
                        <div class="fill" id="progress-fill"></div>
                    </div>
                    
                    <!-- 视频预览 -->
                    <video class="video-preview" id="video-preview" controls></video>
                </div>
            </div>
        </div>

        <!-- 状态栏 -->
        <div class="status-bar">
            <div class="status-dot" id="status-dot"></div>
            <span id="status-text">就绪 - 请输入动画描述或选择预设</span>
        </div>
    </div>

    <!-- 设置面板 -->
    <div class="settings-panel" id="settings-panel">
        <div class="settings-content">
            <h2>⚙️ API 设置</h2>
            <div class="form-group">
                <label>API 提供商</label>
                <select id="setting-provider" onchange="onProviderChange()">
                    {% for pid, preset in providers.items() %}
                    <option value="{{ pid }}" {{ 'selected' if pid == current_provider }}>{{ preset.name_cn }}</option>
                    {% endfor %}
                </select>
            </div>
            <div class="form-group">
                <label>API 密钥</label>
                <input type="password" id="setting-key" placeholder="输入 API 密钥...">
            </div>
            <div class="form-group">
                <label>模型</label>
                <input type="text" id="setting-model" placeholder="模型名称">
            </div>
            <div class="form-group">
                <label>API Base URL（可选）</label>
                <input type="text" id="setting-base-url" placeholder="自定义 API 地址">
            </div>
            <div class="btn-row" style="justify-content:flex-end;">
                <button class="btn btn-sm" onclick="closeSettings()">取消</button>
                <button class="btn btn-primary" onclick="saveSettings()">保存设置</button>
            </div>
        </div>
    </div>

    <script>
        // 状态
        let currentImagePath = null;
        let currentVideoPath = null;
        let isBusy = false;

        // 初始化
        document.addEventListener('DOMContentLoaded', () => {
            document.getElementById('api-status').addEventListener('click', openSettings);
        });

        // 文件选择
        function handleFileSelect(event) {
            const file = event.target.files[0];
            if (!file) return;
            
            const formData = new FormData();
            formData.append('image', file);
            
            fetch('/upload', { method: 'POST', body: formData })
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        currentImagePath = data.path;
                        document.getElementById('file-name').textContent = '📷 ' + data.filename;
                        document.getElementById('upload-area').classList.add('has-file');
                        document.getElementById('btn-clear-img').style.display = 'inline-block';
                        document.getElementById('upload-text').textContent = '点击更换图片';
                    }
                });
        }

        function clearImage() {
            currentImagePath = null;
            document.getElementById('file-name').textContent = '';
            document.getElementById('upload-area').classList.remove('has-file');
            document.getElementById('btn-clear-img').style.display = 'none';
            document.getElementById('upload-text').textContent = '📷 点击上传参考图片（可选）';
            document.getElementById('file-input').value = '';
        }

        // 加载预设
        function loadPreset(name) {
            fetch('/preset/' + encodeURIComponent(name))
                .then(r => r.json())
                .then(data => {
                    if (data.success) {
                        document.getElementById('code-editor').value = data.code;
                        document.getElementById('description').value = data.description;
                        setStatus('已加载预设: ' + name);
                    }
                });
        }

        // 生成代码
        function generateCode() {
            if (isBusy) return;
            const description = document.getElementById('description').value.trim();
            if (!description) {
                showToast('请输入动画描述', 'warning');
                return;
            }
            
            isBusy = true;
            setBusy(true);
            setStatus('正在调用 AI 生成动画代码...');
            document.getElementById('btn-generate').disabled = true;
            showProgress(true);
            
            fetch('/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    description: description,
                    image_path: currentImagePath
                })
            })
            .then(r => r.json())
            .then(data => {
                isBusy = false;
                setBusy(false);
                document.getElementById('btn-generate').disabled = false;
                showProgress(false);
                
                if (data.success) {
                    document.getElementById('code-editor').value = data.code;
                    setStatus('✓ 代码生成完成！请检查代码后点击「渲染动画」');
                } else {
                    setStatus('✗ 生成失败: ' + data.error, true);
                    showToast('生成失败: ' + data.error, 'error');
                }
            })
            .catch(err => {
                isBusy = false;
                setBusy(false);
                document.getElementById('btn-generate').disabled = false;
                showProgress(false);
                setStatus('✗ 请求失败: ' + err.message, true);
            });
        }

        // 渲染动画
        function renderAnimation() {
            if (isBusy) return;
            const code = document.getElementById('code-editor').value.trim();
            if (!code) {
                showToast('没有可渲染的代码', 'warning');
                return;
            }
            
            isBusy = true;
            setBusy(true);
            setStatus('正在渲染动画...（可能需要 1-5 分钟）');
            document.getElementById('btn-render').disabled = true;
            showProgress(true);
            
            const quality = document.getElementById('quality').value;
            
            fetch('/render', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ code: code, quality: quality })
            })
            .then(r => r.json())
            .then(data => {
                isBusy = false;
                setBusy(false);
                document.getElementById('btn-render').disabled = false;
                showProgress(false);
                
                if (data.success) {
                    currentVideoPath = data.video_path;
                    const videoEl = document.getElementById('video-preview');
                    videoEl.src = '/video/' + encodeURIComponent(data.video_name);
                    videoEl.classList.add('show');
                    videoEl.load();
                    setStatus('✓ 渲染完成！视频: ' + data.video_name);
                    showToast('渲染完成！', 'success');
                } else {
                    setStatus('✗ 渲染失败: ' + data.error, true);
                    showToast('渲染失败: ' + data.error, 'error');
                }
            })
            .catch(err => {
                isBusy = false;
                setBusy(false);
                document.getElementById('btn-render').disabled = false;
                showProgress(false);
                setStatus('✗ 请求失败: ' + err.message, true);
            });
        }

        // 设置面板
        function openSettings() {
            document.getElementById('settings-panel').classList.add('show');
            // 加载当前设置
            fetch('/settings')
                .then(r => r.json())
                .then(data => {
                    document.getElementById('setting-provider').value = data.provider;
                    document.getElementById('setting-key').value = data.api_key || '';
                    document.getElementById('setting-model').value = data.model || '';
                    document.getElementById('setting-base-url').value = data.base_url || '';
                });
        }

        function closeSettings() {
            document.getElementById('settings-panel').classList.remove('show');
        }

        function saveSettings() {
            const data = {
                provider: document.getElementById('setting-provider').value,
                api_key: document.getElementById('setting-key').value,
                model: document.getElementById('setting-model').value,
                base_url: document.getElementById('setting-base-url').value
            };
            
            fetch('/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            })
            .then(r => r.json())
            .then(data => {
                if (data.success) {
                    closeSettings();
                    document.getElementById('api-status').textContent = data.status_text;
                    document.getElementById('api-status').className = 'api-status ' + (data.configured ? 'configured' : 'unconfigured');
                    showToast('设置已保存', 'success');
                }
            });
        }

        function onProviderChange() {
            // 切换 provider 时自动更新 base_url 和 model 提示
        }

        // 工具函数
        function setStatus(text, isError = false) {
            document.getElementById('status-text').textContent = text;
            const dot = document.getElementById('status-dot');
            dot.className = 'status-dot' + (isError ? ' error' : '');
        }

        function setBusy(busy) {
            const dot = document.getElementById('status-dot');
            if (busy) dot.classList.add('busy');
            else dot.classList.remove('busy');
        }

        function showProgress(show) {
            document.getElementById('progress-bar').style.display = show ? 'block' : 'none';
            if (show) {
                document.getElementById('progress-fill').style.width = '100%';
                document.getElementById('progress-fill').style.animation = 'none';
                document.getElementById('progress-fill').offsetHeight;
                document.getElementById('progress-fill').style.animation = '';
            }
        }

        function showToast(message, type) {
            const toast = document.createElement('div');
            toast.className = 'toast';
            toast.style.borderColor = type === 'error' ? 'var(--error)' : type === 'warning' ? 'var(--warning)' : 'var(--accent2)';
            toast.textContent = message;
            document.body.appendChild(toast);
            setTimeout(() => toast.remove(), 3000);
        }

        // 点击遮罩关闭设置
        document.getElementById('settings-panel').addEventListener('click', function(e) {
            if (e.target === this) closeSettings();
        });
    </script>
</body>
</html>
'''


# ====== 路由 ======

@app.route('/')
def index():
    """主页"""
    categories = get_presets_by_category()
    providers = config.PROVIDER_PRESETS
    api_status = config.get_api_status_text()
    configured = config.is_configured()
    current_provider = config.api_provider
    
    return render_template_string(
        HTML_TEMPLATE,
        categories=categories,
        providers=providers,
        api_status=api_status,
        configured=configured,
        current_provider=current_provider,
    )


@app.route('/upload', methods=['POST'])
def upload_image():
    """上传图片"""
    if 'image' not in request.files:
        return jsonify({'success': False, 'error': '没有文件'})
    
    file = request.files['image']
    if file.filename == '':
        return jsonify({'success': False, 'error': '文件名为空'})
    
    # 安全文件名
    ext = Path(file.filename).suffix.lower()
    safe_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
    filepath = UPLOAD_DIR / unique_name
    file.save(str(filepath))
    
    return jsonify({
        'success': True,
        'path': str(filepath),
        'filename': file.filename,
    })


@app.route('/preset/<name>')
def get_preset(name):
    """获取预设模板"""
    from presets import get_preset_by_name
    preset = get_preset_by_name(name)
    if preset:
        return jsonify({
            'success': True,
            'code': preset['code'],
            'description': preset['description'],
        })
    return jsonify({'success': False, 'error': '预设未找到'})


@app.route('/generate', methods=['POST'])
def generate_code():
    """生成动画代码"""
    data = request.get_json()
    description = data.get('description', '').strip()
    image_path = data.get('image_path', None)
    
    if not description:
        return jsonify({'success': False, 'error': '请输入动画描述'})
    
    if not config.is_configured():
        return jsonify({'success': False, 'error': '请先在设置中配置 API 密钥（点击右上角状态栏）'})
    
    try:
        code = engine.generate_code(description, image_path)
        return jsonify({'success': True, 'code': code})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/render', methods=['POST'])
def render_animation():
    """渲染动画"""
    data = request.get_json()
    code = data.get('code', '').strip()
    quality = data.get('quality', 'l')
    
    if not code:
        return jsonify({'success': False, 'error': '没有可渲染的代码'})
    
    if not engine.check_manim_installed():
        return jsonify({'success': False, 'error': 'Manim 未安装，请先在服务器上安装 Manim'})
    
    try:
        video_path = engine.render(code, quality)
        video_name = os.path.basename(video_path)
        return jsonify({
            'success': True,
            'video_path': video_path,
            'video_name': video_name,
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})


@app.route('/video/<path:filename>')
def serve_video(filename):
    """提供视频文件"""
    output_dir = Path(config.output_dir)
    # 搜索视频文件
    video_path = output_dir / filename
    if video_path.exists():
        return send_file(str(video_path), mimetype='video/mp4')
    
    # 在子目录中搜索
    for f in output_dir.rglob(filename):
        return send_file(str(f), mimetype='video/mp4')
    
    return jsonify({'error': '视频文件未找到'}), 404


@app.route('/settings', methods=['GET', 'POST'])
def settings():
    """获取/保存设置"""
    if request.method == 'GET':
        return jsonify({
            'provider': config.api_provider,
            'api_key': config.get_provider_key(config.api_provider) or '',
            'model': config.get_provider_model(config.api_provider) or '',
            'base_url': config.api_base_url or '',
        })
    
    # POST - 保存设置
    data = request.get_json()
    provider = data.get('provider', config.api_provider)
    api_key = data.get('api_key', '')
    model = data.get('model', '')
    base_url = data.get('base_url', '')
    
    config.api_provider = provider
    if api_key:
        config.set_provider_key(provider, api_key)
    if model:
        config.set_provider_model(provider, model)
    if base_url:
        config.api_base_url = base_url
    
    # 重置 AI 客户端
    engine._ai_client = None
    
    return jsonify({
        'success': True,
        'status_text': config.get_api_status_text(),
        'configured': config.is_configured(),
    })


@app.route('/status')
def status():
    """获取状态"""
    return jsonify({
        'configured': config.is_configured(),
        'api_status': config.get_api_status_text(),
        'manim_installed': engine.check_manim_installed(),
        'latex_installed': engine.check_latex(),
    })


# ====== 启动 ======

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print('=' * 60)
    print('  AI 动画生成器 - Web 版')
    print('=' * 60)
    print()
    print(f'  访问地址: http://localhost:{port}')
    print(f'  API 状态: {config.get_api_status_text()}')
    print(f'  Manim: {"已安装" if engine.check_manim_installed() else "未安装"}')
    print(f'  LaTeX: {"已安装" if engine.check_latex() else "未安装"}')
    print()
    print('  按 Ctrl+C 停止服务器')
    print('=' * 60)

    app.run(host='0.0.0.0', port=port, debug=False, threaded=True)
