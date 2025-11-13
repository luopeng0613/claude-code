#!/usr/bin/env python3
"""
数据库质量检查工具使用示例
"""

import pymysql
from checker import DatabaseQualityChecker


def example_mysql():
    """MySQL 示例"""
    print("=" * 80)
    print("MySQL 数据库质量检查示例")
    print("=" * 80)

    # 建立数据库连接
    connection = pymysql.connect(
        host='localhost',
        port=3306,
        user='root',
        password='password',
        database='test_db',
        charset='utf8mb4'
    )

    # 配置检查规则
    config = {
        'min_comment_length': 2,
        'require_table_comment': True,
        'status_patterns': [
            r'.*status$',
            r'.*state$',
            r'.*flag$',
            r'.*type$',
            r'^is_.*',
            r'^has_.*',
        ]
    }

    # 创建检查器
    checker = DatabaseQualityChecker(
        db_type='mysql',
        connection=connection,
        schema=None,
        config=config
    )

    try:
        # 方式1: 检查所有表
        print("\n检查所有表...")
        issues = checker.check_database()
        print(f"发现 {len(issues)} 个问题")

        # 方式2: 只检查指定的表
        # issues = checker.check_database(tables=['users', 'orders', 'products'])

        # 生成控制台报告
        print("\n生成控制台报告:")
        checker.generate_report(format_type='console')

        # 生成 HTML 报告
        print("\n生成 HTML 报告...")
        checker.generate_report(format_type='html', output_file='report.html')

        # 生成 JSON 报告
        print("生成 JSON 报告...")
        checker.generate_report(format_type='json', output_file='report.json')

        # 获取统计信息
        statistics = checker.quality_checker.get_statistics(issues)
        print(f"\n统计信息:")
        print(f"  总问题数: {statistics['total']}")
        print(f"  影响表数: {statistics['affected_tables']}")
        print(f"  ERROR: {statistics['by_severity']['error']}")
        print(f"  WARNING: {statistics['by_severity']['warning']}")
        print(f"  INFO: {statistics['by_severity']['info']}")

    finally:
        checker.close()


def example_postgresql():
    """PostgreSQL 示例"""
    print("=" * 80)
    print("PostgreSQL 数据库质量检查示例")
    print("=" * 80)

    try:
        import psycopg2

        # 建立数据库连接
        connection = psycopg2.connect(
            host='localhost',
            port=5432,
            user='postgres',
            password='password',
            database='test_db'
        )

        # 创建检查器
        checker = DatabaseQualityChecker(
            db_type='postgresql',
            connection=connection,
            schema='public'
        )

        # 执行检查
        issues = checker.check_database()

        # 生成报告
        checker.generate_report(format_type='markdown', output_file='report.md')

        checker.close()

    except ImportError:
        print("需要安装 psycopg2: pip install psycopg2-binary")


def example_custom_checks():
    """自定义检查规则示例"""
    from rules import CheckRule, Severity, Issue

    def check_created_at_field(table_name, table_comment, columns):
        """检查是否有创建时间字段"""
        issues = []
        has_created_at = any(
            col['column_name'].lower() in ['created_at', 'create_time', 'gmt_create']
            for col in columns
        )

        if not has_created_at:
            issues.append(Issue(
                table_name=table_name,
                column_name=None,
                rule_name="created_at_field",
                severity=Severity.INFO,
                message=f"表 '{table_name}' 缺少创建时间字段",
                suggestion="建议添加 created_at 字段用于记录数据创建时间"
            ))

        return issues

    # 创建自定义规则
    custom_rule = CheckRule(
        name="created_at_field",
        description="检查是否有创建时间字段",
        severity=Severity.INFO,
        check_function=check_created_at_field
    )

    # 添加到检查器
    connection = pymysql.connect(
        host='localhost',
        user='root',
        password='password',
        database='test_db'
    )

    checker = DatabaseQualityChecker(
        db_type='mysql',
        connection=connection
    )

    # 添加自定义规则
    checker.quality_checker.rules.append(custom_rule)

    # 执行检查
    issues = checker.check_database()
    checker.generate_report(format_type='console')

    checker.close()


if __name__ == '__main__':
    # 运行 MySQL 示例
    try:
        example_mysql()
    except Exception as e:
        print(f"MySQL 示例失败: {e}")

    # 运行 PostgreSQL 示例
    try:
        example_postgresql()
    except Exception as e:
        print(f"PostgreSQL 示例失败: {e}")

    # 运行自定义检查示例
    try:
        example_custom_checks()
    except Exception as e:
        print(f"自定义检查示例失败: {e}")
