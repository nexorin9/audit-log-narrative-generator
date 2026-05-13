"""
时间线构建器
将日志条目按时间排序并构建时间线
"""
from datetime import datetime
from typing import Dict, List, Optional, Iterator, Tuple
from collections import defaultdict

from ..models import AuditLogEntry


class TimelineBuilder:
    """时间线构建器"""

    def __init__(self):
        self._entries = []
        self._user_index = defaultdict(list)
        self._system_index = defaultdict(list)
        self._time_index = defaultdict(list)

    def build(self, entries: List[AuditLogEntry]) -> 'TimelineBuilder':
        """构建时间线"""
        # 按时间戳排序
        sorted_entries = sorted(entries, key=lambda e: e.timestamp or datetime.min)

        self._entries = sorted_entries

        # 构建索引
        for idx, entry in enumerate(sorted_entries):
            if entry.user_id:
                self._user_index[entry.user_id].append(idx)
            if entry.system:
                self._system_index[entry.system].append(idx)
            if entry.timestamp:
                hour_key = entry.timestamp.strftime('%Y-%m-%d %H')
                self._time_index[hour_key].append(idx)

        return self

    def group_by_user(self) -> Dict[str, List[AuditLogEntry]]:
        """按用户分组"""
        result = defaultdict(list)
        for entry in self._entries:
            if entry.user_id:
                result[entry.user_id].append(entry)
        return dict(result)

    def group_by_system(self) -> Dict[str, List[AuditLogEntry]]:
        """按系统分组"""
        result = defaultdict(list)
        for entry in self._entries:
            if entry.system:
                result[entry.system].append(entry)
        return dict(result)

    def group_by_hour(self) -> Dict[str, List[AuditLogEntry]]:
        """按时段分组"""
        result = defaultdict(list)
        for entry in self._entries:
            if entry.timestamp:
                hour_key = entry.timestamp.strftime('%Y-%m-%d %H:00')
                result[hour_key].append(entry)
        return dict(result)

    def get_entries(self) -> List[AuditLogEntry]:
        """获取所有条目"""
        return self._entries

    def get_user_entries(self, user_id: str) -> List[AuditLogEntry]:
        """获取指定用户的条目"""
        indices = self._user_index.get(user_id, [])
        return [self._entries[i] for i in indices if i < len(self._entries)]

    def get_system_entries(self, system: str) -> List[AuditLogEntry]:
        """获取指定系统的条目"""
        indices = self._system_index.get(system, [])
        return [self._entries[i] for i in indices if i < len(self._entries)]

    def get_time_range(self) -> Tuple[Optional[datetime], Optional[datetime]]:
        """获取时间范围"""
        if not self._entries:
            return None, None

        timestamps = [e.timestamp for e in self._entries if e.timestamp]
        if not timestamps:
            return None, None

        return min(timestamps), max(timestamps)

    def iter_dedup(self, time_threshold_seconds: int = 60) -> Iterator[List[AuditLogEntry]]:
        """去重迭代器 - 合并时间相近的相同操作"""
        if not self._entries:
            return

        current_group = [self._entries[0]]

        for i in range(1, len(self._entries)):
            entry = self._entries[i]
            last_entry = current_group[-1]

            # 检查是否应该合并
            if self._should_merge(last_entry, entry, time_threshold_seconds):
                current_group.append(entry)
            else:
                yield current_group
                current_group = [entry]

        if current_group:
            yield current_group

    def _should_merge(self, e1: AuditLogEntry, e2: AuditLogEntry, threshold: int) -> bool:
        """判断两条日志是否应该合并"""
        # 时间相近
        if e1.timestamp and e2.timestamp:
            diff = abs((e2.timestamp - e1.timestamp).total_seconds())
            if diff > threshold:
                return False

        # 操作相同
        if e1.operation != e2.operation:
            return False

        # 用户相同
        if e1.user_id != e2.user_id:
            return False

        # 系统相同
        if e1.system != e2.system:
            return False

        return True