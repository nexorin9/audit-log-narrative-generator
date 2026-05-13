"""
CSV 格式审计日志解析器
"""
import csv
import io
from datetime import datetime
from typing import List, Optional, Union

from ..models import AuditLogEntry, Config


class CSVParser:
    """CSV 格式审计日志解析器"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()

    def parse_file(self, file_path: str, encoding: str = 'utf-8') -> List[AuditLogEntry]:
        """解析 CSV 文件"""
        entries = []
        for encoding_try in [encoding, 'utf-8', 'gbk', 'gb2312']:
            try:
                with open(file_path, 'r', encoding=encoding_try) as f:
                    content = f.read()
                break
            except UnicodeDecodeError:
                continue

        return self.parse_string(content)

    def parse_string(self, csv_content: str) -> List[AuditLogEntry]:
        """解析 CSV 字符串"""
        entries = []
        lines = csv_content.strip().split('\n')

        if not lines:
            return entries

        # 检测是否有表头
        reader = csv.DictReader(io.StringIO(csv_content))
        fieldnames = reader.fieldnames or []

        for row in reader:
            try:
                entry = self._parse_row(row)
                if entry:
                    entries.append(entry)
            except Exception:
                continue

        return entries

    def _parse_row(self, row: dict) -> Optional[AuditLogEntry]:
        """解析单行数据"""
        # 提取时间戳
        timestamp_str = row.get('timestamp', row.get('时间', row.get('Timestamp', '')))
        timestamp = self._parse_timestamp(timestamp_str)
        if not timestamp:
            return None

        return AuditLogEntry(
            timestamp=timestamp,
            user_id=row.get('user_id', row.get('用户ID', row.get('UserID', ''))),
            user_name=row.get('user_name', row.get('用户名', row.get('UserName', ''))),
            department=row.get('department', row.get('科室', row.get('Department', ''))),
            system=row.get('system', row.get('系统', row.get('System', ''))),
            operation=row.get('operation', row.get('操作', row.get('Operation', ''))),
            resource_type=row.get('resource_type', row.get('资源类型', row.get('ResourceType', ''))),
            resource_id=row.get('resource_id', row.get('资源ID', row.get('ResourceID', ''))),
            ip_address=row.get('ip_address', row.get('IP地址', row.get('IPAddress', ''))),
            result=row.get('result', row.get('结果', row.get('Result', '成功')))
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