"""
PersonaCore - 人格核心引擎

统一入口，管理生命周期，对外暴露 API

跨平台兼容性：
- 使用 pathlib 处理路径
- 支持环境变量配置
- 原子写入防止数据损坏
"""

import os
from pathlib import Path
from typing import Dict, Optional, List
from datetime import datetime

from .trait_manager import TraitManager, TraitHistory, VALID_TRAITS
from .trait_adjuster import TraitAdjuster
from .memory_handler import MemoryHandler


class PersonaCore:
    """
    人格核心引擎

    用法示例：
    ```python
    # 方式1：默认配置
    persona = PersonaCore("my_agent")
    
    # 方式2：指定数据目录
    persona = PersonaCore("my_agent", config_path="/data/persona")
    
    # 方式3：使用环境变量 PERSONA_DATA_DIR
    # export PERSONA_DATA_DIR=/data/persona
    persona = PersonaCore("my_agent")
    
    persona.load()
    
    # 处理一次互动
    result = persona.interact("今天心情真好！", event_type="chat")
    
    # 获取当前人格
    traits = persona.get_traits()
    
    # 手动设定系数（主人干预）
    persona.set_trait("humor", 80, reason="用户喜欢幽默风格")
    
    # 保存
    persona.save()
    ```
    """

    def __init__(self, agent_id: str, config_path: Optional[str] = None, owner: str = "unknown"):
        """
        初始化人格核心
        agent_id: 智能体唯一标识
        config_path: 配置文件路径（可选，默认使用 MemoryHandler）
        owner: 智能体所有者
        """
        self.agent_id = agent_id
        self.owner = owner
        self.config_path = config_path
        self.memory_handler = MemoryHandler(base_path=config_path)
        self.trait_manager: Optional[TraitManager] = None
        self._loaded = False

    def load(self) -> bool:
        """
        从文件加载人格数据
        Returns:
            是否加载成功
        """
        data = self.memory_handler.load(self.agent_id)
        
        if data is None:
            # 文件不存在，创建默认配置
            data = MemoryHandler.create_default_personality(self.agent_id, self.owner)
            self.memory_handler.save(self.agent_id, data)
        
        # 初始化 TraitManager
        self.trait_manager = TraitManager(data.get("traits", {}))
        
        # 恢复元数据
        meta = data.get("meta", {})
        self.trait_manager._interaction_count = meta.get("interaction_count", 0)
        
        # 恢复历史记录
        history_data = data.get("history", [])
        for h in history_data:
            try:
                entry = TraitHistory(
                    timestamp=h["timestamp"],
                    trait=h["trait"],
                    old_value=h["old_value"],
                    new_value=h["new_value"],
                    trigger=h.get("trigger", "unknown"),
                    confidence=h.get("confidence", 1.0)
                )
                self.trait_manager.add_history(entry)
            except KeyError:
                continue
        
        self._loaded = True
        return True

    def save(self) -> bool:
        """
        保存人格数据到文件
        Returns:
            是否保存成功
        """
        if self.trait_manager is None:
            return False

        data = {
            "version": "1.0",
            "agent_id": self.agent_id,
            "traits": self.trait_manager.get_all_traits(),
            "meta": {
                "created_at": self._get_meta("created_at", datetime.utcnow().isoformat() + "Z"),
                "last_updated": datetime.utcnow().isoformat() + "Z",
                "interaction_count": self.trait_manager.interaction_count,
                "owner": self.owner
            },
            "history": self.trait_manager.get_history(limit=100)
        }

        return self.memory_handler.save(self.agent_id, data)

    def _get_meta(self, key: str, default: str) -> str:
        """获取元数据字段"""
        data = self.memory_handler.load(self.agent_id)
        if data and "meta" in data:
            return data["meta"].get(key, default)
        return default

    def interact(
        self,
        response: str,
        event_type: str = "chat",
        emotion: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        处理一次互动，返回更新后的系数

        Args:
            response: 智能体回复内容
            event_type: 互动类型 ("chat", "work", "emotional_support")
            emotion: 情感标签（可选）
            metadata: 额外信息（可选）

        Returns:
            包含分析结果和系数变化的字典
        """
        if not self._loaded or self.trait_manager is None:
            return {"success": False, "error": "Not loaded"}

        # 简单的行为分析（Phase 1 用关键词匹配）
        analysis = self._analyze_response(response, event_type, emotion)

        # 记录互动
        self.trait_manager.increment_interaction()

        # 应用调整
        changes = {}
        for trait in VALID_TRAITS:
            target_value = analysis.get(trait)
            if target_value is None:
                continue
            confidence = analysis.get(f"{trait}_confidence", 0.5)
            
            old_value = self.trait_manager.get_trait(trait)
            new_value = TraitAdjuster.adjust(old_value, target_value, confidence)
            
            if new_value != old_value:
                self.trait_manager.set_trait(trait, new_value)
                self.trait_manager.record_change(
                    trait=trait,
                    old_value=old_value,
                    new_value=new_value,
                    trigger=event_type,
                    confidence=confidence
                )
                changes[trait] = {"old": old_value, "new": new_value}

        return {
            "success": True,
            "event_type": event_type,
            "analysis": analysis,
            "changes": changes,
            "traits": self.trait_manager.get_all_traits(),
            "interaction_count": self.trait_manager.interaction_count
        }

    def _analyze_response(
        self,
        response: str,
        event_type: str,
        emotion: Optional[str]
    ) -> Dict[str, float]:
        """
        简单的行为分析（Phase 1 实现）

        场景权重：
        - chat: 影响 enthusiasm, humor, introversion
        - work: 影响 rationality, enthusiasm
        - emotional_support: 影响 temper, enthusiasm
        """
        # 场景权重映射
        SCENE_WEIGHTS = {
            "chat": {
                "enthusiasm": (60, 0.6),
                "humor": (55, 0.5),
                "introversion": (40, 0.4),
            },
            "work": {
                "rationality": (65, 0.6),
                "enthusiasm": (55, 0.3),
            },
            "emotional_support": {
                "temper": (40, 0.5),
                "enthusiasm": (70, 0.6),
            }
        }

        # 简单关键词检测
        positive_words = ["好", "棒", "赞", "喜欢", "开心", "哈哈", "好主意", "yes", "ok", "great"]
        negative_words = ["不", "差", "烂", "讨厌", "难过", "sorry", "no", "bad"]
        humor_words = ["哈哈", "笑话", "搞笑", "幽默", "笑死", "哈哈哈", "haha", "lol"]

        text_lower = response.lower()
        
        # 基础分析
        enthusiasm_boost = 0
        if any(w in text_lower for w in positive_words):
            enthusiasm_boost = 5
        if any(w in text_lower for w in negative_words):
            enthusiasm_boost = -5

        humor_boost = 0
        if any(w in text_lower for w in humor_words):
            humor_boost = 10

        # 获取场景权重
        weights = SCENE_WEIGHTS.get(event_type, SCENE_WEIGHTS["chat"])
        
        # 构建分析结果
        result = {}
        for trait, (base_value, confidence) in weights.items():
            if trait == "enthusiasm":
                result[trait] = base_value + enthusiasm_boost
            elif trait == "humor":
                result[trait] = base_value + humor_boost
            else:
                result[trait] = base_value
            result[f"{trait}_confidence"] = confidence

        return result

    def get_traits(self) -> Dict[str, int]:
        """获取当前性格系数"""
        if self.trait_manager is None:
            return {}
        return self.trait_manager.get_all_traits()

    def set_trait(self, trait: str, value: int, reason: Optional[str] = None) -> bool:
        """
        手动设定系数（主人干预接口）

        Args:
            trait: 系数名
            value: 目标值 (0-100)
            reason: 设定原因（记录到历史）

        Returns:
            是否设置成功
        """
        if self.trait_manager is None:
            return False

        try:
            old_value = self.trait_manager.get_trait(trait)
            self.trait_manager.set_trait(trait, value)
            self.trait_manager.record_change(
                trait=trait,
                old_value=old_value,
                new_value=value,
                trigger=f"manual:{reason}" if reason else "manual",
                confidence=1.0
            )
            return True
        except ValueError:
            return False

    def get_history(self, trait: Optional[str] = None, limit: int = 50) -> List[dict]:
        """获取历史记录"""
        if self.trait_manager is None:
            return []
        return self.trait_manager.get_history(trait=trait, limit=limit)

    def rollback(self, timestamp: str) -> bool:
        """
        回滚到指定时间点
        timestamp: ISO 格式时间戳
        """
        history = self.get_history(limit=200)
        for entry in reversed(history):
            if entry["timestamp"] <= timestamp:
                # 找到第一个 <= 时间戳的条目，应用那个状态
                trait = entry["trait"]
                self.trait_manager.set_trait(trait, entry["old_value"])
                return True
        return False

    def snapshot(self, name: Optional[str] = None) -> str:
        """
        创建快照
        name: 快照名称（可选）
        Returns:
            快照ID
        """
        if name is None:
            name = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        
        # 保存当前状态
        self.save()
        
        # 创建备份
        backup_path = self.memory_handler.backup(self.agent_id)
        return name

    @property
    def is_loaded(self) -> bool:
        return self._loaded
