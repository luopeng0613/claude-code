"""
生日祝福功能
"""
from typing import List
from datetime import datetime
from core.bot import FeishuBot
from storage.database import Database
from storage.models import Birthday
from utils.helpers import format_user_mention


class BirthdayHandler:
    """生日处理器"""

    def __init__(self, bot: FeishuBot, db: Database, config: dict):
        self.bot = bot
        self.db = db
        self.config = config

    def handle(self, chat_id: str, user_id: str, args: List[str], message_id: str) -> str:
        """
        处理生日命令
        """
        if not args:
            return self.list_birthdays(chat_id)

        subcommand = args[0]

        if subcommand == "set":
            # 设置生日
            if len(args) < 2:
                return "❌ 格式错误！\n使用: /birthday set [月-日]\n例如: /birthday set 08-15"
            return self.set_birthday(chat_id, user_id, args[1])

        elif subcommand == "list":
            # 查看生日列表
            return self.list_birthdays(chat_id)

        elif subcommand == "today":
            # 查看今日生日
            return self.get_today_birthdays(chat_id)

        elif subcommand == "upcoming":
            # 查看即将到来的生日
            days = int(args[1]) if len(args) > 1 else 7
            return self.get_upcoming_birthdays(chat_id, days)

        elif subcommand == "delete":
            # 删除生日
            return self.delete_birthday(chat_id, user_id)

        else:
            return "❌ 未知命令\n可用命令: set, list, today, upcoming, delete"

    def set_birthday(self, chat_id: str, user_id: str, birthday_str: str) -> str:
        """设置生日"""
        # 解析生日日期
        try:
            # 尝试 MM-DD 格式
            datetime.strptime(birthday_str, "%m-%d")
            birthday = birthday_str
        except ValueError:
            try:
                # 尝试 M-D 格式
                dt = datetime.strptime(birthday_str, "%m-%d")
                birthday = dt.strftime("%m-%d")
            except ValueError:
                return "❌ 日期格式错误！请使用 MM-DD 格式，例如: 08-15"

        # 查找是否已设置生日
        existing = self.db.find('birthday', {'chat_id': chat_id, 'user_id': user_id})

        if existing:
            # 更新生日
            self.db.update('birthday', existing[0]['id'], {'birthday': birthday})
            return f"✅ 生日已更新为 {birthday}"
        else:
            # 创建新生日记录
            birthday_obj = Birthday(
                user_id=user_id,
                chat_id=chat_id,
                birthday=birthday,
                lunar=False,
                enabled=True
            )
            self.db.add('birthday', birthday_obj.to_dict())
            return f"✅ 生日设置成功！{birthday}"

    def delete_birthday(self, chat_id: str, user_id: str) -> str:
        """删除生日"""
        existing = self.db.find('birthday', {'chat_id': chat_id, 'user_id': user_id})

        if not existing:
            return "❌ 您还没有设置生日"

        self.db.delete('birthday', existing[0]['id'])
        return "✅ 生日信息已删除"

    def list_birthdays(self, chat_id: str) -> str:
        """列出所有生日"""
        birthdays = self.db.find('birthday', {'chat_id': chat_id, 'enabled': True})

        if not birthdays:
            return "📝 暂无生日信息\n使用 /birthday set MM-DD 设置生日"

        # 按月日排序
        birthdays.sort(key=lambda x: x.get('birthday', ''))

        result = "🎂 生日列表:\n\n"

        current_month = None
        for birthday in birthdays:
            user_id = birthday.get('user_id', '')
            birthday_str = birthday.get('birthday', '')

            # 解析月份
            try:
                month, day = birthday_str.split('-')
                month_int = int(month)

                # 显示月份标题
                if current_month != month_int:
                    current_month = month_int
                    result += f"\n📅 {month_int}月:\n"

                user_mention = format_user_mention(user_id)
                result += f"  {month}月{day}日 - {user_mention}\n"
            except:
                continue

        result += "\n💡 使用 /birthday upcoming 查看即将到来的生日"

        return result

    def get_today_birthdays(self, chat_id: str) -> str:
        """获取今日生日"""
        today = datetime.now()
        today_str = today.strftime("%m-%d")

        birthdays = self.db.find('birthday', {
            'chat_id': chat_id,
            'birthday': today_str,
            'enabled': True
        })

        if not birthdays:
            return "📝 今天没有人过生日"

        result = "🎉 今日寿星:\n\n"

        for birthday in birthdays:
            user_id = birthday.get('user_id', '')
            user_mention = format_user_mention(user_id)
            result += f"🎂 {user_mention}\n"

        result += "\n生日快乐！🎊"

        return result

    def get_upcoming_birthdays(self, chat_id: str, days: int = 7) -> str:
        """获取即将到来的生日"""
        all_birthdays = self.db.find('birthday', {'chat_id': chat_id, 'enabled': True})

        if not all_birthdays:
            return "📝 暂无生日信息"

        today = datetime.now()
        upcoming = []

        for birthday in all_birthdays:
            user_id = birthday.get('user_id', '')
            birthday_str = birthday.get('birthday', '')

            try:
                month, day = map(int, birthday_str.split('-'))
                # 计算今年的生日
                birthday_date = datetime(today.year, month, day)

                # 如果今年的生日已过,计算明年的
                if birthday_date < today:
                    birthday_date = datetime(today.year + 1, month, day)

                # 计算距离天数
                days_until = (birthday_date - today).days

                if 0 <= days_until <= days:
                    upcoming.append({
                        'user_id': user_id,
                        'birthday': birthday_str,
                        'days_until': days_until
                    })
            except:
                continue

        if not upcoming:
            return f"📝 未来{days}天内没有人过生日"

        # 按天数排序
        upcoming.sort(key=lambda x: x['days_until'])

        result = f"🎈 未来{days}天的生日:\n\n"

        for item in upcoming:
            user_id = item['user_id']
            birthday_str = item['birthday']
            days_until = item['days_until']

            user_mention = format_user_mention(user_id)

            if days_until == 0:
                result += f"🎂 今天: {user_mention} ({birthday_str})\n"
            elif days_until == 1:
                result += f"📅 明天: {user_mention} ({birthday_str})\n"
            else:
                result += f"📅 {days_until}天后: {user_mention} ({birthday_str})\n"

        return result

    def send_birthday_greeting(self, chat_id: str) -> bool:
        """发送生日祝福"""
        today = datetime.now()
        today_str = today.strftime("%m-%d")

        birthdays = self.db.find('birthday', {
            'chat_id': chat_id,
            'birthday': today_str,
            'enabled': True
        })

        if not birthdays:
            return False

        # 生成祝福消息
        messages = [
            "🎉🎂 今天是个特别的日子！",
            "让我们一起为寿星送上最真挚的祝福：\n"
        ]

        for birthday in birthdays:
            user_id = birthday.get('user_id', '')
            user_mention = format_user_mention(user_id)
            messages.append(f"🎈 {user_mention}")

        messages.extend([
            "\n生日快乐！🎊",
            "愿你的每一天都充满欢笑和阳光！✨",
            "祝你心想事成，万事如意！🌟"
        ])

        message = "\n".join(messages)

        return self.bot.send_text_message(chat_id, message)
