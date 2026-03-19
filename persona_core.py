"""
PersonaCore - 人格核心引擎

统一入口，管理人格生命周期
对外暴露 API
"""

import os
from typing import Dict, List, Optional, Any
from datetime import datetime

from trait_manager import TraitManager, TraitHistoryEntry
from trait_adjuster import TraitAdjuster
from behavior_tracker import BehaviorTracker
from event_system import EventSystem, InteractionEvent
from memory_handler import MemoryHandler


class PersonaCore:
    """
    人格核心引擎
    
    示例用法：
    ```python
    persona = PersonaCore("皮皮虾")
    persona.load()
    
    # 处理一次互动
    result = persona.interact("今天好开心啊！", event_type="chat")
    print(result["updated_traits"])
    
    # 查询系数
    traits = persona.get_traits()
    print(traits["humor"])  # 55
    
    # 手动设定系数（主人干预）
    persona.set_trait("humor", 80, reason="用户要求")
    
    # 保存
    persona.save()
    ```
    """

    def __init__(self, agent_id: str, data_dir: str = None):
        """
        Args:
            agent_id: 智能体唯一标识
            data_dir: 数据存储目录，默认当前目录
        """
        self.agent_id = agent_id
        self.data_dir = data_dir or "."
        
        # 初始化各模块
        self._trait_manager: Optional[TraitManager] = None
        self._behavior_tracker = BehaviorTracker()
        self._event_system = EventSystem()
        self._memory_handler = MemoryHandler(data_dir)
        
        # 元数据
        self._meta: Dict[str, Any] = {}
        self._schema_version: str = "1.0"
        self._loaded: bool = False

    def load(self) -> bool:
        """
        从文件加载人格数据
        
        Returns:
            加载是否成功
        Raises:
            FileNotFoundError: 数据文件不存在
        """
        try:
            data = self._memory_handler.load(self.agent_id)
            
            # 解析数据
            self._schema_version = data.get("schema_version", "0.0")
            self._trait_manager = TraitManager(
                traits=data["traits"],
                agent_id=self.agent_id
            )
            self._meta = data.get("meta", {})
            
            # 加载历史记录
            for entry_data in data.get("history", []):
                entry = TraitHistoryEntry.from_dict(entry_data)
                self._trait_manager._history.append(entry)
            
            self._loaded = True
            return True
            
        except FileNotFoundError:
            # 不存在，初始化默认人格
            self._trait_manager = TraitManager(
                traits={
                    "enthusiasm": 50,
                    "introversion": 50,
                    "temper": 50,
                    "rationality": 50,
                    "humor": 50,
                    "mystery": 50
                },
                agent_id=self.agent_id
            )
            self._meta = {
                "created_at": datetime.utcnow().isoformat() + "Z",
                "interaction_count": 0,
            }
            self._loaded = True
            return False

    def save(self) -> bool:
        """
        保存人格数据到文件
        
        Returns:
            保存是否成功
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")

        data = {
            "schema_version": self._schema_version,
            "version": "1.0",
            "agent_id": self.agent_id,
            "traits": self._trait_manager.get_all_traits(),
            "meta": {
                **self._meta,
                "last_updated": datetime.utcnow().isoformat() + "Z",
            },
            "history": self._trait_manager.get_history(limit=100)
        }

        return self._memory_handler.save(self.agent_id, data)

    def interact(
        self,
        response: str,
        event_type: str = "chat",
        emotion: str = None,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        处理一次互动，自动更新性格系数
        
        Args:
            response: 智能体回复内容
            event_type: 互动类型 ("chat", "work", "emotional_support")
            emotion: 情感标签（可选）
            metadata: 额外元数据（可选）
        
        Returns:
            结果字典，包含 updated_traits, analysis 等
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")

        # 1. 创建事件
        event = InteractionEvent(
            event_type=event_type,
            content=response,
            user_id=metadata.get("user_id", "unknown") if metadata else "unknown",
            metadata=metadata or {}
        )

        # 2. 触发事件系统分析
        analysis_result = self._event_system.emit(event)
        analysis = analysis_result["analysis"]
        confidence = analysis_result["confidence"]

        # 3. 更新系数
        current_traits = self._trait_manager.get_all_traits()
        updated_traits = {}

        for trait, delta in analysis.items():
            if abs(delta) < 0.01:  # 变化太小忽略
                continue
                
            current = current_traits[trait]
            target = current + int(delta * 10)  # delta 放大
            
            # 使用 TraitAdjuster 计算新值
            new_value = TraitAdjuster.adjust(
                current_value=current,
                target_value=target,
                confidence=confidence,
                trait=trait
            )
            
            if new_value != current:
                self._trait_manager.set_trait(trait, new_value, record_history=True)
                updated_traits[trait] = new_value

        # 4. 更新互动计数
        self._meta["interaction_count"] = self._meta.get("interaction_count", 0) + 1

        return {
            "updated_traits": updated_traits,
            "all_traits": self._trait_manager.get_all_traits(),
            "analysis": analysis,
            "confidence": confidence,
            "event_type": event_type
        }

    def get_traits(self) -> Dict[str, int]:
        """
        获取当前性格系数
        
        Returns:
            系数字典 {"trait_name": value}
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")
        return self._trait_manager.get_all_traits()

    def set_trait(self, trait: str, value: int, reason: str = None) -> bool:
        """
        手动设定系数（主人干预接口）
        
        Args:
            trait: 系数名
            value: 目标值 (0-100)
            reason: 设定原因（记录到历史）
        
        Returns:
            设置是否成功
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")

        old_value = self._trait_manager.get_trait(trait)
        self._trait_manager.set_trait(trait, value, record_history=True)
        return True

    def get_history(self, trait: str = None, limit: int = 50) -> List[dict]:
        """
        获取历史记录
        
        Args:
            trait: 可选，按系数名筛选
            limit: 返回条数限制
        
        Returns:
            历史记录列表
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")
        return self._trait_manager.get_history(trait=trait, limit=limit)

    def rollback(self, timestamp: str = None, snapshot_name: str = None) -> bool:
        """
        回滚到指定时间点或快照
        
        Args:
            timestamp: ISO 格式时间戳
            snapshot_name: 快照名称
        
        Returns:
            回滚是否成功
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")

        # TODO: 实现基于时间戳的精确回滚
        # 目前仅支持从备份恢复
        if timestamp or snapshot_name:
            backups = self._memory_handler.list_backups(self.agent_id)
            if backups:
                data = self._memory_handler.restore(backups[0])
                self._trait_manager = TraitManager(
                    traits=data["traits"],
                    agent_id=self.agent_id
                )
                return True
        return False

    def snapshot(self, name: str = None) -> str:
        """
        创建快照（备份当前状态）
        
        Args:
            name: 快照名称（可选）
        
        Returns:
            快照标识
        """
        if not self._trait_manager:
            raise RuntimeError("Personality not initialized. Call load() first.")

        snapshot_id = name or datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_path = self._memory_handler.backup(self.agent_id)
        return snapshot_id

    def backup(self) -> str:
        """
        手动创建备份
        
        Returns:
            备份文件路径
        """
        return self._memory_handler.backup(self.agent_id)

    @property
    def is_loaded(self) -> bool:
        """是否已加载数据"""
        return self._loaded

    @property
    def interaction_count(self) -> int:
        """总互动次数"""
        return self._meta.get("interaction_count", 0)
