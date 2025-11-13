"""
工具函数
"""
import hashlib
import hmac
import base64
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad


def verify_signature(timestamp: str, nonce: str, encrypt: str, signature: str, token: str) -> bool:
    """验证飞书请求签名"""
    to_sign = f"{timestamp}{nonce}{encrypt}{token}"
    calculated_signature = hashlib.sha256(to_sign.encode()).hexdigest()
    return signature == calculated_signature


def decrypt_data(encrypt_key: str, encrypt_data: str) -> Optional[str]:
    """解密飞书加密数据"""
    try:
        key = base64.b64decode(encrypt_key)
        encrypted = base64.b64decode(encrypt_data)

        cipher = AES.new(key, AES.MODE_CBC, iv=key[:16])
        decrypted = unpad(cipher.decrypt(encrypted), AES.block_size)

        return decrypted.decode('utf-8')
    except Exception as e:
        print(f"Decrypt error: {e}")
        return None


def parse_command(text: str) -> tuple[str, list[str]]:
    """
    解析命令
    例如: "/lottery 抽取幸运儿 3" -> ("lottery", ["抽取幸运儿", "3"])
    """
    parts = text.strip().split()
    if not parts:
        return "", []

    command = parts[0].lstrip('/')
    args = parts[1:]
    return command, args


def build_text_message(text: str) -> Dict[str, Any]:
    """构建文本消息"""
    return {
        "msg_type": "text",
        "content": {
            "text": text
        }
    }


def build_card_message(title: str, elements: list) -> Dict[str, Any]:
    """构建卡片消息"""
    return {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": title
                }
            },
            "elements": elements
        }
    }


def build_markdown_element(content: str) -> Dict[str, Any]:
    """构建Markdown元素"""
    return {
        "tag": "markdown",
        "content": content
    }


def build_button_element(text: str, value: Dict[str, Any]) -> Dict[str, Any]:
    """构建按钮元素"""
    return {
        "tag": "button",
        "text": {
            "tag": "plain_text",
            "content": text
        },
        "value": value
    }


def build_action_element(actions: list) -> Dict[str, Any]:
    """构建操作区域元素"""
    return {
        "tag": "action",
        "actions": actions
    }


def format_user_mention(user_id: str) -> str:
    """格式化用户@mention"""
    return f"<at user_id=\"{user_id}\"></at>"


def get_current_time() -> str:
    """获取当前时间字符串"""
    return datetime.now().isoformat()


def get_current_date() -> str:
    """获取当前日期字符串 YYYY-MM-DD"""
    return datetime.now().strftime("%Y-%m-%d")


def parse_date(date_str: str) -> Optional[datetime]:
    """解析日期字符串"""
    formats = ["%Y-%m-%d", "%Y/%m/%d", "%m-%d", "%m/%d"]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def is_today(date_str: str) -> bool:
    """判断是否是今天"""
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        today = datetime.now().date()
        return date.date() == today
    except:
        return False


def get_date_range(start_date: str, end_date: str) -> list[str]:
    """获取日期范围"""
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        dates = []
        current = start
        while current <= end:
            dates.append(current.strftime("%Y-%m-%d"))
            current += timedelta(days=1)

        return dates
    except:
        return []


def format_duration(seconds: int) -> str:
    """格式化时长"""
    if seconds < 60:
        return f"{seconds}秒"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}分钟"
    else:
        hours = seconds // 3600
        return f"{hours}小时"
