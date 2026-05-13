"""
JSON 格式审计日志解析器
"""
import json
from datetime import datetime
from typing import List, Optional, Union

from ..models import AuditLogEntry, Config


class JSONParser:
    """JSON 格式审计日志解析器"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()

    def parse_file(self, file_path: str, encoding: str = 'utf-8') -> List[AuditLogEntry]:
        """解析 JSON 文件"""
        with open(file_path, 'r', encoding=encoding) as f:
            content = f.read()
        return self.parse_string(content)

    def parse_string(self, json_content: str) -> List[AuditLogEntry]:
        """解析 JSON 字符串"""
        entries = []

        # 尝试解析为 JSON Lines（每行一个对象）
        lines = json_content.strip().split('\n')
        if len(lines) > 1:
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    entry = self._parse_object(obj)
                    if entry:
                        entries.append(entry)
                except json.JSONDecodeError:
                    continue

        # 尝试解析为标准 JSON 数组
        try:
            data = json.loads(json_content)
            if isinstance(data, list):
                for obj in data:
                    entry = self._parse_object(obj)
                    if entry:
                        entries.append(entry)
            elif isinstance(data, dict):
                entry = self._parse_object(data)
                if entry:
                    entries.append(entry)
        except json.JSONDecodeError:
            pass

        return entries

    def _parse_object(self, obj: dict) -> Optional[AuditLogEntry]:
        """解析单个 JSON 对象"""
        # 提取时间戳
        timestamp_str = obj.get('timestamp', obj.get('时间', obj.get('Timestamp', '')))
        timestamp = self._parse_timestamp(timestamp_str)
        if not timestamp:
            return None

        return AuditLogEntry(
            timestamp=timestamp,
            user_id=obj.get('user_id', obj.get('用户ID', obj.get('UserID', ''))),
            user_name=obj.get('user_name', obj.get('用户名', obj.get('UserName', ''))),
            department=obj.get('department', obj.get('科室', obj.get('Department', ''))),
            system=obj.get('system', obj.get('系统', obj.get('System', ''))),
            operation=obj.get('operation', obj.get('操作', obj.get('Operation', ''))),
            resource_type=obj.get('resource_type', obj.get('资源类型', obj.get('ResourceType', ''))),
            resource_id=obj.get('resource_id', obj.get('资源ID', obj.get('ResourceID', ''))),
            ip_address=obj.get('ip_address', obj.get('IP地址', obj.get('IPAddress', ''))),
            result=obj.get('result', obj.get('结果', obj.get('Result', '成功')))
        )

    def _parse_timestamp(self, timestamp_str: str) -> Optional[datetime]:
        """解析时间戳字符串"""
        if not timestamp_str:
            return None

        timestamp_str = timestamp_str.strip()

        for fmt in self.config.timestamp_formats:
            try:
                return datetime.strptime(timestamp_str, fmt)
            except ValueError:
                continue

        # 尝试 ISO 格式
        try:
            return datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
        except ValueError:
            pass

        return None