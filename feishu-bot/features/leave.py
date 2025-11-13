"""
请假管理功能
"""
from typing import List
from datetime import datetime, timedelta
from core.bot import FeishuBot
from storage.database import Database
from storage.models import LeaveRequest
from utils.helpers import get_current_time, get_current_date, format_user_mention, parse_date, get_date_range


class LeaveHandler:
    """请假处理器"""

    def __init__(self, bot: FeishuBot, db: Database, config: dict):
        self.bot = bot
        self.db = db
        self.config = config

    def handle(self, chat_id: str, user_id: str, args: List[str], message_id: str) -> str:
        """
        处理请假命令
        格式: /leave [开始日期] [结束日期] [原因]
        """
        if not args:
            return self.list_leaves(chat_id)

        # 子命令
        if args[0] == "list":
            return self.list_leaves(chat_id)

        if args[0] == "today":
            return self.get_today_leaves(chat_id)

        if args[0] == "cancel":
            if len(args) < 2:
                return "❌ 请指定请假ID\n使用: /leave cancel [ID]"
            return self.cancel_leave(args[1], user_id)

        # 申请请假
        if len(args) < 3:
            return "❌ 格式错误！\n使用: /leave [开始日期] [结束日期] [原因]\n例如: /leave 2024-01-15 2024-01-16 事假"

        start_date_str = args[0]
        end_date_str = args[1]
        reason = " ".join(args[2:])

        return self.create_leave(chat_id, user_id, start_date_str, end_date_str, reason)

    def create_leave(self, chat_id: str, user_id: str, start_date_str: str,
                     end_date_str: str, reason: str) -> str:
        """创建请假申请"""
        # 解析日期
        start_date = parse_date(start_date_str)
        end_date = parse_date(end_date_str)

        if not start_date or not end_date:
            return "❌ 日期格式错误！请使用 YYYY-MM-DD 格式"

        # 验证日期范围
        if end_date < start_date:
            return "❌ 结束日期不能早于开始日期"

        # 计算请假天数
        days = (end_date - start_date).days + 1
        if days > 365:
            return "❌ 请假天数不能超过365天"

        # 格式化日期
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        # 检查是否有重复请假
        existing_leaves = self.db.find('leave', {'chat_id': chat_id, 'user_id': user_id})
        for leave in existing_leaves:
            if self._is_date_overlap(start_str, end_str,
                                     leave.get('start_date'), leave.get('end_date')):
                return "❌ 您在此期间已有请假记录"

        # 创建请假记录
        leave = LeaveRequest(
            id=self.db.generate_id(),
            chat_id=chat_id,
            user_id=user_id,
            start_date=start_str,
            end_date=end_str,
            reason=reason,
            created_at=get_current_time()
        )

        self.db.add('leave', leave.to_dict())

        user_mention = format_user_mention(user_id)
        result = f"✅ 请假申请成功！\n\n"
        result += f"👤 请假人: {user_mention}\n"
        result += f"📅 开始日期: {start_str}\n"
        result += f"📅 结束日期: {end_str}\n"
        result += f"📝 请假天数: {days}天\n"
        result += f"💬 请假原因: {reason}\n"
        result += f"\n请假ID: {leave.id[:8]}"

        return result

    def list_leaves(self, chat_id: str, days: int = 30) -> str:
        """列出最近的请假记录"""
        today = datetime.now().date()
        all_leaves = self.db.find('leave', {'chat_id': chat_id})

        # 过滤最近的请假
        recent_leaves = []
        for leave in all_leaves:
            end_date = datetime.strptime(leave.get('end_date'), "%Y-%m-%d").date()
            # 只显示未结束的请假
            if end_date >= today:
                recent_leaves.append(leave)

        if not recent_leaves:
            return "📝 最近没有请假记录"

        # 按开始日期排序
        recent_leaves.sort(key=lambda x: x.get('start_date'))

        result = "📋 请假记录:\n\n"

        for i, leave in enumerate(recent_leaves, 1):
            user_id = leave.get('user_id', '')
            start_date = leave.get('start_date', '')
            end_date = leave.get('end_date', '')
            reason = leave.get('reason', '')
            leave_id = leave.get('id', '')

            # 计算天数
            try:
                start = datetime.strptime(start_date, "%Y-%m-%d")
                end = datetime.strptime(end_date, "%Y-%m-%d")
                days = (end - start).days + 1
            except:
                days = 1

            user_mention = format_user_mention(user_id)

            result += f"{i}. {user_mention}\n"
            result += f"   📅 {start_date} ~ {end_date} ({days}天)\n"
            result += f"   💬 {reason}\n"
            result += f"   ID: {leave_id[:8]}\n\n"

        return result

    def get_today_leaves(self, chat_id: str) -> str:
        """获取今日请假人员"""
        today = get_current_date()
        all_leaves = self.db.find('leave', {'chat_id': chat_id})

        # 筛选今天请假的人
        today_leaves = []
        for leave in all_leaves:
            start_date = leave.get('start_date', '')
            end_date = leave.get('end_date', '')

            if start_date <= today <= end_date:
                today_leaves.append(leave)

        if not today_leaves:
            return "✅ 今天无人请假，全员在岗！"

        result = f"📢 今日请假人员 ({len(today_leaves)}人):\n\n"

        for i, leave in enumerate(today_leaves, 1):
            user_id = leave.get('user_id', '')
            reason = leave.get('reason', '')
            start_date = leave.get('start_date', '')
            end_date = leave.get('end_date', '')

            user_mention = format_user_mention(user_id)

            result += f"{i}. {user_mention}\n"
            result += f"   📅 {start_date} ~ {end_date}\n"
            result += f"   💬 {reason}\n\n"

        return result

    def cancel_leave(self, leave_id: str, user_id: str) -> str:
        """取消请假"""
        leave = self.db.get('leave', leave_id)

        if not leave:
            return "❌ 请假记录不存在"

        # 检查权限
        if leave.get('user_id') != user_id:
            return "❌ 只能取消自己的请假"

        # 删除请假记录
        self.db.delete('leave', leave_id)

        return "✅ 请假已取消"

    def send_daily_broadcast(self, chat_id: str) -> bool:
        """发送每日请假广播"""
        message = self.get_today_leaves(chat_id)

        # 只有在有人请假时才发送
        if "无人请假" in message:
            return True  # 不发送但返回成功

        message = "🌅 早安！今日考勤播报\n\n" + message

        return self.bot.send_text_message(chat_id, message)

    def _is_date_overlap(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """检查两个日期范围是否重叠"""
        return not (end1 < start2 or end2 < start1)
