"""
值日生管理功能
"""
from typing import List, Optional
from datetime import datetime, timedelta
from core.bot import FeishuBot
from storage.database import Database
from storage.models import DutySchedule
from utils.helpers import get_current_time, get_current_date, format_user_mention, parse_date


class DutyHandler:
    """值日生处理器"""

    def __init__(self, bot: FeishuBot, db: Database, config: dict):
        self.bot = bot
        self.db = db
        self.config = config

    def handle(self, chat_id: str, user_id: str, args: List[str], message_id: str) -> str:
        """
        处理值日生命令
        """
        if not args:
            return self.show_schedule(chat_id)

        subcommand = args[0]

        if subcommand == "schedule":
            # 查看排班
            days = int(args[1]) if len(args) > 1 else 7
            return self.show_schedule(chat_id, days)

        elif subcommand == "create":
            # 创建排班计划
            return self.create_schedule(chat_id, args[1:])

        elif subcommand == "done":
            # 值日打卡
            return self.mark_done(chat_id, user_id)

        elif subcommand == "swap":
            # 换班
            if len(args) < 3:
                return "❌ 格式错误！\n使用: /duty swap [日期] [@用户]"
            return self.swap_duty(chat_id, user_id, args[1], args[2])

        else:
            return "❌ 未知命令\n可用命令: schedule, create, done, swap"

    def create_schedule(self, chat_id: str, args: List[str]) -> str:
        """
        创建值日排班
        格式: /duty create [开始日期] [天数]
        """
        if len(args) < 2:
            return "❌ 格式错误！\n使用: /duty create [开始日期] [天数]\n例如: /duty create 2024-01-15 30"

        start_date_str = args[0]
        try:
            days = int(args[1])
            if days < 1 or days > 365:
                return "❌ 天数必须在1-365之间"
        except ValueError:
            return "❌ 天数必须是数字"

        # 解析开始日期
        start_date = parse_date(start_date_str)
        if not start_date:
            return "❌ 日期格式错误！请使用 YYYY-MM-DD 格式"

        # 获取群成员
        members = self.bot.get_chat_members(chat_id)
        valid_members = []
        for member in members:
            if member.get("member_id_type") == "open_id":
                valid_members.append(member.get("member_id"))

        if not valid_members:
            return "❌ 获取群成员失败"

        # 生成排班计划
        created_count = 0
        current_date = start_date
        member_index = 0

        for _ in range(days):
            date_str = current_date.strftime("%Y-%m-%d")

            # 检查是否已有排班
            existing = self.db.find('duty', {'chat_id': chat_id, 'date': date_str})
            if not existing:
                # 创建排班
                schedule = DutySchedule(
                    id=self.db.generate_id(),
                    chat_id=chat_id,
                    date=date_str,
                    user_id=valid_members[member_index],
                    is_completed=False
                )
                self.db.add('duty', schedule.to_dict())
                created_count += 1

            # 轮换成员
            member_index = (member_index + 1) % len(valid_members)
            current_date += timedelta(days=1)

        return f"✅ 排班计划创建成功！\n共创建 {created_count} 天的排班\n使用 /duty schedule 查看"

    def show_schedule(self, chat_id: str, days: int = 7) -> str:
        """显示值日排班"""
        today = datetime.now().date()
        schedules = []

        for i in range(days):
            date = today + timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")

            schedule = self.db.find('duty', {'chat_id': chat_id, 'date': date_str})
            if schedule:
                schedules.append(schedule[0])

        if not schedules:
            return "📝 暂无值日安排\n使用 /duty create 创建排班计划"

        result = f"📅 值日安排 (未来{days}天):\n\n"

        for schedule in schedules:
            date_str = schedule.get('date', '')
            user_id = schedule.get('user_id', '')
            is_completed = schedule.get('is_completed', False)
            swapped_from = schedule.get('swapped_from')

            # 格式化日期
            try:
                date = datetime.strptime(date_str, "%Y-%m-%d")
                weekday = ["一", "二", "三", "四", "五", "六", "日"][date.weekday()]
                date_display = f"{date.month}月{date.day}日 周{weekday}"
            except:
                date_display = date_str

            status = "✅" if is_completed else "⏳"
            user_mention = format_user_mention(user_id)

            result += f"{status} {date_display}: {user_mention}"

            if swapped_from:
                result += f" (与 {format_user_mention(swapped_from)} 换班)"

            result += "\n"

        result += "\n💡 使用 /duty done 完成值日打卡"

        return result

    def mark_done(self, chat_id: str, user_id: str) -> str:
        """值日打卡"""
        today = get_current_date()

        # 查找今天的值日安排
        schedules = self.db.find('duty', {'chat_id': chat_id, 'date': today})

        if not schedules:
            return "❌ 今天没有值日安排"

        schedule = schedules[0]

        # 检查是否是值日生本人
        if schedule.get('user_id') != user_id:
            duty_user = format_user_mention(schedule.get('user_id'))
            return f"❌ 今天的值日生是 {duty_user}"

        # 检查是否已完成
        if schedule.get('is_completed'):
            return "✅ 今天的值日已经完成了"

        # 标记完成
        self.db.update('duty', schedule['id'], {
            'is_completed': True,
            'completed_at': get_current_time()
        })

        return "🎉 值日打卡成功！辛苦啦！"

    def swap_duty(self, chat_id: str, user_id: str, date_str: str, target_user: str) -> str:
        """换班"""
        # 解析日期
        date = parse_date(date_str)
        if not date:
            return "❌ 日期格式错误！"

        date_formatted = date.strftime("%Y-%m-%d")

        # 查找指定日期的值日安排
        schedules = self.db.find('duty', {'chat_id': chat_id, 'date': date_formatted})

        if not schedules:
            return f"❌ {date_formatted} 没有值日安排"

        schedule = schedules[0]

        # 检查是否是值日生本人
        if schedule.get('user_id') != user_id:
            return "❌ 只能换自己的值日"

        # 提取目标用户ID (从mention格式中提取)
        # 简化处理,假设target_user就是user_id
        # 实际应该从@mention中提取
        target_user_id = target_user.strip('@')

        # 更新值日安排
        self.db.update('duty', schedule['id'], {
            'user_id': target_user_id,
            'swapped_from': user_id
        })

        target_mention = format_user_mention(target_user_id)
        return f"✅ 换班成功！{date_formatted} 的值日生已更改为 {target_mention}"

    def send_daily_reminder(self, chat_id: str) -> bool:
        """发送每日值日提醒"""
        today = get_current_date()

        schedules = self.db.find('duty', {'chat_id': chat_id, 'date': today})

        if not schedules:
            return False

        schedule = schedules[0]
        user_id = schedule.get('user_id')

        if schedule.get('is_completed'):
            return False

        # 发送提醒
        user_mention = format_user_mention(user_id)
        message = f"📢 值日提醒\n\n{user_mention} 今天轮到你值日啦！\n\n完成后请使用 /duty done 打卡"

        return self.bot.send_text_message(chat_id, message)
