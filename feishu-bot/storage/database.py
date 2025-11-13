"""
数据存储管理
使用JSON文件存储数据
"""
import json
import os
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid


class Database:
    """简单的JSON数据库"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

        # 各个数据文件路径
        self.files = {
            'users': os.path.join(data_dir, 'users.json'),
            'lottery': os.path.join(data_dir, 'lottery.json'),
            'votes': os.path.join(data_dir, 'votes.json'),
            'duty': os.path.join(data_dir, 'duty.json'),
            'leave': os.path.join(data_dir, 'leave.json'),
            'birthday': os.path.join(data_dir, 'birthday.json'),
        }

        # 初始化所有文件
        for file_path in self.files.values():
            if not os.path.exists(file_path):
                self._save_file(file_path, [])

    def _load_file(self, file_path: str) -> List[Dict]:
        """加载JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return []

    def _save_file(self, file_path: str, data: List[Dict]):
        """保存JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving {file_path}: {e}")

    def generate_id(self) -> str:
        """生成唯一ID"""
        return str(uuid.uuid4())

    # ===== 通用CRUD操作 =====

    def add(self, collection: str, data: Dict) -> str:
        """添加数据"""
        file_path = self.files.get(collection)
        if not file_path:
            raise ValueError(f"Unknown collection: {collection}")

        items = self._load_file(file_path)
        if 'id' not in data:
            data['id'] = self.generate_id()
        items.append(data)
        self._save_file(file_path, items)
        return data['id']

    def get(self, collection: str, id: str) -> Optional[Dict]:
        """获取单条数据"""
        file_path = self.files.get(collection)
        if not file_path:
            return None

        items = self._load_file(file_path)
        for item in items:
            if item.get('id') == id:
                return item
        return None

    def find(self, collection: str, query: Dict) -> List[Dict]:
        """查询数据"""
        file_path = self.files.get(collection)
        if not file_path:
            return []

        items = self._load_file(file_path)
        results = []

        for item in items:
            match = True
            for key, value in query.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                results.append(item)

        return results

    def update(self, collection: str, id: str, data: Dict) -> bool:
        """更新数据"""
        file_path = self.files.get(collection)
        if not file_path:
            return False

        items = self._load_file(file_path)
        for i, item in enumerate(items):
            if item.get('id') == id:
                items[i].update(data)
                self._save_file(file_path, items)
                return True
        return False

    def delete(self, collection: str, id: str) -> bool:
        """删除数据"""
        file_path = self.files.get(collection)
        if not file_path:
            return False

        items = self._load_file(file_path)
        new_items = [item for item in items if item.get('id') != id]

        if len(new_items) < len(items):
            self._save_file(file_path, new_items)
            return True
        return False

    def get_all(self, collection: str) -> List[Dict]:
        """获取所有数据"""
        file_path = self.files.get(collection)
        if not file_path:
            return []
        return self._load_file(file_path)
