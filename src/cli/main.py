"""
CLI 主命令入口
"""
import click
from pathlib import Path

from ..parsers.parser_factory import ParserFactory
from ..narrative.narrative_generator import NarrativeGenerator
from ..narrative.narrative_filter import NarrativeFilter
from ..models import Config


def register_commands(cli_group):
    """注册子命令"""
    from .commands.interactive import interactive as interactive_cmd
    from .commands.narrate import narrate as narrate_cmd
    from .commands.stats import stats as stats_cmd

    cli_group.add_command(narrate_cmd)
    cli_group.add_command(stats_cmd)
    cli_group.add_command(interactive_cmd)


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """日志流转审计追踪系统 - 将审计日志翻译为自然语言叙事报告"""
    pass


register_commands(cli)


@cli.command()
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径（CSV 或 JSON）')
@click.option('--format', '-f', 'format_type', type=click.Choice(['csv', 'json', 'auto']), default='auto', help='日志格式')
@click.option('--output', '-o', 'output_file', help='输出文件路径（默认为标准输出）')
@click.option('--user', '-u', multiple=True, help='按用户ID过滤')
@click.option('--system', '-s', multiple=True, help='按系统过滤')
@click.option('--operation', '-op', multiple=True, help='按操作类型过滤')
@click.option('--success-only', is_flag=True, help='仅显示成功的操作')
def narrate(input_file, format_type, output_file, user, system, operation, success_only):
    """生成日志叙事报告"""
    try:
        # 解析日志
        factory = ParserFactory()
        entries = factory.parse(input_file)

        # 应用过滤
        filter_obj = NarrativeFilter()
        filtered_entries = filter_obj.apply_all(
            entries,
            user_ids=list(user) if user else None,
            systems=list(system) if system else None,
            operations=list(operation) if operation else None,
            success_only=success_only if success_only else None
        )

        # 生成叙事
        generator = NarrativeGenerator()
        report = generator.generate_report(
            filtered_entries,
            title="审计日志叙事报告",
            filters_applied={
                'user': list(user) if user else None,
                'system': list(system) if system else None,
                'operation': list(operation) if operation else None,
                'success_only': success_only
            }
        )

        # 输出
        output = format_report(report)
        if output_file:
            Path(output_file).write_text(output, encoding='utf-8')
            click.echo(f"报告已保存到: {output_file}")
        else:
            click.echo(output)

    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)
        raise


@cli.command()
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径（CSV 或 JSON）')
def stats(input_file):
    """显示日志统计信息"""
    try:
        factory = ParserFactory()
        entries = factory.parse(input_file)

        # 基本统计
        click.echo(f"总日志条数: {len(entries)}")

        # 按系统统计
        from collections import Counter
        systems = Counter(e.system for e in entries if e.system)
        click.echo("\n按系统分布:")
        for sys, count in systems.most_common():
            click.echo(f"  {sys}: {count}")

        # 按操作类型统计
        operations = Counter(e.operation for e in entries if e.operation)
        click.echo("\n按操作类型分布:")
        for op, count in operations.most_common(10):
            click.echo(f"  {op}: {count}")

        # 按用户统计（TOP 10）
        users = Counter(e.user_id for e in entries if e.user_id)
        click.echo("\n按用户分布 (TOP 10):")
        for user, count in users.most_common(10):
            click.echo(f"  {user}: {count}")

    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)


@cli.command()
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径')
@click.option('--output', '-o', 'output_file', required=True, help='输出 HTML 文件路径')
@click.option('--title', '-t', default='审计日志报告', help='报告标题')
def export(input_file, output_file, title):
    """导出 HTML 报告"""
    try:
        from ..reporters.html_reporter import HTMLReporter

        factory = ParserFactory()
        entries = factory.parse(input_file)

        generator = NarrativeGenerator()
        report = generator.generate_report(entries, title=title)

        reporter = HTMLReporter()
        html_content = reporter.generate(report)

        Path(output_file).write_text(html_content, encoding='utf-8')
        click.echo(f"HTML 报告已保存到: {output_file}")

    except Exception as e:
        click.echo(f"错误: {str(e)}", err=True)


def format_report(report):
    """格式化报告为文本"""
    lines = []
    lines.append("=" * 60)
    lines.append(f"  {report.title}")
    lines.append("=" * 60)
    lines.append(f"时间范围: {report.time_range}")
    lines.append(f"总条目数: {report.total_count}")
    lines.append("-" * 60)

    for entry in report.entries[:50]:  # 限制显示前50条
        lines.append(f"\n[{entry.time_str}] {entry.subject}")
        lines.append(f"  操作: {entry.action}")
        lines.append(f"  结果: {entry.result}")
        lines.append(f"  系统: {entry.system}")

    if report.total_count > 50:
        lines.append(f"\n... 还有 {report.total_count - 50} 条记录未显示")

    lines.append("-" * 60)
    lines.append("统计摘要:")
    summary = report.summary
    lines.append(f"  总计: {summary.get('total', 0)}")
    lines.append(f"  成功: {summary.get('success_count', 0)}")
    lines.append(f"  失败: {summary.get('failure_count', 0)}")

    return "\n".join(lines)


if __name__ == '__main__':
    cli()