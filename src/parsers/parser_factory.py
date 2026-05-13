"""
解析器工厂
根据文件扩展名自动选择解析器
"""
from typing import List

from ..models import AuditLogEntry, Config
from .csv_parser import CSVParser
from .json_parser import JSONParser


class ParserFactory:
    """解析器工厂"""

    _parsers = {
        '.csv': CSVParser,
        '.json': JSONParser,
        '.jsonl': JSONParser,
    }

    def __init__(self, config: Config = None):
        self.config = config or Config()

    def get_parser(self, file_path: str):
        """根据文件扩展名获取解析器"""
        import os
        ext = os.path.splitext(file_path.lower())[1]

        parser_class = self._parsers.get(ext)
        if not parser_class:
            raise ValueError(f"Unsupported file format: {ext}")

        return parser_class(self.config)

    def parse(self, file_path: str) -> List[AuditLogEntry]:
        """解析文件"""
        parser = self.get_parser(file_path)
        return parser.parse_file(file_path)


def get_parser(file_path: str, config: Config = None) -> CSVParser | JSONParser:
    """获取解析器的便捷函数"""
    factory = ParserFactory(config)
    return factory.get_parser(file_path)