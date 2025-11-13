"""
智能抽签功能
"""
import random
from typing import List, Optional
from datetime import datetime
from core.bot import FeishuBot
from storage.database import Database
from storage.models import LotteryRecord
from utils.helpers import get_current_time, format_user_mention, build_card_message, build_markdown_element


class LotteryHandler:
    """抽签处理器"""

    def __init__(self, bot: FeishuBot, db: Database, config: dict):
        self.bot = bot
        self.db = db
        self.config = config

    def handle(self, chat_id: str, user_id: str, args: List[str], message_id: str) -> str:
        """
        处理抽签命令
        格式: /lottery [标题] [人数]
        """
        # 解析参数
        if len(args) < 2:
            return "❌ 格式错误！请使用: /lottery [标题] [人数]\n例如: /lottery 今日幸运儿 2"

        title = args[0]
        try:
            count = int(args[1])
            if count < 1:
                return "❌ 抽取人数必须大于0"
        except ValueError:
            return "❌ 人数必须是数字"

        # 获取群成员
        members = self.bot.get_chat_members(chat_id)
        if not members:
            return "❌ 获取群成员失败"

        # 过滤机器人和无效成员
        valid_members = []
        for member in members:
            member_id = member.get("member_id")
            member_type = member.get("member_id_type")

            # 只选择用户类型的成员
            if member_type == "open_id" and member_id:
                valid_members.append(member_id)

        if len(valid_members) < count:
            return f"❌ 群成员不足！当前可抽取成员: {len(valid_members)}人, 需要: {count}人"

        # 获取最近中奖记录(用于排除)
        exclude_members = self._get_recent_winners(chat_id)

        # 过滤排除的成员
        available_members = [m for m in valid_members if m not in exclude_members]

        # 如果排除后人数不足,则使用全部成员
        if len(available_members) < count:
            available_members = valid_members

        # 随机抽取
        winners = random.sample(available_members, count)

        # 保存抽签记录
        record = LotteryRecord(
            id=self.db.generate_id(),
            chat_id=chat_id,
            title=title,
            winner_ids=winners,
            participants=valid_members,
            creator_id=user_id,
            created_at=get_current_time()
        )
        self.db.add('lottery', record.to_dict())

        # 生成结果消息
        return self._build_result_message(title, winners, len(valid_members))

    def _get_recent_winners(self, chat_id: str) -> List[str]:
        """获取最近的中奖者(用于排除)"""
        max_exclude = self.config.get('max_exclude_count', 3)

        # 获取该群的抽签记录,按时间倒序
        records = self.db.find('lottery', {'chat_id': chat_id})
        records.sort(key=lambda x: x.get('created_at', ''), reverse=True)

        # 收集最近N次的中奖者
        excluded = set()
        for record in records[:max_exclude]:
            winners = record.get('winner_ids', [])
            excluded.update(winners)

        return list(excluded)

    def _build_result_message(self, title: str, winners: List[str], total: int) -> str:
        """构建抽签结果消息"""
        winner_mentions = [format_user_mention(user_id) for user_id in winners]

        result = f"🎉 抽签结果: {title}\n\n"
        result += f"📊 参与人数: {total}人\n"
        result += f"🎯 中签人数: {len(winners)}人\n\n"
        result += "🏆 中签名单:\n"

        for i, mention in enumerate(winner_mentions, 1):
            result += f"{i}. {mention}\n"

        result += f"\n恭喜以上同学! 🎊"

        return result

    def get_history(self, chat_id: str, limit: int = 10) -> str:
        """查看抽签历史"""
        records = self.db.find('lottery', {'chat_id': chat_id})

        if not records:
            return "📝 暂无抽签记录"

        # 按时间倒序
        records.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        records = records[:limit]

        result = f"📜 最近{len(records)}次抽签记录:\n\n"

        for i, record in enumerate(records, 1):
            title = record.get('title', '未命名')
            winners = record.get('winner_ids', [])
            created_at = record.get('created_at', '')

            # 格式化时间
            try:
                dt = datetime.fromisoformat(created_at)
                time_str = dt.strftime("%m-%d %H:%M")
            except:
                time_str = created_at

            result += f"{i}. [{time_str}] {title}\n"
            result += f"   中签: {len(winners)}人\n\n"

        return result
