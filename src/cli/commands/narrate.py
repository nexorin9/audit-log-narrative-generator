"""
CLI 叙事命令
支持交互式查看日志叙事
"""
import click
from datetime import datetime
from pathlib import Path

from ...parsers.parser_factory import ParserFactory
from ...narrative.narrative_generator import NarrativeGenerator
from ...narrative.narrative_filter import NarrativeFilter
from ...extractors.timeline_builder import TimelineBuilder


@click.command(name='narrate')
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径（CSV 或 JSON）')
@click.option('--user', '-u', help='按用户ID筛选')
@click.option('--system', '-s', help='按系统筛选')
@click.option('--start', help='起始时间 (YYYY-MM-DD HH:MM:SS)')
@click.option('--end', help='结束时间 (YYYY-MM-DD HH:MM:SS)')
@click.option('--operation', '-op', help='按操作类型筛选')
@click.option('--limit', '-l', default=50, help='显示条数限制')
def narrate(input_file, user, system, start, end, operation, limit):
    """生成日志叙事报告"""
    try:
        # 解析日志
        factory = ParserFactory()
        entries = factory.parse(input_file)

        # 构建时间线
        timeline = TimelineBuilder().build(entries)

        # 应用过滤
        filter_obj = NarrativeFilter()
        start_dt = datetime.strptime(start, '%Y-%m-%d %H:%M:%S') if start else None
        end_dt = datetime.strptime(end, '%Y-%m-%d %H:%M:%S') if end else None

        filtered_entries = filter_obj.apply_all(
            entries,
            user_ids=[user] if user else None,
            systems=[system] if system else None,
            start=start_dt,
            end=end_dt,
            operations=[operation] if operation else None
        )

        # 生成叙事
        generator = NarrativeGenerator()
        report = generator.generate_report(filtered_entries, title="审计日志叙事报告")

        # 显示结果
        click.echo(f"\n{'='*60}")
        click.echo(f"  审计日志叙事报告")
        click.echo(f"{'='*60}")
        click.echo(f"时间范围: {report.time_range}")
        click.echo(f"总条目数: {report.total_count}")
        click.echo(f"{'-'*60}")

        for i, entry in enumerate(report.entries[:limit]):
            click.echo(f"\n[{i+1}] {entry.time_str}")
            click.echo(f"   主体: {entry.subject}")
            click.echo(f"   操作: {entry.action}")
            click.echo(f"   结果: {entry.result}")
            click.echo(f"   系统: {entry.system}")

        if report.total_count > limit:
            click.echo(f"\n... 还有 {report.total_count - limit} 条记录未显示")

        click.echo(f"\n{'-'*60}")
        click.echo(f"统计摘要:")
        click.echo(f"  总计: {report.summary.get('total', 0)}")
        click.echo(f"  成功: {report.summary.get('success_count', 0)}")
        click.echo(f"  失败: {report.summary.get('failure_count', 0)}")

    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)
        raise