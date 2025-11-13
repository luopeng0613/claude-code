# 快速开始指南

## 5分钟快速体验

### 步骤 1: 安装依赖

```bash
# 安装 MySQL 支持
pip install pymysql

# 或安装 PostgreSQL 支持
pip install psycopg2-binary
```

### 步骤 2: 准备测试数据库

使用提供的测试 SQL 脚本创建测试数据库：

```bash
# 登录 MySQL
mysql -u root -p

# 导入测试数据
mysql -u root -p < test_database.sql
```

测试数据库包含：
- ✅ 2个注释完整的表（users, orders）
- ❌ 6个有各种问题的表（products, comments, categories, logs, system_config, notifications）

### 步骤 3: 运行检查

```bash
# 检查测试数据库
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p your_password \
  -d test_quality_db
```

### 步骤 4: 查看结果

你将看到类似这样的输出：

```
================================================================================
数据库质量检查报告
================================================================================
检查时间: 2025-11-13 15:30:00

================================================================================
统计摘要
================================================================================
总问题数: 35
影响表数: 6

按严重程度:
  ● ERROR: 12
  ● WARNING: 18
  ● INFO: 5

按规则类型:
  • column_comment: 15
  • status_field_comment: 8
  • table_comment: 3
  • comment_quality: 6
  • primary_key_comment: 3
```

## 生成报告

### 生成 HTML 报告（推荐）

```bash
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p your_password \
  -d test_quality_db \
  -f html \
  -o quality_report.html
```

在浏览器中打开 `quality_report.html` 查看美观的可视化报告。

### 生成 Markdown 报告

```bash
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p your_password \
  -d test_quality_db \
  -f markdown \
  -o quality_report.md
```

### 生成 JSON 报告（用于 CI/CD）

```bash
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p your_password \
  -d test_quality_db \
  -f json \
  -o quality_report.json
```

## 检查你自己的数据库

```bash
# 替换为你的数据库信息
python -m db_quality_checker \
  -t mysql \
  -H your_host \
  -u your_user \
  -p your_password \
  -d your_database
```

## 只检查特定的表

```bash
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p password \
  -d mydb \
  --tables users orders products
```

## 在 Python 代码中使用

```python
import pymysql
from db_quality_checker import DatabaseQualityChecker

# 连接数据库
connection = pymysql.connect(
    host='localhost',
    user='root',
    password='password',
    database='test_quality_db'
)

# 创建检查器
checker = DatabaseQualityChecker(
    db_type='mysql',
    connection=connection
)

# 执行检查
issues = checker.check_database()

# 生成报告
checker.generate_report(format_type='console')

# 关闭连接
checker.close()
```

## 常见使用场景

### 场景 1: 新项目质量检查

在项目开发初期，确保所有表和字段都有完整的注释：

```bash
python -m db_quality_checker -t mysql -H localhost -u root -p password -d new_project
```

### 场景 2: CI/CD 集成

在 CI/CD 流程中自动检查数据库质量：

```yaml
# .gitlab-ci.yml 或 .github/workflows/db-check.yml
db-quality-check:
  script:
    - pip install pymysql
    - python -m db_quality_checker -t mysql -H $DB_HOST -u $DB_USER -p $DB_PASSWORD -d $DB_NAME -f json -o report.json
    - if [ $? -ne 0 ]; then exit 1; fi
```

### 场景 3: 定期质量审查

每周或每月生成质量报告，跟踪改进进度：

```bash
# 生成带日期的报告
DATE=$(date +%Y%m%d)
python -m db_quality_checker \
  -t mysql \
  -H localhost \
  -u root \
  -p password \
  -d mydb \
  -f html \
  -o "quality_report_${DATE}.html"
```

### 场景 4: 重点检查状态字段

状态字段是最容易出现问题的地方，工具会自动识别并重点检查：

- 自动识别以 `status`、`state`、`flag`、`type` 结尾的字段
- 自动识别以 `is_`、`has_` 开头的字段
- 要求这些字段必须包含完整的枚举值说明

## 理解检查结果

### ERROR 级别问题

需要优先修复：

```
[ERROR] 字段: order_status
问题: 状态字段 'order_status' 的注释缺少枚举值说明
建议: 当前注释: '订单状态'. 建议格式: '订单状态: 0-待支付,1-已支付,2-配送中,3-已完成,4-已取消'
```

修复方法：
```sql
ALTER TABLE orders MODIFY COLUMN order_status TINYINT NOT NULL DEFAULT 0
COMMENT '订单状态: 0-待支付,1-已支付,2-配送中,3-已完成,4-已取消';
```

### WARNING 级别问题

建议修复：

```
[WARNING] 字段: description
问题: 字段 'description' 缺少注释
建议: 建议添加字段注释，说明字段的业务含义
```

修复方法：
```sql
ALTER TABLE products MODIFY COLUMN description TEXT COMMENT '产品详细描述，支持富文本';
```

### INFO 级别问题

可以改进：

```
[INFO] 字段: name
问题: 字段 'name' 的注释与字段名相同，缺乏实际说明
建议: 建议添加更有意义的业务描述
```

## 最佳实践建议

1. **状态字段注释规范**：
   ```sql
   -- 推荐格式1: 数字枚举
   status TINYINT COMMENT '用户状态: 0-待审核,1-已通过,2-已拒绝'

   -- 推荐格式2: 字符串枚举
   status VARCHAR(20) COMMENT '订单状态(pending/completed/cancelled)'

   -- 推荐格式3: 布尔值
   is_active TINYINT COMMENT '是否启用: 0-禁用,1-启用'
   ```

2. **表注释规范**：
   ```sql
   COMMENT='用户表，存储系统用户的基本信息和状态，支持多种用户类型'
   ```

3. **字段注释规范**：
   - 说明字段的业务含义
   - 必要时说明数据格式、单位、取值范围
   - 关联字段需要说明关联关系

## 下一步

- 阅读完整文档：[README.md](README.md)
- 查看代码示例：[example_usage.py](example_usage.py)
- 自定义检查规则：参考 README 中的"扩展开发"章节

## 获取帮助

```bash
python -m db_quality_checker --help
```
