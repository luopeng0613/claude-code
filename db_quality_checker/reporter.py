#!/usr/bin/env python3
"""
报告生成器 - 生成多种格式的质量检查报告
"""

import json
from typing import List, Dict, Any
from datetime import datetime
from .rules import Issue, Severity


class Reporter:
    """报告生成器基类"""

    def __init__(self, issues: List[Issue], statistics: Dict[str, Any]):
        self.issues = issues
        self.statistics = statistics
        self.timestamp = datetime.now()

    def generate(self) -> str:
        """生成报告"""
        raise NotImplementedError


class ConsoleReporter(Reporter):
    """控制台输出报告器"""

    # ANSI 颜色代码
    COLORS = {
        'critical': '\033[91m',  # 红色
        'error': '\033[91m',     # 红色
        'warning': '\033[93m',   # 黄色
        'info': '\033[94m',      # 蓝色
        'reset': '\033[0m',      # 重置
        'bold': '\033[1m',       # 粗体
        'green': '\033[92m',     # 绿色
    }

    def generate(self) -> str:
        """生成控制台报告"""
        lines = []

        # 标题
        lines.append(self._section_header("数据库质量检查报告"))
        lines.append(f"检查时间: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # 统计信息
        lines.append(self._section_header("统计摘要"))
        lines.append(f"总问题数: {self.COLORS['bold']}{self.statistics['total']}{self.COLORS['reset']}")
        lines.append(f"影响表数: {self.statistics['affected_tables']}")
        lines.append("")

        # 按严重程度统计
        lines.append("按严重程度:")
        for severity, count in self.statistics['by_severity'].items():
            if count > 0:
                color = self.COLORS.get(severity, '')
                lines.append(f"  {color}● {severity.upper()}: {count}{self.COLORS['reset']}")
        lines.append("")

        # 按规则统计
        lines.append("按规则类型:")
        for rule_name, count in sorted(self.statistics['by_rule'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"  • {rule_name}: {count}")
        lines.append("")

        # 详细问题列表
        if self.issues:
            lines.append(self._section_header("详细问题列表"))

            # 按表分组
            issues_by_table = {}
            for issue in self.issues:
                if issue.table_name not in issues_by_table:
                    issues_by_table[issue.table_name] = []
                issues_by_table[issue.table_name].append(issue)

            for table_name, table_issues in sorted(issues_by_table.items()):
                lines.append(f"\n{self.COLORS['bold']}表: {table_name}{self.COLORS['reset']}")
                lines.append("-" * 80)

                for issue in table_issues:
                    color = self.COLORS.get(issue.severity.value, '')
                    severity_label = f"[{issue.severity.value.upper()}]"

                    column_info = f"字段: {issue.column_name}" if issue.column_name else "表级别"

                    lines.append(f"\n  {color}{severity_label}{self.COLORS['reset']} {column_info}")
                    lines.append(f"  问题: {issue.message}")
                    if issue.suggestion:
                        lines.append(f"  {self.COLORS['green']}建议: {issue.suggestion}{self.COLORS['reset']}")

        else:
            lines.append(f"{self.COLORS['green']}✓ 未发现质量问题！{self.COLORS['reset']}")

        lines.append("\n" + "=" * 80)

        return "\n".join(lines)

    def _section_header(self, title: str) -> str:
        """生成节标题"""
        return f"\n{self.COLORS['bold']}{'=' * 80}\n{title}\n{'=' * 80}{self.COLORS['reset']}"


class JSONReporter(Reporter):
    """JSON 格式报告器"""

    def generate(self) -> str:
        """生成 JSON 格式报告"""
        report = {
            'timestamp': self.timestamp.isoformat(),
            'statistics': self.statistics,
            'issues': [issue.to_dict() for issue in self.issues]
        }

        return json.dumps(report, indent=2, ensure_ascii=False)


class MarkdownReporter(Reporter):
    """Markdown 格式报告器"""

    def generate(self) -> str:
        """生成 Markdown 格式报告"""
        lines = []

        # 标题
        lines.append("# 数据库质量检查报告")
        lines.append(f"\n**检查时间:** {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}\n")

        # 统计信息
        lines.append("## 统计摘要\n")
        lines.append(f"- **总问题数:** {self.statistics['total']}")
        lines.append(f"- **影响表数:** {self.statistics['affected_tables']}\n")

        # 按严重程度统计
        lines.append("### 按严重程度\n")
        severity_icons = {
            'critical': '🔴',
            'error': '🔴',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        for severity, count in self.statistics['by_severity'].items():
            if count > 0:
                icon = severity_icons.get(severity, '•')
                lines.append(f"- {icon} **{severity.upper()}:** {count}")
        lines.append("")

        # 按规则统计
        lines.append("### 按规则类型\n")
        for rule_name, count in sorted(self.statistics['by_rule'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- **{rule_name}:** {count}")
        lines.append("")

        # 详细问题列表
        if self.issues:
            lines.append("## 详细问题列表\n")

            # 按表分组
            issues_by_table = {}
            for issue in self.issues:
                if issue.table_name not in issues_by_table:
                    issues_by_table[issue.table_name] = []
                issues_by_table[issue.table_name].append(issue)

            for table_name, table_issues in sorted(issues_by_table.items()):
                lines.append(f"### 表: `{table_name}`\n")

                for issue in table_issues:
                    severity_icon = severity_icons.get(issue.severity.value, '•')
                    column_info = f"**字段:** `{issue.column_name}`" if issue.column_name else "**表级别**"

                    lines.append(f"#### {severity_icon} {column_info}\n")
                    lines.append(f"- **严重程度:** {issue.severity.value.upper()}")
                    lines.append(f"- **问题:** {issue.message}")
                    if issue.suggestion:
                        lines.append(f"- **建议:** {issue.suggestion}")
                    lines.append("")

        else:
            lines.append("✅ **未发现质量问题！**\n")

        return "\n".join(lines)


class HTMLReporter(Reporter):
    """HTML 格式报告器"""

    def generate(self) -> str:
        """生成 HTML 格式报告"""
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>数据库质量检查报告</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 20px;
        }}
        .header h1 {{
            margin: 0;
            font-size: 28px;
        }}
        .timestamp {{
            font-size: 14px;
            opacity: 0.9;
            margin-top: 10px;
        }}
        .statistics {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .stat-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 15px;
        }}
        .stat-item {{
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        .stat-label {{
            font-size: 14px;
            color: #666;
            margin-bottom: 5px;
        }}
        .stat-value {{
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }}
        .severity-badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
            text-transform: uppercase;
            margin-right: 10px;
        }}
        .severity-critical {{ background-color: #dc3545; color: white; }}
        .severity-error {{ background-color: #dc3545; color: white; }}
        .severity-warning {{ background-color: #ffc107; color: #000; }}
        .severity-info {{ background-color: #17a2b8; color: white; }}
        .table-section {{
            background: white;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 15px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .table-name {{
            font-size: 20px;
            font-weight: bold;
            color: #333;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e0e0e0;
        }}
        .issue {{
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            margin-bottom: 10px;
            border-left: 4px solid #e0e0e0;
        }}
        .issue.critical, .issue.error {{
            border-left-color: #dc3545;
        }}
        .issue.warning {{
            border-left-color: #ffc107;
        }}
        .issue.info {{
            border-left-color: #17a2b8;
        }}
        .issue-header {{
            font-weight: bold;
            margin-bottom: 8px;
        }}
        .issue-message {{
            color: #555;
            margin-bottom: 8px;
        }}
        .issue-suggestion {{
            color: #28a745;
            font-style: italic;
            padding: 10px;
            background: #e7f7e7;
            border-radius: 5px;
            margin-top: 8px;
        }}
        .success-message {{
            background: #d4edda;
            color: #155724;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            font-size: 18px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 数据库质量检查报告</h1>
        <div class="timestamp">检查时间: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</div>
    </div>

    <div class="statistics">
        <h2>统计摘要</h2>
        <div class="stat-grid">
            <div class="stat-item">
                <div class="stat-label">总问题数</div>
                <div class="stat-value">{self.statistics['total']}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">影响表数</div>
                <div class="stat-value">{self.statistics['affected_tables']}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">严重/错误</div>
                <div class="stat-value">{self.statistics['by_severity']['critical'] + self.statistics['by_severity']['error']}</div>
            </div>
            <div class="stat-item">
                <div class="stat-label">警告</div>
                <div class="stat-value">{self.statistics['by_severity']['warning']}</div>
            </div>
        </div>
    </div>
"""

        # 详细问题列表
        if self.issues:
            # 按表分组
            issues_by_table = {}
            for issue in self.issues:
                if issue.table_name not in issues_by_table:
                    issues_by_table[issue.table_name] = []
                issues_by_table[issue.table_name].append(issue)

            for table_name, table_issues in sorted(issues_by_table.items()):
                html += f"""
    <div class="table-section">
        <div class="table-name">表: {table_name}</div>
"""
                for issue in table_issues:
                    column_info = f"字段: <code>{issue.column_name}</code>" if issue.column_name else "表级别"
                    suggestion_html = f'<div class="issue-suggestion">💡 建议: {issue.suggestion}</div>' if issue.suggestion else ''

                    html += f"""
        <div class="issue {issue.severity.value}">
            <div class="issue-header">
                <span class="severity-badge severity-{issue.severity.value}">{issue.severity.value}</span>
                {column_info}
            </div>
            <div class="issue-message">{issue.message}</div>
            {suggestion_html}
        </div>
"""
                html += "    </div>\n"
        else:
            html += """
    <div class="success-message">
        ✅ 恭喜！未发现质量问题！
    </div>
"""

        html += """
</body>
</html>
"""
        return html


def create_reporter(format_type: str, issues: List[Issue], statistics: Dict[str, Any]) -> Reporter:
    """
    工厂方法：创建报告生成器

    Args:
        format_type: 报告格式 ('console', 'json', 'markdown', 'html')
        issues: 问题列表
        statistics: 统计信息

    Returns:
        Reporter: 报告生成器实例
    """
    reporters = {
        'console': ConsoleReporter,
        'json': JSONReporter,
        'markdown': MarkdownReporter,
        'md': MarkdownReporter,
        'html': HTMLReporter,
    }

    reporter_class = reporters.get(format_type.lower())
    if not reporter_class:
        raise ValueError(f"Unsupported report format: {format_type}")

    return reporter_class(issues, statistics)
