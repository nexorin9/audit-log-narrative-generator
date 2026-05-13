"""
叙事过滤器
支持按用户、系统、时间范围、操作类型过滤日志
"""
from typing import List, Optional, Callable
from datetime import datetime

from ..models import AuditLogEntry, NarrativeEntry


class NarrativeFilter:
    """叙事过滤器"""

    def __init__(self):
        self._filters = []

    def filter_by_user(self, entries: List[AuditLogEntry], user_ids: List[str]) -> List[AuditLogEntry]:
        """按用户过滤"""
        if not user_ids:
            return entries
        return [e for e in entries if e.user_id in user_ids]

    def filter_by_system(self, entries: List[AuditLogEntry], systems: List[str]) -> List[AuditLogEntry]:
        """按系统过滤"""
        if not systems:
            return entries
        return [e for e in entries if e.system in systems]

    def filter_by_timerange(
        self,
        entries: List[AuditLogEntry],
        start: Optional[datetime] = None,
        end: Optional[datetime] = None
    ) -> List[AuditLogEntry]:
        """按时区过滤"""
        result = entries
        if start:
            result = [e for e in result if e.timestamp and e.timestamp >= start]
        if end:
            result = [e for e in result if e.timestamp and e.timestamp <= end]
        return result

    def filter_by_operation(self, entries: List[AuditLogEntry], operations: List[str]) -> List[AuditLogEntry]:
        """按操作类型过滤"""
        if not operations:
            return entries
        return [e for e in entries if e.operation in operations]

    def filter_by_result(self, entries: List[AuditLogEntry], success_only: bool = True) -> List[AuditLogEntry]:
        """按结果过滤"""
        if success_only:
            return [e for e in entries if e.result and not any(k in e.result.lower() for k in ['fail', 'error', '失败', '错误'])]
        else:
            return [e for e in entries if e.result and any(k in e.result.lower() for k in ['fail', 'error', '失败', '错误'])]

    def apply_all(
        self,
        entries: List[AuditLogEntry],
        user_ids: Optional[List[str]] = None,
        systems: Optional[List[str]] = None,
        start: Optional[datetime] = None,
        end: Optional[datetime] = None,
        operations: Optional[List[str]] = None,
        success_only: Optional[bool] = None
    ) -> List[AuditLogEntry]:
        """应用所有过滤条件"""
        result = entries

        if user_ids:
            result = self.filter_by_user(result, user_ids)
        if systems:
            result = self.filter_by_system(result, systems)
        if start or end:
            result = self.filter_by_timerange(result, start, end)
        if operations:
            result = self.filter_by_operation(result, operations)
        if success_only is not None:
            result = self.filter_by_result(result, success_only)

        return result

    def add_custom_filter(self, func: Callable[[AuditLogEntry], bool]) -> None:
        """添加自定义过滤器"""
        self._filters.append(func)

    def clear_filters(self) -> None:
        """清除所有自定义过滤器"""
        self._filters = []