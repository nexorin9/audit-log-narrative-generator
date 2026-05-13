#!/usr/bin/env python3
"""
日志流转审计追踪系统 - 入口脚本
将医院HIS/EMR/LIS/PACS等系统审计日志翻译成自然语言叙事报告
"""
import sys
from pathlib import Path

# 添加 src 目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.cli.main import cli


if __name__ == '__main__':
    cli()