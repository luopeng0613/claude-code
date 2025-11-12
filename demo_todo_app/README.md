# 待办事项管理器 CLI

一个功能完善且美观的 Python 命令行待办事项应用。该项目展示了软件开发的最佳实践，包括清晰的代码架构、全面的测试和友好的命令行界面设计。

## 功能特性

- **完整的 CRUD 操作**：添加、列出、完成、删除待办事项
- **优先级分级**：按高、中、低优先级组织任务
- **持久化存储**：待办事项保存到 JSON 文件
- **精美 CLI**：彩色输出和直观的界面
- **统计信息**：详细的统计数据跟踪你的生产力
- **全面测试**：完整的单元测试覆盖
- **Unicode 支持**：支持任何语言和表情符号

## 安装

无需外部依赖！只需要 Python 3.6+

```bash
# 使 CLI 可执行
chmod +x cli.py

# 或者使用 python 运行
python3 cli.py
```

## 快速开始

```bash
# 添加新的待办事项
python3 cli.py add "买菜" -p high

# 列出活动的待办事项
python3 cli.py list

# 标记待办事项 #1 为已完成
python3 cli.py complete 1

# 显示所有待办事项（包括已完成的）
python3 cli.py list --all

# 查看统计信息
python3 cli.py stats

# 删除待办事项
python3 cli.py delete 2

# 清除所有已完成的待办事项
python3 cli.py clear
```

## 使用方法

### 添加待办事项

```bash
python3 cli.py add "任务描述" [-p 优先级]
```

优先级选项：`low`（低）、`medium`（中，默认）、`high`（高）

示例：
```bash
python3 cli.py add "审查 PR" -p high
python3 cli.py add "更新文档"
python3 cli.py add "重构旧代码" -p low
```

### 列出待办事项

```bash
python3 cli.py list [-a/--all]
```

- 不带参数：只显示活动的（未完成）待办事项
- 带 `--all` 参数：显示所有待办事项，包括已完成的

### 完成待办事项

```bash
python3 cli.py complete ID
```

示例：
```bash
python3 cli.py complete 1
```

### 删除待办事项

```bash
python3 cli.py delete ID
```

示例：
```bash
python3 cli.py delete 3
```

### 查看统计信息

```bash
python3 cli.py stats
```

显示：
- 总待办事项数
- 已完成数量
- 待处理数量
- 按优先级分类

### 清除已完成的待办事项

```bash
python3 cli.py clear
```

从列表中删除所有已完成的待办事项。

## 自定义数据文件

默认情况下，待办事项存储在 `todos.json` 中。你可以指定自定义文件：

```bash
python3 cli.py --file /path/to/custom.json list
python3 cli.py --file /path/to/custom.json add "自定义待办事项"
```

## 运行测试

```bash
python3 test_todo.py
```

测试套件包括：
- 20+ 个全面的单元测试
- 边界情况测试
- Unicode 支持验证
- 持久化测试

## 项目结构

```
demo_todo_app/
├── todo.py          # 核心 TodoManager 类（CRUD 操作）
├── cli.py           # 命令行界面
├── test_todo.py     # 单元测试
└── README.md        # 本文件
```

## 代码亮点

### 清晰的架构
- 关注点分离：业务逻辑与界面分离
- 单一职责原则
- 易于测试的组件

### 数据持久化
- 基于 JSON 的存储
- 自动文件创建
- 优雅的错误处理

### 用户体验
- 彩色编码输出
- 清晰的状态指示器（✓ 表示已完成，○ 表示活动）
- 优先级高亮显示
- 有用的错误信息

### 测试
- 核心功能 100% 覆盖
- 边界情况和错误条件
- 持久化集成测试

## 使用示例

```bash
$ python3 cli.py add "编写单元测试" -p high
✓ Added: #1 编写单元测试

$ python3 cli.py add "更新 README"
✓ Added: #2 更新 README

$ python3 cli.py list
Active Todos:
  ○ #1 [HIGH] 编写单元测试
  ○ #2 [MEDIUM] 更新 README

Summary: 2 active, 0 completed

$ python3 cli.py complete 1
✓ Completed: #1 编写单元测试

$ python3 cli.py stats
📊 Todo Statistics
  Total:     2
  Completed: 1
  Pending:   1

By Priority:
  High:   0
  Medium: 1
  Low:    0
```

## 技术细节

### 数据结构

每个待办事项存储为一个 JSON 对象：

```json
{
  "id": 1,
  "task": "任务描述",
  "priority": "medium",
  "completed": false,
  "created_at": "2025-11-12T10:30:00.000000",
  "completed_at": null
}
```

### 颜色编码

- **绿色**：已完成的项目、成功消息
- **黄色**：活动项目、待处理状态
- **红色**：高优先级项目、错误
- **青色**：低优先级项目、ID
- **蓝色**：已完成的任务文本

## 贡献

这是一个演示项目，但欢迎：
- 添加新功能
- 改进用户界面
- 增强测试覆盖
- 优化性能

## 许可证

这是由 Claude Code 创建的演示项目。随意使用！

## 关于

该应用程序旨在展示 Claude Code 的能力：
- 软件架构和设计
- Python 编程
- CLI 开发
- 单元测试
- 文档编写
- Git 工作流

使用 Claude Code 创建 - AI 驱动的编码助手。
