"""
叙事生成器
基于模板将审计日志转换为自然语言叙事
"""
from typing import List, Dict, Optional
from datetime import datetime

from ..models import AuditLogEntry, NarrativeEntry, NarrativeReport, Config
from .template_manager import TemplateManager


class NarrativeGenerator:
    """叙事生成器"""

    def __init__(self, config: Optional[Config] = None):
        self.config = config or Config()
        self.template_manager = TemplateManager(self.config)

    def generate(self, entry: AuditLogEntry) -> NarrativeEntry:
        """生成单条叙事"""
        time_str = self._format_time(entry.timestamp)
        template = self.template_manager.get_template(entry.operation)

        context = {
            'time': time_str,
            'user_name': entry.user_name or entry.user_id or '未知用户',
            'department': entry.department or '未知科室',
            'system': self.config.get_system_name(entry.system) if entry.system else '未知系统',
            'operation': entry.operation or '进行了某操作',
            'resource_type': entry.resource_type or '某资源',
            'resource_id': entry.resource_id or '',
            'ip_address': entry.ip_address or '未知地址'
        }

        action = self.template_manager.render(entry.operation, context)

        result = self._format_result(entry.result)

        return NarrativeEntry(
            time_str=time_str,
            subject=f"{entry.user_name or entry.user_id}({entry.department or '未知科室'})",
            action=action,
            object=f"{entry.resource_type or '某资源'} {entry.resource_id or ''}".strip(),
            result=result,
            system=self.config.get_system_name(entry.system) if entry.system else '未知系统',
            details={
                'user_id': entry.user_id,
                'ip_address': entry.ip_address,
                'operation_raw': entry.operation
            }
        )

    def generate_batch(self, entries: List[AuditLogEntry]) -> List[NarrativeEntry]:
        """批量生成叙事"""
        return [self.generate(entry) for entry in entries]

    def generate_report(
        self,
        entries: List[AuditLogEntry],
        title: str = "审计日志叙事报告",
        filters_applied: Optional[Dict] = None
    ) -> NarrativeReport:
        """生成完整报告"""
        narratives = self.generate_batch(entries)

        time_range = self._get_time_range(entries)
        summary = self._generate_summary(entries)

        return NarrativeReport(
            title=title,
            time_range=time_range,
            total_count=len(entries),
            entries=narratives,
            summary=summary,
            filters_applied=filters_applied or {}
        )

    def _format_time(self, timestamp: Optional[datetime]) -> str:
        """格式化时间"""
        if not timestamp:
            return '未知时间'
        return timestamp.strftime('%Y-%m-%d %H:%M:%S')

    def _format_result(self, result: str) -> str:
        """格式化结果"""
        if not result:
            return '成功'

        result_lower = result.lower()
        if 'success' in result_lower or '成功' in result:
            return '成功'
        elif 'fail' in result_lower or '失败' in result:
            return '失败'
        elif 'error' in result_lower or '错误' in result:
            return '出错'
        else:
            return result

    def _get_time_range(self, entries: List[AuditLogEntry]) -> str:
        """获取时间范围"""
        timestamps = [e.timestamp for e in entries if e.timestamp]
        if not timestamps:
            return '未知时间范围'

        start = min(timestamps)
        end = max(timestamps)

        return f"{start.strftime('%Y-%m-%d %H:%M')} ~ {end.strftime('%Y-%m-%d %H:%M')}"

    def _generate_summary(self, entries: List[AuditLogEntry]) -> Dict:
        """生成统计摘要"""
        summary = {
            'total': len(entries),
            'by_system': {},
            'by_user': {},
            'by_operation': {},
            'success_count': 0,
            'failure_count': 0
        }

        for entry in entries:
            # 按系统统计
            system = entry.system or '未知'
            summary['by_system'][system] = summary['by_system'].get(system, 0) + 1

            # 按用户统计
            user = entry.user_id or '未知'
            summary['by_user'][user] = summary['by_user'].get(user, 0) + 1

            # 按操作统计
            op = entry.operation or '未知'
            summary['by_operation'][op] = summary['by_operation'].get(op, 0) + 1

            # 结果统计
            if entry.result and ('fail' in entry.result.lower() or '失败' in entry.result):
                summary['failure_count'] += 1
            else:
                summary['success_count'] += 1

        return summary