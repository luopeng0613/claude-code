#!/usr/bin/env python3
"""
数据库质量检查器 - 主程序
"""

import argparse
import sys
from typing import List, Optional
from .db_connector import create_connector
from .rules import QualityChecker, Issue
from .reporter import create_reporter


class DatabaseQualityChecker:
    """数据库质量检查器主类"""

    def __init__(self, db_type: str, connection, schema: Optional[str] = None, config: Optional[dict] = None):
        """
        初始化检查器

        Args:
            db_type: 数据库类型 ('mysql', 'postgresql')
            connection: 数据库连接对象
            schema: 数据库schema名称
            config: 配置字典
        """
        self.db_type = db_type
        self.connector = create_connector(db_type, connection)
        self.schema = schema
        self.quality_checker = QualityChecker(config)
        self.all_issues: List[Issue] = []

    def check_database(self, tables: Optional[List[str]] = None) -> List[Issue]:
        """
        检查整个数据库或指定表

        Args:
            tables: 要检查的表列表，如果为 None 则检查所有表

        Returns:
            List[Issue]: 发现的所有问题
        """
        # 获取要检查的表
        if tables is None:
            tables = self.connector.get_all_tables(self.schema)

        print(f"正在检查 {len(tables)} 个表...")

        for i, table_name in enumerate(tables, 1):
            print(f"[{i}/{len(tables)}] 检查表: {table_name}")

            # 获取表信息
            table_comment = self.connector.get_table_comment(table_name, self.schema)
            columns = self.connector.get_table_columns(table_name, self.schema)

            # 执行检查
            issues = self.quality_checker.check_table(table_name, table_comment, columns)
            self.all_issues.extend(issues)

        return self.all_issues

    def generate_report(self, format_type: str = 'console', output_file: Optional[str] = None) -> str:
        """
        生成检查报告

        Args:
            format_type: 报告格式 ('console', 'json', 'markdown', 'html')
            output_file: 输出文件路径，如果为 None 则输出到标准输出

        Returns:
            str: 报告内容
        """
        statistics = self.quality_checker.get_statistics(self.all_issues)
        reporter = create_reporter(format_type, self.all_issues, statistics)
        report = reporter.generate()

        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\n报告已保存到: {output_file}")
        else:
            print(report)

        return report

    def close(self):
        """关闭数据库连接"""
        self.connector.close()


def main():
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description='数据库质量检查工具 - 检查字段注释和状态字段完整性',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 检查 MySQL 数据库
  python -m db_quality_checker.checker -t mysql -H localhost -u root -p password -d mydb

  # 检查 PostgreSQL 数据库并生成 HTML 报告
  python -m db_quality_checker.checker -t postgresql -H localhost -u postgres -p password -d mydb -f html -o report.html

  # 只检查指定的表
  python -m db_quality_checker.checker -t mysql -H localhost -u root -p password -d mydb --tables users orders products
        """
    )

    # 数据库连接参数
    parser.add_argument('-t', '--type', required=True, choices=['mysql', 'postgresql', 'postgres'],
                       help='数据库类型')
    parser.add_argument('-H', '--host', default='localhost', help='数据库主机地址')
    parser.add_argument('-P', '--port', type=int, help='数据库端口')
    parser.add_argument('-u', '--user', required=True, help='数据库用户名')
    parser.add_argument('-p', '--password', required=True, help='数据库密码')
    parser.add_argument('-d', '--database', required=True, help='数据库名称')
    parser.add_argument('-s', '--schema', help='Schema名称 (PostgreSQL)')

    # 检查选项
    parser.add_argument('--tables', nargs='+', help='要检查的表列表（不指定则检查所有表）')
    parser.add_argument('--min-comment-length', type=int, default=2, help='注释最小长度 (默认: 2)')

    # 输出选项
    parser.add_argument('-f', '--format', default='console',
                       choices=['console', 'json', 'markdown', 'md', 'html'],
                       help='报告格式 (默认: console)')
    parser.add_argument('-o', '--output', help='输出文件路径')

    args = parser.parse_args()

    # 确定数据库端口
    if args.port is None:
        args.port = 3306 if args.type == 'mysql' else 5432

    # 建立数据库连接
    try:
        if args.type == 'mysql':
            try:
                import pymysql
                connection = pymysql.connect(
                    host=args.host,
                    port=args.port,
                    user=args.user,
                    password=args.password,
                    database=args.database,
                    charset='utf8mb4'
                )
            except ImportError:
                print("错误: 需要安装 pymysql。请运行: pip install pymysql")
                sys.exit(1)
        else:  # postgresql
            try:
                import psycopg2
                connection = psycopg2.connect(
                    host=args.host,
                    port=args.port,
                    user=args.user,
                    password=args.password,
                    database=args.database
                )
            except ImportError:
                print("错误: 需要安装 psycopg2。请运行: pip install psycopg2-binary")
                sys.exit(1)

    except Exception as e:
        print(f"数据库连接失败: {e}")
        sys.exit(1)

    # 创建检查器
    config = {
        'min_comment_length': args.min_comment_length,
        'require_table_comment': True
    }

    checker = DatabaseQualityChecker(
        db_type=args.type,
        connection=connection,
        schema=args.schema,
        config=config
    )

    try:
        # 执行检查
        print(f"\n开始检查数据库: {args.database}")
        print("=" * 80)

        issues = checker.check_database(args.tables)

        print(f"\n检查完成！共发现 {len(issues)} 个问题。")
        print("=" * 80)

        # 生成报告
        checker.generate_report(format_type=args.format, output_file=args.output)

        # 根据问题严重程度返回退出码
        critical_errors = sum(1 for issue in issues if issue.severity.value in ['critical', 'error'])
        if critical_errors > 0:
            sys.exit(1)
        else:
            sys.exit(0)

    except Exception as e:
        print(f"检查过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    finally:
        checker.close()


if __name__ == '__main__':
    main()
