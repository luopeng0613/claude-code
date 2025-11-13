#!/usr/bin/env python3
"""
数据库连接器 - 支持多种数据库类型
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import re


class DatabaseConnector(ABC):
    """数据库连接器抽象基类"""

    def __init__(self, connection):
        self.connection = connection
        self.cursor = connection.cursor()

    @abstractmethod
    def get_all_tables(self, schema: Optional[str] = None) -> List[str]:
        """获取所有表名"""
        pass

    @abstractmethod
    def get_table_comment(self, table_name: str, schema: Optional[str] = None) -> Optional[str]:
        """获取表注释"""
        pass

    @abstractmethod
    def get_table_columns(self, table_name: str, schema: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        获取表的所有列信息
        返回格式: [
            {
                'column_name': '字段名',
                'data_type': '数据类型',
                'comment': '字段注释',
                'is_nullable': True/False,
                'column_default': '默认值',
                'extra': '额外信息'
            }
        ]
        """
        pass

    def close(self):
        """关闭连接"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()


class MySQLConnector(DatabaseConnector):
    """MySQL 数据库连接器"""

    def get_all_tables(self, schema: Optional[str] = None) -> List[str]:
        """获取所有表名"""
        if schema:
            query = "SELECT TABLE_NAME FROM information_schema.TABLES WHERE TABLE_SCHEMA = %s AND TABLE_TYPE = 'BASE TABLE'"
            self.cursor.execute(query, (schema,))
        else:
            query = "SHOW TABLES"
            self.cursor.execute(query)

        return [row[0] for row in self.cursor.fetchall()]

    def get_table_comment(self, table_name: str, schema: Optional[str] = None) -> Optional[str]:
        """获取表注释"""
        if schema:
            query = """
                SELECT TABLE_COMMENT
                FROM information_schema.TABLES
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
            """
            self.cursor.execute(query, (schema, table_name))
        else:
            query = "SELECT TABLE_COMMENT FROM information_schema.TABLES WHERE TABLE_NAME = %s AND TABLE_SCHEMA = DATABASE()"
            self.cursor.execute(query, (table_name,))

        result = self.cursor.fetchone()
        return result[0] if result else None

    def get_table_columns(self, table_name: str, schema: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取表的所有列信息"""
        if schema:
            query = """
                SELECT
                    COLUMN_NAME,
                    DATA_TYPE,
                    COLUMN_COMMENT,
                    IS_NULLABLE,
                    COLUMN_DEFAULT,
                    EXTRA,
                    COLUMN_TYPE
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """
            self.cursor.execute(query, (schema, table_name))
        else:
            query = """
                SELECT
                    COLUMN_NAME,
                    DATA_TYPE,
                    COLUMN_COMMENT,
                    IS_NULLABLE,
                    COLUMN_DEFAULT,
                    EXTRA,
                    COLUMN_TYPE
                FROM information_schema.COLUMNS
                WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = %s
                ORDER BY ORDINAL_POSITION
            """
            self.cursor.execute(query, (table_name,))

        columns = []
        for row in self.cursor.fetchall():
            columns.append({
                'column_name': row[0],
                'data_type': row[1],
                'comment': row[2] if row[2] else '',
                'is_nullable': row[3] == 'YES',
                'column_default': row[4],
                'extra': row[5],
                'column_type': row[6]
            })

        return columns


class PostgreSQLConnector(DatabaseConnector):
    """PostgreSQL 数据库连接器"""

    def get_all_tables(self, schema: Optional[str] = None) -> List[str]:
        """获取所有表名"""
        schema = schema or 'public'
        query = """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = %s AND table_type = 'BASE TABLE'
        """
        self.cursor.execute(query, (schema,))
        return [row[0] for row in self.cursor.fetchall()]

    def get_table_comment(self, table_name: str, schema: Optional[str] = None) -> Optional[str]:
        """获取表注释"""
        schema = schema or 'public'
        query = """
            SELECT obj_description(
                (quote_ident(%s) || '.' || quote_ident(%s))::regclass,
                'pg_class'
            )
        """
        self.cursor.execute(query, (schema, table_name))
        result = self.cursor.fetchone()
        return result[0] if result and result[0] else None

    def get_table_columns(self, table_name: str, schema: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取表的所有列信息"""
        schema = schema or 'public'
        query = """
            SELECT
                c.column_name,
                c.data_type,
                pgd.description as comment,
                c.is_nullable,
                c.column_default,
                c.udt_name
            FROM information_schema.columns c
            LEFT JOIN pg_catalog.pg_statio_all_tables st
                ON c.table_schema = st.schemaname AND c.table_name = st.relname
            LEFT JOIN pg_catalog.pg_description pgd
                ON pgd.objoid = st.relid AND pgd.objsubid = c.ordinal_position
            WHERE c.table_schema = %s AND c.table_name = %s
            ORDER BY c.ordinal_position
        """
        self.cursor.execute(query, (schema, table_name))

        columns = []
        for row in self.cursor.fetchall():
            columns.append({
                'column_name': row[0],
                'data_type': row[1],
                'comment': row[2] if row[2] else '',
                'is_nullable': row[3] == 'YES',
                'column_default': row[4],
                'extra': '',
                'column_type': row[5]
            })

        return columns


def create_connector(db_type: str, connection) -> DatabaseConnector:
    """
    工厂方法：根据数据库类型创建相应的连接器

    Args:
        db_type: 数据库类型 ('mysql', 'postgresql')
        connection: 数据库连接对象

    Returns:
        DatabaseConnector: 数据库连接器实例
    """
    connectors = {
        'mysql': MySQLConnector,
        'postgresql': PostgreSQLConnector,
        'postgres': PostgreSQLConnector,
    }

    connector_class = connectors.get(db_type.lower())
    if not connector_class:
        raise ValueError(f"Unsupported database type: {db_type}")

    return connector_class(connection)
