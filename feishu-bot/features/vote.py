"""
投票功能
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from core.bot import FeishuBot
from storage.database import Database
from storage.models import Vote
from utils.helpers import get_current_time, format_user_mention


class VoteHandler:
    """投票处理器"""

    def __init__(self, bot: FeishuBot, db: Database, config: dict):
        self.bot = bot
        self.db = db
        self.config = config

    def handle(self, chat_id: str, user_id: str, args: List[str], message_id: str) -> str:
        """
        处理投票命令
        格式: /vote [标题] [选项1|选项2|...]
        """
        # 子命令
        if args and args[0] == "result":
            if len(args) < 2:
                return "❌ 请指定投票ID\n使用: /vote result [投票ID]"
            return self.show_result(args[1])

        if args and args[0] == "close":
            if len(args) < 2:
                return "❌ 请指定投票ID\n使用: /vote close [投票ID]"
            return self.close_vote(args[1], user_id)

        if args and args[0] == "list":
            return self.list_votes(chat_id)

        # 创建投票
        if len(args) < 2:
            return "❌ 格式错误！\n使用: /vote [标题] [选项1|选项2|...]\n例如: /vote 今晚吃什么? 火锅|烧烤|日料"

        title = args[0]
        options_str = " ".join(args[1:])
        options = [opt.strip() for opt in options_str.split("|") if opt.strip()]

        if len(options) < 2:
            return "❌ 至少需要2个选项！选项之间用 | 分隔"

        max_options = self.config.get('max_options', 10)
        if len(options) > max_options:
            return f"❌ 选项过多！最多支持{max_options}个选项"

        # 创建投票
        vote = Vote(
            id=self.db.generate_id(),
            chat_id=chat_id,
            title=title,
            options=options,
            votes={},
            creator_id=user_id,
            created_at=get_current_time(),
            is_anonymous=False,
            is_closed=False
        )

        self.db.add('votes', vote.to_dict())

        # 返回投票信息
        return self._build_vote_message(vote)

    def cast_vote(self, vote_id: str, user_id: str, option_index: int) -> str:
        """投票"""
        vote_data = self.db.get('votes', vote_id)
        if not vote_data:
            return "❌ 投票不存在"

        if vote_data.get('is_closed'):
            return "❌ 投票已关闭"

        options = vote_data.get('options', [])
        if option_index < 0 or option_index >= len(options):
            return "❌ 选项不存在"

        # 检查用户是否已投票
        votes = vote_data.get('votes', {})
        for opt_idx, voters in votes.items():
            if user_id in voters:
                return "❌ 您已经投过票了"

        # 添加投票
        option_key = str(option_index)
        if option_key not in votes:
            votes[option_key] = []
        votes[option_key].append(user_id)

        # 更新数据库
        self.db.update('votes', vote_id, {'votes': votes})

        return f"✅ 投票成功！您选择了: {options[option_index]}"

    def show_result(self, vote_id: str) -> str:
        """显示投票结果"""
        vote_data = self.db.get('votes', vote_id)
        if not vote_data:
            return "❌ 投票不存在"

        title = vote_data.get('title', '未命名')
        options = vote_data.get('options', [])
        votes = vote_data.get('votes', {})
        is_closed = vote_data.get('is_closed', False)
        is_anonymous = vote_data.get('is_anonymous', False)

        # 统计票数
        total_votes = sum(len(voters) for voters in votes.values())

        result = f"📊 投票结果: {title}\n"
        if is_closed:
            result += "🔒 (已关闭)\n"
        result += f"\n总票数: {total_votes}\n\n"

        # 按票数排序
        vote_counts = []
        for i, option in enumerate(options):
            count = len(votes.get(str(i), []))
            vote_counts.append((i, option, count))

        vote_counts.sort(key=lambda x: x[2], reverse=True)

        # 显示结果
        for rank, (idx, option, count) in enumerate(vote_counts, 1):
            percentage = (count / total_votes * 100) if total_votes > 0 else 0
            bar = "█" * int(percentage / 5)

            result += f"{rank}. {option}\n"
            result += f"   {count}票 ({percentage:.1f}%) {bar}\n"

            # 如果不是匿名投票,显示投票者
            if not is_anonymous and count > 0:
                voters = votes.get(str(idx), [])
                voter_mentions = [format_user_mention(uid) for uid in voters]
                result += f"   投票者: {' '.join(voter_mentions)}\n"

            result += "\n"

        result += f"投票ID: {vote_id[:8]}"

        return result

    def close_vote(self, vote_id: str, user_id: str) -> str:
        """关闭投票"""
        vote_data = self.db.get('votes', vote_id)
        if not vote_data:
            return "❌ 投票不存在"

        # 检查权限(只有创建者可以关闭)
        if vote_data.get('creator_id') != user_id:
            return "❌ 只有创建者可以关闭投票"

        if vote_data.get('is_closed'):
            return "❌ 投票已经关闭了"

        # 关闭投票
        self.db.update('votes', vote_id, {'is_closed': True})

        return f"✅ 投票已关闭\n\n{self.show_result(vote_id)}"

    def list_votes(self, chat_id: str) -> str:
        """列出进行中的投票"""
        votes = self.db.find('votes', {'chat_id': chat_id, 'is_closed': False})

        if not votes:
            return "📝 当前没有进行中的投票"

        result = "📋 进行中的投票:\n\n"

        for i, vote in enumerate(votes, 1):
            title = vote.get('title', '未命名')
            vote_id = vote.get('id', '')
            options = vote.get('options', [])
            votes_data = vote.get('votes', {})
            total = sum(len(v) for v in votes_data.values())

            result += f"{i}. {title}\n"
            result += f"   选项数: {len(options)} | 已投票: {total}人\n"
            result += f"   ID: {vote_id[:8]}\n\n"

        result += "使用 /vote result [ID] 查看详细结果"

        return result

    def _build_vote_message(self, vote: Vote) -> str:
        """构建投票消息"""
        result = f"📮 新投票: {vote.title}\n\n"

        for i, option in enumerate(vote.options):
            result += f"{i + 1}. {option}\n"

        result += f"\n投票ID: {vote.id[:8]}\n"
        result += "\n💡 投票方式:\n"
        result += f"回复数字 1-{len(vote.options)} 进行投票\n"
        result += f"或使用: /vote result {vote.id[:8]} 查看结果"

        return result
