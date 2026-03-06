
from flask import Flask, render_template_string, request, jsonify, redirect, url_for, session
import json
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'eco-remote-kanban-2026')

# 云端密码配置
KANBAN_PASSWORD = os.environ.get('KANBAN_PASSWORD', 'eco2026_remote_secure')

# 模拟Task数据 (云端版本)
SAMPLE_TASKS = {
    "projects_status": {
        "PROJ_ECO3.0_Task引擎": {
            "name": "ECO 3.0 Task引擎开发",
            "total_tasks": 4,
            "completed_tasks": 4,
            "completion_rate": 100,
            "status": "✅"
        },
        "PROJ_WeForce审计争议": {
            "name": "WeForce审计争议处理", 
            "total_tasks": 3,
            "completed_tasks": 0,
            "completion_rate": 0,
            "status": "🔴"
        }
    },
    "today_focus": [
        {
            "id": "Task-WeForce-001",
            "title": "签署黄律师Momo合约",
            "project_name": "WeForce审计争议",
            "priority": "🔴",
            "assignee": "Ecco"
        }
    ],
    "in_progress": [],
    "completed_today": [
        {
            "id": "Task-ECO3.0-004",
            "title": "看板界面全球访问部署",
            "project_name": "ECO 3.0 Task引擎",
            "assignee": "eco"
        }
    ]
}

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form.get('password')
        if password == KANBAN_PASSWORD:
            session['authenticated'] = True
            return redirect(url_for('kanban'))
        else:
            return render_template_string(LOGIN_TEMPLATE, error="密码错误")
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    session.pop('authenticated', None)
    return redirect(url_for('login'))

@app.route('/')
def kanban():
    if not session.get('authenticated'):
        return redirect(url_for('login'))
    
    return render_template_string(KANBAN_TEMPLATE, data=SAMPLE_TASKS)

@app.route('/api/kanban_data')
def api_kanban_data():
    if not session.get('authenticated'):
        return jsonify({"error": "未认证"}), 401
    
    return jsonify(SAMPLE_TASKS)

# HTML模板
LOGIN_TEMPLATE = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>🎯 ECO 3.0 看板</title>
<style>body{font-family:system-ui;background:linear-gradient(135deg,#667eea,#764ba2);margin:0;height:100vh;display:flex;align-items:center;justify-content:center}.login{background:white;padding:2rem;border-radius:10px;box-shadow:0 10px 25px rgba(0,0,0,.2);max-width:400px}.error{background:#ffebee;color:#c62828;padding:.75rem;border-radius:5px;margin-bottom:1rem}input{width:100%;padding:.75rem;border:2px solid #ddd;border-radius:5px;margin:.5rem 0}button{width:100%;padding:.75rem;background:#667eea;color:white;border:none;border-radius:5px;font-weight:500;cursor:pointer}button:hover{background:#5a6fd8}</style>
</head><body><div class="login"><h1>🎯 ECO 3.0 看板</h1><p>全球访问 • 隐私保护</p>
{% if error %}<div class="error">{{ error }}</div>{% endif %}
<form method="POST"><input type="password" name="password" placeholder="访问密码" required autofocus><button type="submit">进入看板</button></form>
<div style="margin-top:1rem;font-size:.875rem;color:#666;text-align:center">🛡️ HTTPS加密 • Session保护</div></div></body></html>'''

KANBAN_TEMPLATE = '''<!DOCTYPE html>
<html><head><meta charset="UTF-8"><title>🎯 ECO 3.0 看板</title>
<style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:system-ui;background:#f5f7fa;color:#333}.header{background:white;padding:1rem 2rem;border-bottom:1px solid #e1e5e9;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;z-index:100}.header h1{color:#2c3e50}.logout{background:#e74c3c;color:white;border:none;padding:.5rem 1rem;border-radius:5px;text-decoration:none}.main{padding:2rem;max-width:1400px;margin:0 auto}.kanban{display:grid;grid-template-columns:1fr 1fr 1fr;gap:2rem;margin-bottom:2rem}.column{background:white;border-radius:8px;padding:1.5rem;box-shadow:0 2px 10px rgba(0,0,0,.1)}.column h3{margin-bottom:1rem;padding-bottom:.5rem;border-bottom:2px solid #eee}.focus h3{border-color:#e74c3c;color:#e74c3c}.progress h3{border-color:#f39c12;color:#f39c12}.completed h3{border-color:#27ae60;color:#27ae60}.task{background:#fafbfc;border:1px solid #e1e5e9;border-radius:6px;padding:1rem;margin-bottom:.75rem}.task-title{font-weight:500;margin-bottom:.5rem}.task-meta{font-size:.8rem;color:#666;display:flex;justify-content:space-between}.projects{background:white;border-radius:8px;padding:1.5rem;box-shadow:0 2px 10px rgba(0,0,0,.1)}.project{display:flex;justify-content:space-between;align-items:center;padding:.75rem;border-bottom:1px solid #eee}.project:last-child{border-bottom:none}.progress-bar{width:200px;height:20px;background:#eee;border-radius:10px;overflow:hidden}.progress-fill{height:100%;background:#27ae60;transition:width .3s ease}@media (max-width:768px){.kanban{grid-template-columns:1fr}.main{padding:1rem}}</style>
</head><body><div class="header"><h1>🎯 ECO 3.0 看板</h1><div style="font-size:.875rem;color:#666">全球访问 • 实时同步</div><a href="/logout" class="logout">登出</a></div>
<div class="main"><div class="kanban"><div class="column focus"><h3>🔥 今日焦点 ({{ data.today_focus|length }})</h3>{% for task in data.today_focus %}<div class="task"><div class="task-title">{{ task.priority }} {{ task.title }}</div><div class="task-meta"><span>{{ task.project_name }}</span><span>{{ task.assignee }}</span></div></div>{% endfor %}</div>
<div class="column progress"><h3>🔄 进行中 ({{ data.in_progress|length }})</h3>{% for task in data.in_progress %}<div class="task"><div class="task-title">{{ task.priority }} {{ task.title }}</div><div class="task-meta"><span>{{ task.project_name }}</span><span>{{ task.assignee }}</span></div></div>{% endfor %}</div>
<div class="column completed"><h3>✅ 今日完成 ({{ data.completed_today|length }})</h3>{% for task in data.completed_today %}<div class="task"><div class="task-title">✅ {{ task.title }}</div><div class="task-meta"><span>{{ task.project_name }}</span><span>已完成</span></div></div>{% endfor %}</div></div>
<div class="projects"><h3>📊 项目状态总览</h3>{% for project_id, status in data.projects_status.items() %}<div class="project"><div><strong>{{ status.status }} {{ status.name }}</strong><div style="font-size:.8rem;color:#666">{{ status.completed_tasks }}/{{ status.total_tasks }} 任务完成</div></div><div class="progress-bar"><div class="progress-fill" style="width:{{ status.completion_rate }}%"></div></div><div style="margin-left:1rem;font-weight:500">{{ status.completion_rate }}%</div></div>{% endfor %}</div></div></body></html>'''

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
