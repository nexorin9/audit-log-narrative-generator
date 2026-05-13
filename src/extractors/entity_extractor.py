"""
实体提取器
从审计日志中提取用户、系统、操作、资源等关键实体
"""
from typing import Dict, List, Optional, Set
from collections import defaultdict

from ..models import AuditLogEntry


class EntityExtractor:
    """实体提取器"""

    def __init__(self):
        self._user_cache = {}
        self._system_cache = {}
        self._operation_cache = {}

    def extract_user(self, entry: AuditLogEntry) -> Dict[str, str]:
        """提取用户信息"""
        return {
            'id': entry.user_id,
            'name': entry.user_name,
            'department': entry.department,
            'ip_address': entry.ip_address
        }

    def extract_system(self, entry: AuditLogEntry) -> Dict[str, str]:
        """提取系统信息"""
        return {
            'code': entry.system,
            'type': self._infer_system_type(entry.system)
        }

    def extract_operation(self, entry: AuditLogEntry) -> Dict[str, str]:
        """提取操作信息"""
        op_normalized = entry.operation.lower().strip()
        return {
            'raw': entry.operation,
            'normalized': op_normalized,
            'category': self._categorize_operation(op_normalized),
            'is_critical': self._is_critical_operation(op_normalized)
        }

    def extract_resource(self, entry: AuditLogEntry) -> Dict[str, str]:
        """提取资源信息"""
        return {
            'type': entry.resource_type,
            'id': entry.resource_id,
            'result': entry.result
        }

    def extract_all(self, entries: List[AuditLogEntry]) -> Dict[str, any]:
        """从日志列表中提取所有实体"""
        users = set()
        systems = set()
        operations = set()
        resources = set()

        for entry in entries:
            users.add((entry.user_id, entry.user_name, entry.department))
            systems.add(entry.system)
            operations.add(entry.operation)
            resources.add((entry.resource_type, entry.resource_id))

        return {
            'users': [{'id': u[0], 'name': u[1], 'department': u[2]} for u in users],
            'systems': list(systems),
            'operations': list(operations),
            'resources': [{'type': r[0], 'id': r[1]} for r in resources]
        }

    def _infer_system_type(self, system_code: str) -> str:
        """推断系统类型"""
        code_upper = system_code.upper()
        if code_upper in ['HIS', 'EMR', 'CIS']:
            return '临床业务系统'
        elif code_upper in ['LIS', 'PACS', 'RIS']:
            return '医技系统'
        elif code_upper in ['PASS', 'CDSS']:
            return '临床决策支持'
        elif code_upper in ['NIS', 'ORIS']:
            return '护理/手术系统'
        elif code_upper in ['HRP', 'FICO']:
            return '运营管理系统'
        else:
            return '其他系统'

    def _categorize_operation(self, operation: str) -> str:
        """分类操作类型"""
        if any(k in operation for k in ['login', '登录', 'logout', '登出']):
            return '认证类'
        elif any(k in operation for k in ['query', '查询', 'search', '检索']):
            return '查询类'
        elif any(k in operation for k in ['create', '新建', '添加', 'insert']):
            return '创建类'
        elif any(k in operation for k in ['update', '修改', '编辑', 'change']):
            return '修改类'
        elif any(k in operation for k in ['delete', '删除', 'remove']):
            return '删除类'
        elif any(k in operation for k in ['export', '导出', 'download', '下载']):
            return '导出类'
        elif any(k in operation for k in ['print', '打印']):
            return '打印类'
        elif any(k in operation for k in ['approve', '审批', '审核']):
            return '审批类'
        else:
            return '其他类'

    def _is_critical_operation(self, operation: str) -> bool:
        """判断是否为关键操作"""
        critical_keywords = [
            'delete', '删除', 'drop',
            'export', '导出', 'download', '下载',
            'login', '登录', 'logout', '登出',
            'approve', '审批', '审核',
            'reset', '重置', '取消',
            'admin', '管理员'
        ]
        return any(k in operation.lower() for k in critical_keywords)