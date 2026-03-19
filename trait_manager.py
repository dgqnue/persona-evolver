"""
TraitManager - 性格系数管理器

职责：
- 性格系数的读写操作
- 历史记录管理
- 数据验证
"""

from typing import Dict, List, Optional
from datetime import datetime


class TraitHistoryEntry:
    """历史记录条目"""

    def __init__(
        self,
        trait: str,
        old_value: int,
        new_value: int,
        trigger: str,
        confidence: float,
        agent_id: str = None
    ):
        self.timestamp = datetime.utcnow().isoformat() + "Z"
        self.trait = trait
        self.old_value = old_value
        self.new_value = new_value
        self.trigger = trigger
        self.confidence = confidence
        self.agent_id = agent_id

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "trait": self.trait,
            "old_value": self.old_value,
            "new_value": self.new_value,
            "trigger": self.trigger,
            "confidence": self.confidence,
            "agent_id": self.agent_id
        }

    @classmethod
    def from_dict(cls, data: dict) -> "TraitHistoryEntry":
        entry = cls(
            trait=data["trait"],
            old_value=data["old_value"],
            new_value=data["new_value"],
            trigger=data["trigger"],
            confidence=data["confidence"],
            agent_id=data.get("agent_id")
        )
        entry.timestamp = data["timestamp"]
        return entry


class TraitManager:
    """性格系数管理器"""

    VALID_TRAITS = {"enthusiasm", "introversion", "temper", "rationality", "humor", "mystery"}

    def __init__(self, traits: Dict[str, int], agent_id: str = None):
        """
        Args:
            traits: 初始系数字典
            agent_id: 智能体标识
        """
        self.agent_id = agent_id
        self._traits = traits.copy()
        self._history: List[TraitHistoryEntry] = []

    def get_trait(self, name: str) -> int:
        """读取单个系数"""
        if name not in self.VALID_TRAITS:
            raise ValueError(f"Unknown trait: {name}. Valid traits: {self.VALID_TRAITS}")
        return self._traits.get(name, 50)

    def set_trait(self, name: str, value: int, record_history: bool = True) -> None:
        """
        设置单个系数
        
        Args:
            name: 系数名
            value: 系数值，会被截断到 0-100
            record_history: 是否记录历史
        """
        if name not in self.VALID_TRAITS:
            raise ValueError(f"Unknown trait: {name}")

        old_value = self._traits.get(name, 50)
        new_value = max(0, min(100, value))

        if record_history and old_value != new_value:
            entry = TraitHistoryEntry(
                trait=name,
                old_value=old_value,
                new_value=new_value,
                trigger="manual_set",
                confidence=1.0,
                agent_id=self.agent_id
            )
            self.add_history_entry(entry)

        self._traits[name] = new_value

    def get_all_traits(self) -> Dict[str, int]:
        """获取所有系数"""
        return self._traits.copy()

    def add_history_entry(self, entry: TraitHistoryEntry) -> None:
        """添加历史记录"""
        self._history.append(entry)
        # 超过50条时自动合并旧记录
        if len(self._history) > 50:
            self._compact_history()

    def _compact_history(self) -> None:
        """
        合并历史记录
        策略：保留最新25条，将更老的记录压缩为摘要
        """
        if len(self._history) <= 30:
            return

        # 保留最新25条
        recent = self._history[-25:]
        old = self._history[:-25]

        # 按 trait 分组计算摘要
        summary_by_trait = {}
        for entry in old:
            if entry.trait not in summary_by_trait:
                summary_by_trait[entry.trait] = {
                    "count": 0,
                    "avg_confidence": 0,
                    "first_timestamp": entry.timestamp,
                    "last_timestamp": entry.timestamp
                }
            s = summary_by_trait[entry.trait]
            s["count"] += 1
            s["avg_confidence"] = (s["avg_confidence"] * (s["count"] - 1) + entry.confidence) / s["count"]
            if entry.timestamp < s["first_timestamp"]:
                s["first_timestamp"] = entry.timestamp
            if entry.timestamp > s["last_timestamp"]:
                s["last_timestamp"] = entry.timestamp

        # 添加压缩后的摘要记录
        for trait, summary in summary_by_trait.items():
            self._history.append(TraitHistoryEntry(
                trait=trait,
                old_value=0,  # 摘要不记录具体变化
                new_value=0,
                trigger=f"compacted_{summary['count']}_entries",
                confidence=summary["avg_confidence"],
                agent_id=self.agent_id
            ))

        self._history = recent + [e for e in self._history if e.trigger.startswith("compacted")]

    def get_history(self, trait: str = None, limit: int = 50) -> List[dict]:
        """
        查询历史记录
        
        Args:
            trait: 可选，按系数名筛选
            limit: 返回条数限制
        
        Returns:
            历史记录列表
        """
        history = self._history
        if trait:
            history = [e for e in history if e.trait == trait]
        return [e.to_dict() for e in history[-limit:]]

    def validate(self) -> List[str]:
        """
        验证数据合法性
        
        Returns:
            错误列表，空列表表示验证通过
        """
        errors = []
        for trait in self.VALID_TRAITS:
            if trait not in self._traits:
                errors.append(f"Missing trait: {trait}")
            elif not isinstance(self._traits[trait], (int, float)):
                errors.append(f"Trait {trait} is not a number: {type(self._traits[trait])}")
            elif self._traits[trait] < 0 or self._traits[trait] > 100:
                errors.append(f"Trait {trait} out of range: {self._traits[trait]}")
        return errors

    def reset(self) -> None:
        """重置所有系数到默认值50"""
        self._traits = {trait: 50 for trait in self.VALID_TRAITS}
        self._history = []
