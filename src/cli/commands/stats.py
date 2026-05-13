"""
CLI 统计命令
显示日志概要统计
"""
import click
from collections import Counter

from ...parsers.parser_factory import ParserFactory


@click.command(name='stats')
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径')
def stats(input_file):
    """显示日志统计信息"""
    try:
        factory = ParserFactory()
        entries = factory.parse(input_file)

        click.echo(f"\n{'='*50}")
        click.echo(f"  日志统计概览")
        click.echo(f"{'='*50}")
        click.echo(f"总日志条数: {len(entries)}")

        # 按系统统计
        systems = Counter(e.system for e in entries if e.system)
        click.echo(f"\n按系统分布:")
        if systems:
            for sys, count in systems.most_common():
                pct = count * 100 / len(entries)
                click.echo(f"  {sys}: {count} ({pct:.1f}%)")
        else:
            click.echo("  无数据")

        # 按操作类型统计
        operations = Counter(e.operation for e in entries if e.operation)
        click.echo(f"\n按操作类型分布 (TOP 10):")
        if operations:
            for op, count in operations.most_common(10):
                pct = count * 100 / len(entries)
                click.echo(f"  {op}: {count} ({pct:.1f}%)")
        else:
            click.echo("  无数据")

        # 按用户统计（TOP 10）
        users = Counter(e.user_id for e in entries if e.user_id)
        click.echo(f"\n按用户分布 (TOP 10):")
        if users:
            for user, count in users.most_common(10):
                pct = count * 100 / len(entries)
                click.echo(f"  {user}: {count} ({pct:.1f}%)")
        else:
            click.echo("  无数据")

        # 按结果统计
        results = Counter(e.result for e in entries if e.result)
        click.echo(f"\n按结果统计:")
        if results:
            for result, count in results.most_common():
                pct = count * 100 / len(entries)
                click.echo(f"  {result}: {count} ({pct:.1f}%)")
        else:
            click.echo("  无数据")

        # 时间分布（每小时）
        from collections import defaultdict
        time_dist = defaultdict(int)
        for e in entries:
            if e.timestamp:
                hour_key = e.timestamp.strftime('%Y-%m-%d %H:00')
                time_dist[hour_key] += 1

        if time_dist:
            click.echo(f"\n时间分布 (每小时):")
            for hour, count in sorted(time_dist.items())[:12]:  # 只显示前12小时
                click.echo(f"  {hour}: {'#' * min(count, 20)} {count}")

    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)
        raise