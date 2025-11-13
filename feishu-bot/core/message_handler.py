"""
消息处理器
"""
from typing import Dict, Any, Optional
from core.bot import FeishuBot
from storage.database import Database
from utils.helpers import parse_command, format_user_mention


class MessageHandler:
    """消息处理器"""

    def __init__(self, bot: FeishuBot, db: Database):
        self.bot = bot
        self.db = db
        self.handlers = {}

    def register_handler(self, command: str, handler):
        """注册命令处理器"""
        self.handlers[command] = handler

    def handle_message(self, event: Dict[str, Any]) -> Optional[str]:
        """
        处理消息事件
        返回回复内容,如果不需要回复则返回None
        """
        try:
            # 提取消息信息
            message = event.get("message", {})
            chat_id = message.get("chat_id")
            message_id = message.get("message_id")
            message_type = message.get("message_type")
            content = message.get("content", "{}")

            # 只处理文本消息
            if message_type != "text":
                return None

            # 解析消息内容
            import json
            try:
                content_obj = json.loads(content)
                text = content_obj.get("text", "").strip()
            except:
                return None

            # 提取发送者信息
            sender = event.get("sender", {})
            sender_id = sender.get("sender_id", {})
            user_id = sender_id.get("open_id")

            # 解析命令
            if not text.startswith("/"):
                return None

            command, args = parse_command(text)

            # 查找并执行对应的处理器
            handler = self.handlers.get(command)
            if handler:
                return handler.handle(chat_id, user_id, args, message_id)
            else:
                return self._show_help()

        except Exception as e:
            print(f"Handle message error: {e}")
            return f"处理消息时出错: {str(e)}"

    def _show_help(self) -> str:
        """显示帮助信息"""
        help_text = """🤖 飞书群管理机器人使用指南

【抽签功能】
/lottery [标题] [人数] - 从群成员中随机抽签
  示例: /lottery 今日幸运儿 2

【投票功能】
/vote [标题] [选项1|选项2|...] - 创建投票
  示例: /vote 今晚吃什么? 火锅|烧烤|日料
/voteresult [投票ID] - 查看投票结果

【值日生管理】
/duty schedule - 查看值日安排
/duty swap [日期] [@用户] - 申请换班
/duty done - 值日打卡

【请假管理】
/leave [开始日期] [结束日期] [原因] - 申请请假
  示例: /leave 2024-01-15 2024-01-16 事假
/leave list - 查看请假列表

【生日管理】
/birthday set [日期] - 设置生日
  示例: /birthday set 08-15
/birthday list - 查看生日列表

/help - 显示此帮助信息
"""
        return help_text
