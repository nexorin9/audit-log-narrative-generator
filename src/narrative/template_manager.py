"""
叙事模板管理器
管理和配置叙事生成模板
"""
import yaml
from typing import Dict, Optional, List
from pathlib import Path

from ..models import Config


class TemplateManager:
    """叙事模板管理器"""

    DEFAULT_TEMPLATES = {
        'login': '{time} {user_name}（{department}）从 {ip_address} 登录了 {system}',
        'query': '{time} {user_name}（{department}）在 {system} 中查询了 {resource_type} {resource_id}',
        'create': '{time} {user_name}（{department}）在 {system} 中创建了 {resource_type} {resource_id}',
        'update': '{time} {user_name}（{department}）在 {system} 中修改了 {resource_type} {resource_id}',
        'delete': '{time} {user_name}（{department}）在 {system} 中删除了 {resource_type} {resource_id}',
        'export': '{time} {user_name}（{department}）从 {system} 导出了 {resource_type} {resource_id}',
        'print': '{time} {user_name}（{department}）在 {system} 中打印了 {resource_type} {resource_id}',
        'approve': '{time} {user_name}（{department}）在 {system} 中审批了 {resource_type} {resource_id}',
        'default': '{time} {user_name}（{department}）在 {system} 中对 {resource_type} {resource_id} 进行了 {operation}'
    }

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self._templates = self.DEFAULT_TEMPLATES.copy()

    def load_templates(self, template_path: str) -> bool:
        """从 YAML 文件加载模板配置"""
        try:
            path = Path(template_path)
            if not path.exists():
                return False

            with open(path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            if data and 'templates' in data:
                self._templates.update(data['templates'])
            return True
        except Exception:
            return False

    def get_template(self, operation: str) -> str:
        """获取指定操作的模板"""
        op_lower = operation.lower().strip()

        # 精确匹配
        if op_lower in self._templates:
            return self._templates[op_lower]

        # 关键词匹配
        for key, template in self._templates.items():
            if key != 'default' and key in op_lower:
                return template

        return self._templates['default']

    def render(self, operation: str, context: Dict[str, str]) -> str:
        """渲染模板"""
        template = self.get_template(operation)

        try:
            return template.format(**context)
        except KeyError as e:
            # 缺少变量时，使用默认值
            for key in context:
                if key not in template:
                    context[key] = f'[{key}]'
            try:
                return template.format(**context)
            except Exception:
                return template

    def add_template(self, name: str, template: str) -> None:
        """添加自定义模板"""
        self._templates[name] = template

    def list_templates(self) -> List[str]:
        """列出所有模板名称"""
        return list(self._templates.keys())

    def reset(self) -> None:
        """重置为默认模板"""
        self._templates = self.DEFAULT_TEMPLATES.copy()