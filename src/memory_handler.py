"""
MemoryHandler - 存储抽象层

Phase 1: JSON 文件存储
Phase 3+: LanceDB 迁移

跨平台兼容性：
- 使用 pathlib 处理路径
- 支持环境变量配置
- 自动创建必要目录
"""

import json
import os
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List


class MemoryHandler:
    """
    人格数据存储处理器
    
    Phase 1 使用 JSON 文件，支持：
    - 加载/保存人格数据
    - 自动备份
    - 版本管理
    - 跨平台路径处理
    - 环境变量配置
    """

    # 环境变量配置键
    ENV_BASE_PATH = "PERSONA_DATA_DIR"
    ENV_BACKUP_DIR = "PERSONA_BACKUP_DIR"
    
    DEFAULT_BASE_PATH = "./personality_data"

    def __init__(self, base_path: Optional[str] = None):
        """
        初始化 MemoryHandler
        
        路径优先级：
        1. 传入的 base_path 参数
        2. 环境变量 PERSONA_DATA_DIR
        3. 默认 ./personality_data
        """
        if base_path:
            self.base_path = Path(base_path)
        elif env_path := os.getenv(self.ENV_BASE_PATH):
            self.base_path = Path(env_path)
        else:
            self.base_path = Path(self.DEFAULT_BASE_PATH)
        
        self._ensure_dir()

    def _ensure_dir(self) -> None:
        """确保存储目录存在（跨平台）"""
        self.base_path.mkdir(parents=True, exist_ok=True)

    def _get_file_path(self, agent_id: str) -> Path:
        """获取智能体数据文件路径"""
        # 清理 agent_id 中的非法字符
        safe_id = self._sanitize_filename(agent_id)
        return self.base_path / f"{safe_id}_personality.json"

    def _get_backup_dir(self, agent_id: str) -> Path:
        """获取备份目录"""
        safe_id = self._sanitize_filename(agent_id)
        backup_dir = self.base_path / "backups" / safe_id
        backup_dir.mkdir(parents=True, exist_ok=True)
        return backup_dir

    def _sanitize_filename(self, name: str) -> str:
        """清理文件名，移除非法字符（跨平台）"""
        # 移除路径分隔符和常见非法字符
        import re
        safe = re.sub(r'[/\\:*?"<>|]', '_', name)
        return safe.strip()

    def load(self, agent_id: str) -> Optional[Dict]:
        """
        从文件加载人格数据
        agent_id: 智能体标识
        Returns:
            人格数据字典，如果文件不存在返回 None
        """
        file_path = self._get_file_path(agent_id)
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Load failed: {e}")
            return None

    def save(self, agent_id: str, data: Dict) -> bool:
        """
        保存人格数据到文件
        agent_id: 智能体标识
        data: 人格数据字典
        Returns:
            是否保存成功
        """
        file_path = self._get_file_path(agent_id)
        try:
            # 确保目录存在
            self._ensure_dir()
            # 原子写入：先写临时文件再重命名（防止数据损坏）
            temp_path = file_path.with_suffix('.tmp')
            with open(temp_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            temp_path.replace(file_path)  # 原子操作
            return True
        except Exception as e:
            print(f"Save failed: {e}")
            # 清理可能的临时文件
            if temp_path.exists():
                temp_path.unlink()
            return False

    def backup(self, agent_id: str) -> Optional[str]:
        """
        创建备份
        agent_id: 智能体标识
        Returns:
            备份文件路径，失败返回 None
        """
        file_path = self._get_file_path(agent_id)
        if not file_path.exists():
            return None

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = self._get_backup_dir(agent_id)
        backup_path = backup_dir / f"personality_{timestamp}.json"

        try:
            shutil.copy2(file_path, backup_path)
            return str(backup_path)
        except Exception as e:
            print(f"Backup failed: {e}")
            return None

    def list_backups(self, agent_id: str) -> List[str]:
        """
        列出所有备份文件
        agent_id: 智能体标识
        Returns:
            备份文件路径列表（按时间倒序）
        """
        backup_dir = self._get_backup_dir(agent_id)
        if not backup_dir.exists():
            return []

        backups = [
            str(f) for f in backup_dir.glob("*.json")
        ]
        # 按修改时间倒序
        backups.sort(key=lambda x: Path(x).stat().st_mtime, reverse=True)
        return backups

    def restore(self, backup_path: str) -> Optional[Dict]:
        """
        从备份恢复数据
        backup_path: 备份文件完整路径
        Returns:
            恢复后的人格数据，失败返回 None
        """
        path = Path(backup_path)
        if not path.exists():
            return None

        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Restore failed: {e}")
            return None

    def delete(self, agent_id: str) -> bool:
        """
        删除智能体数据文件
        agent_id: 智能体标识
        """
        file_path = self._get_file_path(agent_id)
        if file_path.exists():
            file_path.unlink()
            return True
        return False

    def get_data_dir(self) -> str:
        """获取数据目录路径（字符串形式）"""
        return str(self.base_path.resolve())

    @staticmethod
    def create_default_personality(agent_id: str, owner: str = "unknown") -> Dict:
        """
        创建默认人格配置
        agent_id: 智能体标识
        owner: 所有者
        """
        return {
            "version": "1.0",
            "agent_id": agent_id,
            "traits": {
                "enthusiasm": 50,
                "introversion": 50,
                "temper": 50,
                "rationality": 50,
                "humor": 50,
                "mystery": 50
            },
            "meta": {
                "created_at": datetime.utcnow().isoformat() + "Z",
                "last_updated": datetime.utcnow().isoformat() + "Z",
                "interaction_count": 0,
                "owner": owner
            },
            "history": []
        }
