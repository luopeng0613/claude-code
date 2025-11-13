"""
飞书机器人配置文件示例
使用时请复制为 config.py 并填入真实的配置信息
"""

# 飞书应用凭证
APP_ID = "your_app_id"
APP_SECRET = "your_app_secret"

# 飞书机器人验证令牌和加密密钥
VERIFICATION_TOKEN = "your_verification_token"
ENCRYPT_KEY = "your_encrypt_key"

# 服务器配置
HOST = "0.0.0.0"
PORT = 8080

# 数据存储路径
DATA_DIR = "./data"

# 功能开关
FEATURES = {
    "lottery": True,      # 智能抽签
    "vote": True,         # 投票功能
    "duty": True,         # 值日生管理
    "leave": True,        # 请假广播
    "birthday": True,     # 生日祝福
}

# 定时任务配置
SCHEDULE_CONFIG = {
    "duty_reminder_time": "09:00",        # 值日生提醒时间
    "leave_broadcast_time": "09:30",     # 请假广播时间
    "birthday_greeting_time": "09:00",   # 生日祝福时间
}

# 抽签配置
LOTTERY_CONFIG = {
    "max_exclude_count": 3,  # 最多排除最近N次中签的人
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
