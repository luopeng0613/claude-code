"""
数据模型定义
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class User:
    """用户模型"""
    user_id: str
    name: str
    open_id: str
    avatar: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LotteryRecord:
    """抽签记录"""
    id: str
    chat_id: str
    title: str
    winner_ids: List[str]
    participants: List[str]
    creator_id: str
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Vote:
    """投票"""
    id: str
    chat_id: str
    title: str
    options: List[str]
    votes: Dict[str, List[str]]  # option_index -> [user_id, ...]
    creator_id: str
    created_at: str
    deadline: Optional[str] = None
    is_anonymous: bool = False
    is_closed: bool = False

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class DutySchedule:
    """值日生排班"""
    id: str
    chat_id: str
    date: str  # YYYY-MM-DD
    user_id: str
    is_completed: bool = False
    completed_at: Optional[str] = None
    swapped_from: Optional[str] = None  # 换班来源用户ID

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class LeaveRequest:
    """请假申请"""
    id: str
    chat_id: str
    user_id: str
    start_date: str  # YYYY-MM-DD
    end_date: str    # YYYY-MM-DD
    reason: str
    created_at: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Birthday:
    """生日信息"""
    user_id: str
    chat_id: str
    birthday: str  # MM-DD
    lunar: bool = False  # 是否农历
    enabled: bool = True

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
