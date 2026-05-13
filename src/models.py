"""
审计日志数据模型
定义 AuditLogEntry 和 NarrativeEntry 等数据结构
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any, List


@dataclass
class AuditLogEntry:
    """审计日志条目"""
    timestamp: datetime
    user_id: str
    user_name: str
    department: str
    system: str
    operation: str
    resource_type: str
    resource_id: str
    ip_address: str
    result: str

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'user_id': self.user_id,
            'user_name': self.user_name,
            'department': self.department,
            'system': self.system,
            'operation': self.operation,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'ip_address': self.ip_address,
            'result': self.result
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditLogEntry':
        """从字典创建"""
        timestamp = data.get('timestamp')
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        return cls(
            timestamp=timestamp,
            user_id=data.get('user_id', ''),
            user_name=data.get('user_name', ''),
            department=data.get('department', ''),
            system=data.get('system', ''),
            operation=data.get('operation', ''),
            resource_type=data.get('resource_type', ''),
            resource_id=data.get('resource_id', ''),
            ip_address=data.get('ip_address', ''),
            result=data.get('result', '')
        )


@dataclass
class NarrativeEntry:
    """叙事条目 - 自然语言描述的日志事件"""
    time_str: str          # 格式化的时间字符串
    subject: str            # 主体（谁）
    action: str             # 操作（做了什么）
    object: str              # 客体（对什么）
    result: str             # 结果
    system: str             # 来源系统
    details: Dict[str, Any] = field(default_factory=dict)  # 额外详情

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'time': self.time_str,
            'subject': self.subject,
            'action': self.action,
            'object': self.object,
            'result': self.result,
            'system': self.system,
            'details': self.details
        }


@dataclass
class NarrativeReport:
    """叙事报告"""
    title: str
    time_range: str
    total_count: int
    entries: List[NarrativeEntry]
    summary: Dict[str, Any]
    filters_applied: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'title': self.title,
            'time_range': self.time_range,
            'total_count': self.total_count,
            'entries': [e.to_dict() for e in self.entries],
            'summary': self.summary,
            'filters_applied': self.filters_applied
        }


@dataclass
class Config:
    """配置类"""
    # 日志格式配置
    timestamp_formats: List[str] = field(default_factory=lambda: [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%d %H:%M:%S.%f',
        '%Y/%m/%d %H:%M:%S',
        '%Y/%m/%d %H:%M:%S.%f',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%S.%fZ'
    ])

    # CSV 列名映射
    csv_column_mapping: Dict[str, str] = field(default_factory=lambda: {
        'timestamp': 'timestamp',
        'user_id': 'user_id',
        'user_name': 'user_name',
        'department': 'department',
        'system': 'system',
        'operation': 'operation',
        'resource_type': 'resource_type',
        'resource_id': 'resource_id',
        'ip_address': 'ip_address',
        'result': 'result'
    })

    # 叙事模板配置
    narrative_templates: Dict[str, str] = field(default_factory=lambda: {
        'login': '{time} {user_name}（{department}）从 {ip_address} 登录了 {system}',
        'query': '{time} {user_name}（{department}）在 {system} 中查询了 {resource_type} {resource_id}',
        'create': '{time} {user_name}（{department}）在 {system} 中创建了 {resource_type} {resource_id}',
        'update': '{time} {user_name}（{department}）在 {system} 中修改了 {resource_type} {resource_id}',
        'delete': '{time} {user_name}（{department}）在 {system} 中删除了 {resource_type} {resource_id}',
        'export': '{time} {user_name}（{department}）从 {system} 导出了 {resource_type} {resource_id}',
        'default': '{time} {user_name}（{department}）在 {system} 中对 {resource_type} {resource_id} 进行了 {operation}'
    })

    # 系统中文名称映射
    system_names: Dict[str, str] = field(default_factory=lambda: {
        'HIS': '医院信息系统',
        'EMR': '电子病历系统',
        'LIS': '检验信息系统',
        'PACS': '影像归档与通信系统',
        'RIS': '放射信息系统',
        'PASS': '合理用药系统',
        'NIS': '护理信息系统',
        'ORIS': '手术室信息系统'
    })

    def get_system_name(self, system_code: str) -> str:
        """获取系统中文名称"""
        return self.system_names.get(system_code.upper(), system_code)

    def get_template(self, operation: str) -> str:
        """获取操作对应的叙事模板"""
        op_lower = operation.lower()
        for key in self.narrative_templates:
            if key in op_lower:
                return self.narrative_templates[key]
        return self.narrative_templates['default']