"""
飞书机器人API交互核心
"""
import requests
import time
from typing import Dict, Any, Optional


class FeishuBot:
    """飞书机器人"""

    def __init__(self, app_id: str, app_secret: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.tenant_access_token = None
        self.token_expire_time = 0

    def get_tenant_access_token(self) -> Optional[str]:
        """获取tenant_access_token"""
        # 如果token未过期，直接返回
        if self.tenant_access_token and time.time() < self.token_expire_time:
            return self.tenant_access_token

        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
        headers = {"Content-Type": "application/json"}
        data = {
            "app_id": self.app_id,
            "app_secret": self.app_secret
        }

        try:
            response = requests.post(url, json=data, headers=headers)
            result = response.json()

            if result.get("code") == 0:
                self.tenant_access_token = result.get("tenant_access_token")
                # 提前5分钟过期
                self.token_expire_time = time.time() + result.get("expire", 7200) - 300
                return self.tenant_access_token
            else:
                print(f"Get token error: {result}")
                return None
        except Exception as e:
            print(f"Get token exception: {e}")
            return None

    def send_message(self, receive_id_type: str, receive_id: str, msg_type: str, content: Dict) -> bool:
        """
        发送消息
        :param receive_id_type: open_id, user_id, union_id, email, chat_id
        :param receive_id: 接收者ID
        :param msg_type: text, post, image, interactive等
        :param content: 消息内容
        """
        token = self.get_tenant_access_token()
        if not token:
            return False

        url = "https://open.feishu.cn/open-apis/im/v1/messages"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        params = {"receive_id_type": receive_id_type}
        data = {
            "receive_id": receive_id,
            "msg_type": msg_type,
            "content": content if isinstance(content, str) else str(content)
        }

        try:
            response = requests.post(url, params=params, json=data, headers=headers)
            result = response.json()

            if result.get("code") == 0:
                return True
            else:
                print(f"Send message error: {result}")
                return False
        except Exception as e:
            print(f"Send message exception: {e}")
            return False

    def send_text_message(self, chat_id: str, text: str) -> bool:
        """发送文本消息到群聊"""
        content = {"text": text}
        return self.send_message("chat_id", chat_id, "text", content)

    def send_card_message(self, chat_id: str, card: Dict) -> bool:
        """发送卡片消息到群聊"""
        import json
        content = json.dumps(card)
        return self.send_message("chat_id", chat_id, "interactive", content)

    def reply_message(self, message_id: str, content: Dict, msg_type: str = "text") -> bool:
        """回复消息"""
        token = self.get_tenant_access_token()
        if not token:
            return False

        url = f"https://open.feishu.cn/open-apis/im/v1/messages/{message_id}/reply"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        data = {
            "msg_type": msg_type,
            "content": content if isinstance(content, str) else str(content)
        }

        try:
            response = requests.post(url, json=data, headers=headers)
            result = response.json()

            if result.get("code") == 0:
                return True
            else:
                print(f"Reply message error: {result}")
                return False
        except Exception as e:
            print(f"Reply message exception: {e}")
            return False

    def get_chat_members(self, chat_id: str) -> list:
        """获取群成员列表"""
        token = self.get_tenant_access_token()
        if not token:
            return []

        url = f"https://open.feishu.cn/open-apis/im/v1/chats/{chat_id}/members"
        headers = {
            "Authorization": f"Bearer {token}",
        }

        params = {"page_size": 100}
        members = []

        try:
            while True:
                response = requests.get(url, params=params, headers=headers)
                result = response.json()

                if result.get("code") == 0:
                    data = result.get("data", {})
                    items = data.get("items", [])
                    members.extend(items)

                    # 检查是否有下一页
                    if not data.get("has_more"):
                        break
                    params["page_token"] = data.get("page_token")
                else:
                    print(f"Get chat members error: {result}")
                    break

            return members
        except Exception as e:
            print(f"Get chat members exception: {e}")
            return []

    def get_user_info(self, user_id: str, user_id_type: str = "open_id") -> Optional[Dict]:
        """获取用户信息"""
        token = self.get_tenant_access_token()
        if not token:
            return None

        url = f"https://open.feishu.cn/open-apis/contact/v3/users/{user_id}"
        headers = {
            "Authorization": f"Bearer {token}",
        }

        params = {"user_id_type": user_id_type}

        try:
            response = requests.get(url, params=params, headers=headers)
            result = response.json()

            if result.get("code") == 0:
                return result.get("data", {}).get("user")
            else:
                print(f"Get user info error: {result}")
                return None
        except Exception as e:
            print(f"Get user info exception: {e}")
            return None
