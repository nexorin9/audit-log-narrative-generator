"""
配置管理模块
"""
import yaml
from typing import Optional, Dict, Any
from pathlib import Path


class Settings:
    """配置管理类"""

    DEFAULT_CONFIG = {
        'log_format': {
            'timestamp_formats': [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M:%S.%f',
                '%Y/%m/%d %H:%M:%S'
            ],
            'csv_encoding': 'utf-8'
        },
        'narrative': {
            'default_language': 'zh_CN',
            'max_entries_display': 50
        },
        'output': {
            'default_format': 'text',
            'html_template': 'templates/report.html'
        }
    }

    def __init__(self):
        self._config = self.DEFAULT_CONFIG.copy()

    def load(self, config_path: str) -> bool:
        """加载配置文件"""
        try:
            path = Path(config_path)
            if not path.exists():
                return False

            with open(path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)

            if data:
                self._config.update(data)
            return True
        except Exception:
            return False

    def save(self, config_path: str) -> bool:
        """保存配置文件"""
        try:
            path = Path(config_path)
            with open(path, 'w', encoding='utf-8') as f:
                yaml.dump(self._config, f, allow_unicode=True)
            return True
        except Exception:
            return False

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any) -> None:
        """设置配置值"""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return self._config.copy()

    @classmethod
    def from_file(cls, config_path: str) -> 'Settings':
        """从文件创建配置"""
        settings = cls()
        settings.load(config_path)
        return settings