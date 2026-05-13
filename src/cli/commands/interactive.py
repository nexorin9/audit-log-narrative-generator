"""
CLI 交互式界面命令
使用 Rich 库实现富文本交互界面
"""
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

from ...parsers.parser_factory import ParserFactory
from ...narrative.narrative_generator import NarrativeGenerator
from ...extractors.timeline_builder import TimelineBuilder


console = Console()


@click.command(name='interactive')
@click.option('--input', '-i', 'input_file', required=True, help='输入日志文件路径')
def interactive(input_file):
    """启动交互式查看界面"""
    try:
        # 解析日志
        factory = ParserFactory()
        entries = factory.parse(input_file)

        # 构建时间线
        timeline = TimelineBuilder().build(entries)

        # 生成叙事
        generator = NarrativeGenerator()
        report = generator.generate_report(entries, title="审计日志交互式查看")

        # 显示主面板
        console.print(Panel.fit(
            f"[bold cyan]审计日志流转追踪系统[/bold cyan]\n\n"
            f"文件: {input_file}\n"
            f"总条目数: {report.total_count}\n"
            f"时间范围: {report.time_range}",
            title="欢迎"
        ))

        # 显示统计表
        stats_table = Table(title="统计概览")
        stats_table.add_column("指标", style="cyan")
        stats_table.add_column("数值", style="magenta")
        stats_table.add_row("总日志条数", str(report.summary.get('total', 0)))
        stats_table.add_row("成功操作", str(report.summary.get('success_count', 0)))
        stats_table.add_row("失败操作", str(report.summary.get('failure_count', 0)))
        stats_table.add_row("涉及系统数", str(len(report.summary.get('by_system', {}))))

        console.print(stats_table)

        # 显示系统分布
        system_table = Table(title="系统分布")
        system_table.add_column("系统", style="cyan")
        system_table.add_column("条数", style="yellow")
        by_system = report.summary.get('by_system', {})
        for sys, count in sorted(by_system.items(), key=lambda x: x[1], reverse=True)[:10]:
            system_table.add_row(sys, str(count))
        console.print(system_table)

        # 显示操作类型分布
        op_table = Table(title="操作类型分布 (TOP 10)")
        op_table.add_column("操作", style="cyan")
        op_table.add_column("条数", style="yellow")
        by_op = report.summary.get('by_operation', {})
        for op, count in sorted(by_op.items(), key=lambda x: x[1], reverse=True)[:10]:
            op_table.add_row(op, str(count))
        console.print(op_table)

        # 显示时间线
        console.print("\n[bold]最近日志时间线:[/bold]")
        timeline_tree = Tree("[cyan]时间线[/cyan]")
        for entry in report.entries[:20]:
            timeline_tree.add(f"[yellow]{entry.time_str}[/yellow] - {entry.subject}: {entry.action}")
        console.print(timeline_tree)

        console.print("\n[dim]提示: 使用 narrate, stats, export 命令进行更多操作[/dim]")

    except Exception as e:
        console.print(f"[red]错误: {str(e)}[/red]")
        raise