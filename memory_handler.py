"""
MemoryHandler - 存储抽象层

Phase 1 使用 JSON 文件存储
支持备份、恢复、数据校验

容器兼容性设计：
1. 默认使用用户目录 ~/.persona-evolver/
2. 支持环境变量配置 PERSONA_DATA_DIR
3. 检测容器环境并给出警告
4. 使用原子写入保证数据安全
"""

import json
import os
import shutil
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any


class MemoryHandler:
    """存储处理器"""

    # 环境变量配置
    ENV_DATA_DIR = "PERSONA_DATA_DIR"
    DEFAULT_DIR_NAME = ".persona-evolver"

    def __init__(self, data_dir: str = None):
        """
        Args:
            data_dir: 数据存储目录
                     优先级：data_dir > 环境变量 > ~/.persona-evolver/
        """
        self.data_dir = self._resolve_data_dir(data_dir)
        self._ensure_dir()
        self._check_container_environment()

    def _resolve_data_dir(self, data_dir: str = None) -> str:
        """
        解析数据目录路径

        优先级：
        1. 传入的 data_dir 参数
        2. 环境变量 PERSONA_DATA_DIR
        3. ~/.persona-evolver/
        """
        if data_dir:
            return os.path.expanduser(data_dir)

        # 检查环境变量
        env_dir = os.environ.get(self.ENV_DATA_DIR)
        if env_dir:
            return os.path.expanduser(env_dir)

        # 默认用户目录
        return os.path.join(os.path.expanduser("~"), self.DEFAULT_DIR_NAME)

    def _check_container_environment(self) -> None:
        """检测容器环境并记录警告"""
        # 检测是否在容器中
        in_container = (
            os.path.exists("/.dockerenv") or
            os.path.exists("/run/.containerenv") or
            os.environ.get("KUBERNETES_SERVICE_HOST") or
            os.environ.get("DOCKER_CONTAINER")
        )

        if in_container:
            # 检查是否使用了临时目录
            if self.data_dir.startswith("/tmp") or self.data_dir.startswith("/var/tmp"):
                import warnings
                warnings.warn(
                    f"[Persona Evolver] 警告：检测到容器环境，但数据目录位于临时存储 ({self.data_dir})。"
                    f"容器重启后数据可能丢失！建议设置环境变量 PERSONA_DATA_DIR 指向持久化存储。",
                    RuntimeWarning
                )

    def _ensure_dir(self) -> None:
        """确保目录存在"""
        Path(self.data_dir).mkdir(parents=True, exist_ok=True)

        # 检查目录是否可写
        if not os.access(self.data_dir, os.W_OK):
            raise PermissionError(f"数据目录不可写: {self.data_dir}")

    def _get_file_path(self, agent_id: str) -> str:
        """获取智能体数据文件路径"""
        # 安全处理 agent_id，防止路径遍历
        safe_id = "".join(c for c in agent_id if c.isalnum() or c in "-_")
        if safe_id != agent_id:
            import warnings
            warnings.warn(f"agent_id 包含特殊字符，已被清理: {agent_id} -> {safe_id}", UserWarning)
        return os.path.join(self.data_dir, f"personality_{safe_id}.json")

    def _get_backup_dir(self, agent_id: str) -> str:
        """获取备份目录路径"""
        safe_id = "".join(c for c in agent_id if c.isalnum() or c in "-_")
        backup_dir = os.path.join(self.data_dir, "backups", safe_id)
        Path(backup_dir).mkdir(parents=True, exist_ok=True)
        return backup_dir

    def load(self, agent_id: str) -> Dict[str, Any]:
        """
        加载智能体人格数据

        Args:
            agent_id: 智能体标识

        Returns:
            人格数据字典

        Raises:
            FileNotFoundError: 数据文件不存在
            json.JSONDecodeError: 数据格式错误
        """
        file_path = self._get_file_path(agent_id)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Personality file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 校验 schema_version
        if "schema_version" not in data:
            # 旧格式，添加默认 schema_version
            data["schema_version"] = "0.0"

        return data

    def save(self, agent_id: str, data: Dict[str, Any]) -> bool:
        """
        保存智能体人格数据（原子写入）

        Args:
            agent_id: 智能体标识
            data: 人格数据字典

        Returns:
            保存是否成功
        """
        # 确保有 schema_version
        if "schema_version" not in data:
            data["schema_version"] = "1.0"

        # 确保有 last_updated
        data["last_updated"] = datetime.utcnow().isoformat() + "Z"

        file_path = self._get_file_path(agent_id)

        # 使用临时文件 + 原子移动，保证数据一致性
        # 注意：不能直接用 tempfile，因为容器中 /tmp 可能不可持久化
        temp_path = file_path + ".tmp"
        try:
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.flush()
                os.fsync(f.fileno())  # 确保写入磁盘

            os.replace(temp_path, file_path)  # 原子替换
            return True
        except Exception as e:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)
            raise e

    def backup(self, agent_id: str) -> str:
        """
        创建备份

        Args:
            agent_id: 智能体标识

        Returns:
            备份文件路径
        """
        data = self.load(agent_id)
        backup_dir = self._get_backup_dir(agent_id)

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(backup_dir, f"personality_{timestamp}.json")

        with open(backup_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return backup_path

    def list_backups(self, agent_id: str) -> list:
        """
        列出可用的备份

        Args:
            agent_id: 智能体标识

        Returns:
            备份文件路径列表（按时间倒序）
        """
        backup_dir = self._get_backup_dir(agent_id)
        if not os.path.exists(backup_dir):
            return []

        backups = []
        for f in os.listdir(backup_dir):
            if f.startswith("personality_") and f.endswith(".json"):
                full_path = os.path.join(backup_dir, f)
                backups.append((os.path.getmtime(full_path), full_path))

        backups.sort(reverse=True)
        return [path for _, path in backups]

    def restore(self, backup_path: str) -> Dict[str, Any]:
        """
        从备份恢复

        Args:
            backup_path: 备份文件路径

        Returns:
            恢复的数据字典

        Raises:
            FileNotFoundError: 备份文件不存在
        """
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Backup file not found: {backup_path}")

        with open(backup_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data

    def delete(self, agent_id: str) -> bool:
        """
        删除智能体数据（谨慎使用）

        Args:
            agent_id: 智能体标识

        Returns:
            删除是否成功
        """
        file_path = self._get_file_path(agent_id)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
        return False

    def exists(self, agent_id: str) -> bool:
        """检查数据是否存在"""
        return os.path.exists(self._get_file_path(agent_id))

    def get_data_dir(self) -> str:
        """获取当前数据目录路径"""
        return self.data_dir

    @classmethod
    def get_default_dir(cls) -> str:
        """获取默认数据目录路径"""
        return os.path.join(os.path.expanduser("~"), cls.DEFAULT_DIR_NAME)
