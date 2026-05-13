"""
HTML 报告生成器
使用 Jinja2 模板生成 HTML 叙事报告
"""
from typing import Optional
from pathlib import Path
from jinja2 import Template

from ..models import NarrativeReport


class HTMLReporter:
    """HTML 报告生成器"""

    def __init__(self, template_path: Optional[str] = None):
        self.template_path = template_path

    def generate(self, report: NarrativeReport) -> str:
        """生成 HTML 报告"""
        html_template = self._get_template()

        # 准备数据
        context = {
            'title': report.title,
            'time_range': report.time_range,
            'total_count': report.total_count,
            'entries': report.entries,
            'summary': report.summary,
            'filters_applied': report.filters_applied
        }

        return html_template.render(**context)

    def _get_template(self) -> Template:
        """获取 HTML 模板"""
        template_str = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; background: #f5f7fa; color: #333; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; margin-bottom: 20px; }
        .header h1 { font-size: 24px; margin-bottom: 10px; }
        .header .meta { opacity: 0.9; font-size: 14px; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 15px; margin-bottom: 20px; }
        .stat-card { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); text-align: center; }
        .stat-card .value { font-size: 32px; font-weight: bold; color: #667eea; }
        .stat-card .label { color: #666; font-size: 12px; margin-top: 5px; }
        .timeline { background: white; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); overflow: hidden; }
        .timeline-header { background: #f8f9fa; padding: 15px 20px; border-bottom: 1px solid #eee; font-weight: bold; }
        .timeline-item { padding: 15px 20px; border-bottom: 1px solid #eee; display: flex; gap: 15px; }
        .timeline-item:last-child { border-bottom: none; }
        .timeline-item:hover { background: #f8f9fa; }
        .time { color: #667eea; font-weight: bold; min-width: 150px; }
        .subject { font-weight: bold; color: #333; }
        .action { color: #666; flex: 1; }
        .result { padding: 2px 8px; border-radius: 4px; font-size: 12px; }
        .result.success { background: #d4edda; color: #155724; }
        .result.failure { background: #f8d7da; color: #721c24; }
        .system { color: #999; font-size: 12px; }
        .filters { background: #fff3cd; padding: 10px 20px; border-radius: 8px; margin-bottom: 20px; font-size: 14px; }
        @media print { body { background: white; } .stat-card { box-shadow: none; border: 1px solid #ddd; } }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>{{ title }}</h1>
            <div class="meta">
                <span>时间范围: {{ time_range }}</span> |
                <span>总条目数: {{ total_count }}</span>
            </div>
        </div>

        {% if filters_applied and (filters_applied.user or filters_applied.system or filters_applied.operation) %}
        <div class="filters">
            <strong>当前过滤条件:</strong>
            {% if filters_applied.user %} 用户: {{ filters_applied.user|join(', ') }}; {% endif %}
            {% if filters_applied.system %} 系统: {{ filters_applied.system|join(', ') }}; {% endif %}
            {% if filters_applied.operation %} 操作: {{ filters_applied.operation|join(', ') }}; {% endif %}
        </div>
        {% endif %}

        <div class="stats">
            <div class="stat-card">
                <div class="value">{{ summary.total }}</div>
                <div class="label">总日志条数</div>
            </div>
            <div class="stat-card">
                <div class="value">{{ summary.success_count }}</div>
                <div class="label">成功操作</div>
            </div>
            <div class="stat-card">
                <div class="value">{{ summary.failure_count }}</div>
                <div class="label">失败操作</div>
            </div>
            <div class="stat-card">
                <div class="value">{{ summary.by_system|length }}</div>
                <div class="label">涉及系统数</div>
            </div>
        </div>

        <div class="timeline">
            <div class="timeline-header">
                时间线 ({{ entries|length }} 条记录)
            </div>
            {% for entry in entries %}
            <div class="timeline-item">
                <div class="time">{{ entry.time_str }}</div>
                <div class="content">
                    <div class="subject">{{ entry.subject }}</div>
                    <div class="action">{{ entry.action }}</div>
                    <div class="system">{{ entry.system }}</div>
                </div>
                <div class="result {{ 'success' if '成功' in entry.result else 'failure' }}">{{ entry.result }}</div>
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
        '''
        return Template(template_str)