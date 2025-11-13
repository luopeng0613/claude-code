# 数据库质量检查工具

一个用于检查数据库质量的 Python 工具，特别关注字段注释和状态字段的完整性。

## 功能特点

### 核心检查功能

1. **表注释检查** - 确保每个表都有业务说明
2. **字段注释检查** - 检查所有字段是否有注释
3. **状态字段特殊检查** ⭐核心功能
   - 自动识别状态字段（status、state、flag、type 等）
   - 检查状态字段是否包含完整的枚举值说明
   - 支持多种枚举值描述格式：
     - `0-待审核,1-已通过,2-已拒绝`
     - `0:待审核;1:已通过;2:已拒绝`
     - `pending/completed/cancelled`
     - `(0/1/2)` 等
4. **主键注释检查** - 检查主键字段是否有说明
5. **注释质量检查** - 检查注释长度和有效性

### 支持的数据库

- MySQL
- PostgreSQL
- (可扩展支持更多数据库)

### 报告格式

- **Console** - 彩色控制台输出
- **JSON** - 机器可读格式
- **Markdown** - 适合文档
- **HTML** - 美观的网页报告

## 安装

### 依赖包

```bash
# MySQL 支持
pip install pymysql

# PostgreSQL 支持
pip install psycopg2-binary

# 或者一次性安装所有依赖
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
# 检查 MySQL 数据库
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb

# 检查 PostgreSQL 数据库
python -m db_quality_checker -t postgresql -H localhost -u postgres -p password -d mydb
```

### 高级用法

```bash
# 只检查指定的表
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb --tables users orders

# 生成 HTML 报告
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb -f html -o report.html

# 生成 JSON 报告（便于 CI/CD 集成）
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb -f json -o report.json

# 生成 Markdown 报告
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb -f markdown -o report.md

# 设置注释最小长度
python -m db_quality_checker -t mysql -H localhost -u root -p password -d mydb --min-comment-length 5
```

### 命令行参数

#### 必需参数

- `-t, --type`: 数据库类型 (mysql, postgresql)
- `-u, --user`: 数据库用户名
- `-p, --password`: 数据库密码
- `-d, --database`: 数据库名称

#### 可选参数

- `-H, --host`: 数据库主机地址 (默认: localhost)
- `-P, --port`: 数据库端口 (MySQL默认3306, PostgreSQL默认5432)
- `-s, --schema`: Schema名称 (PostgreSQL)
- `--tables`: 要检查的表列表（空格分隔）
- `--min-comment-length`: 注释最小长度 (默认: 2)
- `-f, --format`: 报告格式 (console/json/markdown/html, 默认: console)
- `-o, --output`: 输出文件路径

## 使用示例

### 示例 1: 检查整个数据库

```bash
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p mypassword \
  -d ecommerce
```

输出示例：
```
================================================================================
数据库质量检查报告
================================================================================
检查时间: 2025-11-13 15:30:00

================================================================================
统计摘要
================================================================================
总问题数: 15
影响表数: 5

按严重程度:
  ● ERROR: 8
  ● WARNING: 5
  ● INFO: 2

================================================================================
详细问题列表
================================================================================

表: users

  [ERROR] 字段: status
  问题: 状态字段 'status' 的注释缺少枚举值说明
  建议: 当前注释: '用户状态'. 建议格式: '用户状态: 0-待审核,1-已通过,2-已拒绝'
```

### 示例 2: 状态字段注释的正确格式

以下是符合规范的状态字段注释示例：

```sql
-- ✅ 正确示例 1: 数字枚举
CREATE TABLE orders (
    id INT PRIMARY KEY COMMENT '订单ID',
    status TINYINT COMMENT '订单状态: 0-待支付,1-已支付,2-配送中,3-已完成,4-已取消',
    ...
);

-- ✅ 正确示例 2: 字符串枚举
CREATE TABLE users (
    id INT PRIMARY KEY COMMENT '用户ID',
    account_status VARCHAR(20) COMMENT '账户状态(pending/active/suspended/deleted)',
    ...
);

-- ✅ 正确示例 3: 布尔标志
CREATE TABLE products (
    id INT PRIMARY KEY COMMENT '产品ID',
    is_active TINYINT COMMENT '是否启用: 0-禁用,1-启用',
    ...
);

-- ❌ 错误示例: 缺少枚举值说明
CREATE TABLE orders (
    id INT PRIMARY KEY,
    status TINYINT COMMENT '订单状态',  -- 缺少枚举值说明
    ...
);
```

### 示例 3: 生成 HTML 报告

```bash
python -m db_quality_checker \
  -t postgresql \
  -H localhost \
  -u postgres \
  -p mypassword \
  -d myapp \
  -f html \
  -o quality_report.html
```

生成的 HTML 报告包含：
- 可视化的统计图表
- 按严重程度分类的问题
- 按表分组的详细问题列表
- 改进建议

### 示例 4: CI/CD 集成

```bash
#!/bin/bash
# 在 CI/CD 中使用

python -m db_quality_checker \
  -t mysql \
  -H $DB_HOST \
  -u $DB_USER \
  -p $DB_PASSWORD \
  -d $DB_NAME \
  -f json \
  -o quality_report.json

# 如果有严重或错误级别的问题，脚本会返回非零退出码
EXIT_CODE=$?

if [ $EXIT_CODE -ne 0 ]; then
    echo "数据库质量检查失败！请查看报告。"
    exit 1
fi
```

## 编程接口

除了命令行工具，还可以作为 Python 库使用：

```python
import pymysql
from db_quality_checker import DatabaseQualityChecker

# 建立数据库连接
connection = pymysql.connect(
    host='localhost',
    user='root',
    password='password',
    database='mydb'
)

# 创建检查器
config = {
    'min_comment_length': 2,
    'require_table_comment': True,
    'status_patterns': [
        r'.*status$',
        r'.*state$',
        r'.*flag$',
    ]
}

checker = DatabaseQualityChecker(
    db_type='mysql',
    connection=connection,
    config=config
)

# 执行检查
issues = checker.check_database()

# 生成报告
checker.generate_report(format_type='html', output_file='report.html')

# 获取统计信息
statistics = checker.quality_checker.get_statistics(issues)
print(f"发现 {statistics['total']} 个问题")

# 关闭连接
checker.close()
```

## 配置文件

可以使用 JSON 配置文件：

```json
{
  "database": {
    "type": "mysql",
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "password",
    "database": "mydb"
  },
  "check_rules": {
    "min_comment_length": 2,
    "require_table_comment": true,
    "status_patterns": [
      ".*status$",
      ".*state$",
      ".*flag$",
      "^is_.*"
    ]
  },
  "output": {
    "format": "html",
    "file": "report.html"
  }
}
```

## 检查规则详解

### 1. 表注释检查 (WARNING)
- 检查每个表是否有注释
- 建议添加表的业务用途说明

### 2. 字段注释检查 (WARNING)
- 检查所有字段是否有注释
- 建议为每个字段添加业务含义说明

### 3. 状态字段注释检查 (ERROR) ⭐
- 自动识别状态字段：
  - 以 status、state、flag、type 结尾的字段
  - 以 is_、has_ 开头的字段
- 要求状态字段必须包含完整的枚举值说明
- 支持的枚举格式：
  - `0-待审核,1-已通过,2-已拒绝`
  - `0:待审核;1:已通过;2:已拒绝`
  - `pending/completed/cancelled`
  - `pending|completed|cancelled`
  - `状态(0/1/2)`

### 4. 主键注释检查 (INFO)
- 检查主键或自增字段是否有注释
- 建议说明主键的业务含义

### 5. 注释质量检查 (INFO)
- 检查注释长度是否合理
- 检查注释是否有实际意义

## 严重程度说明

- **CRITICAL** 🔴 - 严重问题，必须立即修复
- **ERROR** 🔴 - 错误，应尽快修复
- **WARNING** ⚠️ - 警告，建议修复
- **INFO** ℹ️ - 信息，可以改进

## 扩展开发

### 添加新的数据库支持

```python
from db_quality_checker.db_connector import DatabaseConnector

class OracleConnector(DatabaseConnector):
    def get_all_tables(self, schema=None):
        # 实现获取表列表
        pass

    def get_table_comment(self, table_name, schema=None):
        # 实现获取表注释
        pass

    def get_table_columns(self, table_name, schema=None):
        # 实现获取列信息
        pass
```

### 添加自定义检查规则

```python
from db_quality_checker.rules import CheckRule, Severity, Issue

def custom_check(table_name, table_comment, columns):
    issues = []
    # 自定义检查逻辑
    return issues

custom_rule = CheckRule(
    name="custom_check",
    description="自定义检查规则",
    severity=Severity.WARNING,
    check_function=custom_check
)

checker.quality_checker.rules.append(custom_rule)
```

## 最佳实践

1. **定期检查** - 在 CI/CD 流程中集成质量检查
2. **状态字段规范** - 统一状态字段的命名和注释格式
3. **文档同步** - 保持数据库注释与文档同步
4. **团队规范** - 制定团队统一的注释规范
5. **增量检查** - 对新表和新字段进行严格的注释审查

## 常见问题

### Q: 如何自定义状态字段的识别模式？
A: 使用 `--status-patterns` 参数或在配置文件中设置 `status_patterns`。

### Q: 如何忽略某些表的检查？
A: 使用 `--tables` 参数指定要检查的表，只检查关键业务表。

### Q: 报告如何在团队中分享？
A: 生成 HTML 报告（`-f html`）是最佳选择，可以在浏览器中直接查看，便于分享。

### Q: 如何集成到 CI/CD？
A: 工具会根据问题严重程度返回退出码，有 ERROR 或 CRITICAL 时返回 1，可以在 CI/CD 中检查退出码。

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 更新日志

### v1.0.0 (2025-11-13)
- 首次发布
- 支持 MySQL 和 PostgreSQL
- 实现核心检查规则
- 支持多种报告格式
