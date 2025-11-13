# 飞书群管理机器人

一个功能丰富的飞书群管理机器人,帮助团队提高协作效率。支持智能抽签、投票、值日生管理、请假广播、生日祝福等实用功能。

## ✨ 功能特性

### 1. 🎲 智能抽签
- 从群成员中随机抽取指定人数
- 自动排除最近中奖者,保证公平性
- 记录抽签历史
- 支持查看历史记录

### 2. 📊 投票功能
- 快速创建多选项投票
- 实时查看投票结果
- 支持投票统计和可视化
- 可手动关闭投票

### 3. 🧹 值日生管理
- 自动生成值日排班计划
- 每日自动提醒值日生
- 支持值日打卡
- 支持换班功能
- 查看值日历史和完成情况

### 4. 📢 请假广播
- 便捷的请假申请
- 每日自动播报请假人员
- 查看请假列表
- 支持取消请假

### 5. 🎂 生日祝福
- 设置团队成员生日
- 生日当天自动发送祝福
- 查看即将到来的生日
- 生日提醒功能

## 📦 安装部署

### 环境要求

- Python 3.7+
- 飞书企业账号
- 公网可访问的服务器(用于接收webhook)

### 1. 克隆项目

```bash
git clone <repository-url>
cd feishu-bot
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置机器人

#### 3.1 创建飞书应用

1. 登录[飞书开放平台](https://open.feishu.cn/)
2. 创建企业自建应用
3. 获取 `App ID` 和 `App Secret`
4. 启用机器人能力
5. 配置事件订阅和权限

#### 3.2 配置应用权限

需要开启以下权限:
- `im:message` - 获取与发送单聊、群组消息
- `im:message.group_at_msg:readonly` - 接收群聊中@机器人消息
- `im:chat` - 获取群组信息
- `contact:user.base` - 获取用户基本信息

#### 3.3 配置事件订阅

1. 在"事件订阅"中添加订阅:
   - `im.message.receive_v1` - 接收消息
2. 设置请求地址: `http://your-domain.com/webhook`

#### 3.4 创建配置文件

```bash
cp config/config.example.py config/config.py
```

编辑 `config/config.py` 填入配置:

```python
# 飞书应用凭证
APP_ID = "your_app_id"
APP_SECRET = "your_app_secret"
VERIFICATION_TOKEN = "your_verification_token"
ENCRYPT_KEY = "your_encrypt_key"

# 需要启用机器人的群聊ID列表
CHAT_IDS = [
    "oc_xxxxx",  # 群聊1
    "oc_yyyyy",  # 群聊2
]
```

### 4. 运行机器人

```bash
python main.py
```

机器人将在 `http://0.0.0.0:8080` 启动。

### 5. 使用反向代理(可选)

建议使用 Nginx 或其他反向代理配置 HTTPS:

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://localhost:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 📖 使用指南

### 智能抽签

```bash
# 基本用法
/lottery [标题] [人数]

# 示例
/lottery 今日幸运儿 2
/lottery 本周值日生 1

# 查看历史
/lottery history
```

**特性:**
- 自动排除最近3次中奖者
- 从所有群成员中公平抽取
- 记录每次抽签结果

### 投票功能

```bash
# 创建投票
/vote [标题] [选项1|选项2|...]

# 示例
/vote 今晚吃什么? 火锅|烧烤|日料
/vote 周末团建去哪? 爬山|看电影|打球|密室逃脱

# 查看投票结果
/vote result [投票ID]

# 查看进行中的投票
/vote list

# 关闭投票
/vote close [投票ID]
```

**特性:**
- 支持最多10个选项
- 实时统计投票结果
- 显示投票进度条
- 显示投票人员(非匿名)

### 值日生管理

```bash
# 查看值日安排
/duty
/duty schedule
/duty schedule 14  # 查看未来14天

# 创建排班计划
/duty create [开始日期] [天数]
/duty create 2024-01-15 30  # 创建30天排班

# 值日打卡
/duty done

# 申请换班
/duty swap [日期] @用户
/duty swap 2024-01-20 @张三
```

**特性:**
- 自动轮换所有群成员
- 每天早上自动提醒值日生
- 记录值日完成情况
- 支持换班申请

### 请假管理

```bash
# 申请请假
/leave [开始日期] [结束日期] [原因]

# 示例
/leave 2024-01-15 2024-01-16 事假
/leave 2024-01-20 2024-01-20 病假

# 查看请假列表
/leave
/leave list

# 查看今日请假
/leave today

# 取消请假
/leave cancel [请假ID]
```

**特性:**
- 每天早上自动播报今日请假人员
- 防止重复请假
- 自动计算请假天数

### 生日管理

```bash
# 设置生日
/birthday set [月-日]
/birthday set 08-15

# 查看生日列表
/birthday list

# 查看今日生日
/birthday today

# 查看即将到来的生日
/birthday upcoming
/birthday upcoming 30  # 未来30天

# 删除生日
/birthday delete
```

**特性:**
- 生日当天自动发送祝福
- 按月份整理生日列表
- 提前提醒即将到来的生日

### 帮助信息

```bash
# 查看帮助
/help
```

## 🏗️ 项目结构

```
feishu-bot/
├── config/                 # 配置文件
│   ├── config.py          # 实际配置(需创建)
│   └── config.example.py  # 配置示例
├── core/                  # 核心模块
│   ├── bot.py            # 飞书API交互
│   └── message_handler.py # 消息路由处理
├── features/             # 功能模块
│   ├── lottery.py        # 抽签功能
│   ├── vote.py           # 投票功能
│   ├── duty.py           # 值日生管理
│   ├── leave.py          # 请假管理
│   └── birthday.py       # 生日祝福
├── storage/              # 数据存储
│   ├── database.py       # 数据库管理
│   └── models.py         # 数据模型
├── utils/                # 工具函数
│   └── helpers.py        # 辅助函数
├── data/                 # 数据文件目录(自动创建)
├── main.py              # 主程序入口
├── requirements.txt     # Python依赖
├── .gitignore          # Git忽略文件
└── README.md           # 项目文档
```

## 🔧 配置说明

### 功能开关

在 `config/config.py` 中可以控制各功能的开启/关闭:

```python
FEATURES = {
    "lottery": True,      # 智能抽签
    "vote": True,         # 投票功能
    "duty": True,         # 值日生管理
    "leave": True,        # 请假广播
    "birthday": True,     # 生日祝福
}
```

### 定时任务配置

```python
SCHEDULE_CONFIG = {
    "duty_reminder_time": "09:00",        # 值日生提醒时间
    "leave_broadcast_time": "09:30",     # 请假广播时间
    "birthday_greeting_time": "09:00",   # 生日祝福时间
}
```

### 功能参数配置

```python
# 抽签配置
LOTTERY_CONFIG = {
    "max_exclude_count": 3,  # 排除最近N次中奖者
    "enable_weight": True,   # 是否启用权重
}

# 投票配置
VOTE_CONFIG = {
    "default_duration": 3600,  # 默认投票时长(秒)
    "max_options": 10,         # 最多选项数
}

# 值日生配置
DUTY_CONFIG = {
    "advance_days": 1,  # 提前几天提醒
}
```

## 🔒 安全说明

1. **配置文件保护**: `config/config.py` 已添加到 `.gitignore`,不会被提交到版本控制
2. **签名验证**: 所有webhook请求都会验证飞书签名
3. **数据加密**: 支持飞书消息加密
4. **权限控制**: 某些操作(如关闭投票)仅限创建者

## 🐛 故障排查

### 机器人没有响应

1. 检查服务器是否正常运行: `curl http://localhost:8080/health`
2. 检查webhook地址是否配置正确
3. 查看日志输出是否有错误
4. 确认机器人已添加到群聊中

### 无法获取群成员

1. 确认已开启 `im:chat` 权限
2. 确认机器人在群聊中

### 定时任务不执行

1. 检查 `CHAT_IDS` 配置是否正确
2. 确认时区设置正确
3. 查看日志是否有错误

## 📝 开发说明

### 添加新功能

1. 在 `features/` 目录创建新的处理器
2. 在 `main.py` 中注册处理器
3. 更新 `core/message_handler.py` 的帮助信息

### 数据存储

项目使用简单的JSON文件存储数据,所有数据保存在 `data/` 目录:
- `users.json` - 用户信息
- `lottery.json` - 抽签记录
- `votes.json` - 投票数据
- `duty.json` - 值日安排
- `leave.json` - 请假记录
- `birthday.json` - 生日信息

如需使用数据库,可以替换 `storage/database.py` 实现。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request!

## 📄 许可证

MIT License

## 🙏 致谢

本项目由 Claude Code AI 协助开发完成。

---

**祝使用愉快! 如有问题欢迎反馈。** 🎉
