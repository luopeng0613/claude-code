#!/usr/bin/env python3
"""
规则检查引擎 - 定义和执行数据库质量检查规则
"""

import re
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum


class Severity(Enum):
    """问题严重程度"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


@dataclass
class Issue:
    """质量问题"""
    table_name: str
    column_name: Optional[str]
    rule_name: str
    severity: Severity
    message: str
    suggestion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'table_name': self.table_name,
            'column_name': self.column_name,
            'rule_name': self.rule_name,
            'severity': self.severity.value,
            'message': self.message,
            'suggestion': self.suggestion
        }


@dataclass
class CheckRule:
    """检查规则"""
    name: str
    description: str
    severity: Severity
    check_function: Callable
    enabled: bool = True


class QualityChecker:
    """数据库质量检查器"""

    # 常见的状态字段命名模式
    STATUS_FIELD_PATTERNS = [
        r'.*status$',
        r'.*state$',
        r'.*flag$',
        r'.*type$',
        r'^is_.*',
        r'^has_.*',
        r'.*_status$',
        r'.*_state$',
        r'.*_flag$',
    ]

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化检查器

        Args:
            config: 配置字典，可以包含:
                - min_comment_length: 注释最小长度
                - status_patterns: 状态字段匹配模式
                - require_table_comment: 是否要求表注释
        """
        self.config = config or {}
        self.min_comment_length = self.config.get('min_comment_length', 2)
        self.require_table_comment = self.config.get('require_table_comment', True)
        self.status_patterns = self.config.get('status_patterns', self.STATUS_FIELD_PATTERNS)
        self.issues: List[Issue] = []

        # 初始化规则
        self.rules = self._init_rules()

    def _init_rules(self) -> List[CheckRule]:
        """初始化检查规则"""
        return [
            CheckRule(
                name="table_comment",
                description="检查表是否有注释",
                severity=Severity.WARNING,
                check_function=self._check_table_comment,
                enabled=self.require_table_comment
            ),
            CheckRule(
                name="column_comment",
                description="检查字段是否有注释",
                severity=Severity.WARNING,
                check_function=self._check_column_comments
            ),
            CheckRule(
                name="status_field_comment",
                description="检查状态字段注释是否包含枚举值说明",
                severity=Severity.ERROR,
                check_function=self._check_status_field_comments
            ),
            CheckRule(
                name="primary_key_comment",
                description="检查主键字段是否有注释",
                severity=Severity.INFO,
                check_function=self._check_primary_key_comment
            ),
            CheckRule(
                name="comment_quality",
                description="检查注释质量（长度、内容等）",
                severity=Severity.INFO,
                check_function=self._check_comment_quality
            ),
        ]

    def check_table(self, table_name: str, table_comment: Optional[str],
                   columns: List[Dict[str, Any]]) -> List[Issue]:
        """
        检查单个表

        Args:
            table_name: 表名
            table_comment: 表注释
            columns: 列信息列表

        Returns:
            List[Issue]: 发现的问题列表
        """
        table_issues = []

        for rule in self.rules:
            if rule.enabled:
                issues = rule.check_function(table_name, table_comment, columns)
                table_issues.extend(issues)

        return table_issues

    def _check_table_comment(self, table_name: str, table_comment: Optional[str],
                            columns: List[Dict[str, Any]]) -> List[Issue]:
        """检查表注释"""
        issues = []

        if not table_comment or table_comment.strip() == '':
            issues.append(Issue(
                table_name=table_name,
                column_name=None,
                rule_name="table_comment",
                severity=Severity.WARNING,
                message=f"表 '{table_name}' 缺少注释",
                suggestion="建议添加表注释，说明该表的业务用途"
            ))

        return issues

    def _check_column_comments(self, table_name: str, table_comment: Optional[str],
                              columns: List[Dict[str, Any]]) -> List[Issue]:
        """检查字段注释"""
        issues = []

        for column in columns:
            column_name = column['column_name']
            comment = column.get('comment', '').strip()

            if not comment:
                issues.append(Issue(
                    table_name=table_name,
                    column_name=column_name,
                    rule_name="column_comment",
                    severity=Severity.WARNING,
                    message=f"字段 '{column_name}' 缺少注释",
                    suggestion="建议添加字段注释，说明字段的业务含义"
                ))

        return issues

    def _check_status_field_comments(self, table_name: str, table_comment: Optional[str],
                                     columns: List[Dict[str, Any]]) -> List[Issue]:
        """检查状态字段注释 - 核心功能"""
        issues = []

        for column in columns:
            column_name = column['column_name'].lower()
            comment = column.get('comment', '').strip()

            # 判断是否为状态字段
            is_status_field = any(
                re.match(pattern, column_name, re.IGNORECASE)
                for pattern in self.status_patterns
            )

            if is_status_field:
                if not comment:
                    issues.append(Issue(
                        table_name=table_name,
                        column_name=column['column_name'],
                        rule_name="status_field_comment",
                        severity=Severity.ERROR,
                        message=f"状态字段 '{column['column_name']}' 缺少注释",
                        suggestion="状态字段必须添加注释，并说明所有可能的枚举值，例如：'0-待审核,1-已通过,2-已拒绝'"
                    ))
                else:
                    # 检查注释是否包含枚举值说明
                    has_enum_description = self._check_enum_description(comment)

                    if not has_enum_description:
                        issues.append(Issue(
                            table_name=table_name,
                            column_name=column['column_name'],
                            rule_name="status_field_comment",
                            severity=Severity.ERROR,
                            message=f"状态字段 '{column['column_name']}' 的注释缺少枚举值说明",
                            suggestion=f"当前注释: '{comment}'. 建议格式: '用户状态: 0-待审核,1-已通过,2-已拒绝' 或 '订单状态(pending/completed/cancelled)'"
                        ))

        return issues

    def _check_enum_description(self, comment: str) -> bool:
        """
        检查注释是否包含枚举值说明

        常见的枚举值描述模式:
        - "0-待审核,1-已通过,2-已拒绝"
        - "0:待审核;1:已通过;2:已拒绝"
        - "pending/completed/cancelled"
        - "pending|completed|cancelled"
        - "1=待审核 2=已通过"
        """
        # 模式1: 数字-文字 (0-待审核,1-已通过)
        pattern1 = r'\d+[-:=]\s*[\u4e00-\u9fa5a-zA-Z]+'

        # 模式2: 英文枚举 (pending/completed/cancelled 或 pending|completed)
        pattern2 = r'[a-zA-Z]+[/|][a-zA-Z]+'

        # 模式3: 括号包含的枚举值 (状态(0/1/2))
        pattern3 = r'\([^)]*[/|,][^)]*\)'

        # 模式4: 列表式说明 (包含 "：" 或 ":" 后面跟多个值)
        pattern4 = r'[::].*[,;/|].*'

        patterns = [pattern1, pattern2, pattern3, pattern4]

        for pattern in patterns:
            if re.search(pattern, comment):
                return True

        return False

    def _check_primary_key_comment(self, table_name: str, table_comment: Optional[str],
                                   columns: List[Dict[str, Any]]) -> List[Issue]:
        """检查主键字段注释"""
        issues = []

        for column in columns:
            extra = column.get('extra', '').lower()
            column_name = column['column_name']
            comment = column.get('comment', '').strip()

            # 检查是否为主键或自增字段
            is_primary = 'auto_increment' in extra or column_name.lower() == 'id'

            if is_primary and not comment:
                issues.append(Issue(
                    table_name=table_name,
                    column_name=column_name,
                    rule_name="primary_key_comment",
                    severity=Severity.INFO,
                    message=f"主键字段 '{column_name}' 缺少注释",
                    suggestion="建议为主键字段添加注释，如 '主键ID' 或 '用户唯一标识'"
                ))

        return issues

    def _check_comment_quality(self, table_name: str, table_comment: Optional[str],
                              columns: List[Dict[str, Any]]) -> List[Issue]:
        """检查注释质量"""
        issues = []

        for column in columns:
            column_name = column['column_name']
            comment = column.get('comment', '').strip()

            if comment:
                # 检查注释长度
                if len(comment) < self.min_comment_length:
                    issues.append(Issue(
                        table_name=table_name,
                        column_name=column_name,
                        rule_name="comment_quality",
                        severity=Severity.INFO,
                        message=f"字段 '{column_name}' 的注释过短: '{comment}'",
                        suggestion=f"建议使用更详细的注释说明（当前长度: {len(comment)}）"
                    ))

                # 检查注释是否与字段名完全相同（低质量注释）
                if comment.lower() == column_name.lower().replace('_', ''):
                    issues.append(Issue(
                        table_name=table_name,
                        column_name=column_name,
                        rule_name="comment_quality",
                        severity=Severity.INFO,
                        message=f"字段 '{column_name}' 的注释与字段名相同，缺乏实际说明",
                        suggestion="建议添加更有意义的业务描述"
                    ))

        return issues

    def get_statistics(self, issues: List[Issue]) -> Dict[str, Any]:
        """
        获取问题统计信息

        Args:
            issues: 问题列表

        Returns:
            Dict: 统计信息
        """
        stats = {
            'total': len(issues),
            'by_severity': {
                'critical': 0,
                'error': 0,
                'warning': 0,
                'info': 0
            },
            'by_rule': {},
            'tables_with_issues': set()
        }

        for issue in issues:
            # 按严重程度统计
            stats['by_severity'][issue.severity.value] += 1

            # 按规则统计
            if issue.rule_name not in stats['by_rule']:
                stats['by_rule'][issue.rule_name] = 0
            stats['by_rule'][issue.rule_name] += 1

            # 有问题的表
            stats['tables_with_issues'].add(issue.table_name)

        stats['affected_tables'] = len(stats['tables_with_issues'])
        del stats['tables_with_issues']

        return stats
