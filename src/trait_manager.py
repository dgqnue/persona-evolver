"""
TraitManager - 性格系数管理模块

负责性格系数的读写、历史记录管理、参数校验
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime


VALID_TRAITS = {"enthusiasm", "introversion", "temper", "rationality", "humor", "mystery"}


@dataclass
class TraitHistory:
    """单条历史记录"""
    timestamp: str
    trait: str
    old_value: int
    new_value: int
    trigger: str
    confidence: float

    def to_dict(self) -> dict:
        return asdict(self)


class TraitManager:
    """性格系数管理器"""

    def __init__(self, traits: Optional[Dict[str, int]] = None):
        """
        初始化 TraitManager
        traits: 初始系数字典，如果为 None 则使用默认值 {trait: 50}
        """
        if traits is None:
            self._traits = {trait: 50 for trait in VALID_TRAITS}
        else:
            self._traits = {k: v for k, v in traits.items() if k in VALID_TRAITS}
        self._history: List[TraitHistory] = []
        self._interaction_count = 0

    def get_trait(self, name: str) -> int:
        """读取单个系数"""
        if name not in VALID_TRAITS:
            raise ValueError(f"Unknown trait: {name}. Valid traits: {VALID_TRAITS}")
        return self._traits.get(name, 50)

    def set_trait(self, name: str, value: int) -> None:
        """设置单个系数（不写文件，内存操作）"""
        if name not in VALID_TRAITS:
            raise ValueError(f"Unknown trait: {name}")
        # 边界截断
        self._traits[name] = max(0, min(100, value))

    def get_all_traits(self) -> Dict[str, int]:
        """获取所有系数"""
        return self._traits.copy()

    def validate_trait(self, name: str) -> bool:
        """验证 trait 名称是否合法"""
        return name in VALID_TRAITS

    def add_history(self, entry: TraitHistory) -> None:
        """添加历史记录"""
        self._history.append(entry)

    def record_change(self, trait: str, old_value: int, new_value: int, 
                     trigger: str = "manual", confidence: float = 1.0) -> None:
        """
        记录一次系数变化
        """
        entry = TraitHistory(
            timestamp=datetime.utcnow().isoformat() + "Z",
            trait=trait,
            old_value=old_value,
            new_value=new_value,
            trigger=trigger,
            confidence=confidence
        )
        self._history.append(entry)

    def get_history(self, trait: Optional[str] = None, limit: int = 50) -> List[dict]:
        """
        查询历史记录
        trait: 可选，按 trait 筛选
        limit: 返回条数限制
        """
        history = self._history
        if trait:
            history = [h for h in history if h.trait == trait]
        # 返回最近的 limit 条
        return [h.to_dict() for h in history[-limit:]]

    def increment_interaction(self) -> None:
        """增加互动计数"""
        self._interaction_count += 1

    @property
    def interaction_count(self) -> int:
        return self._interaction_count

    @classmethod
    def get_valid_traits(cls) -> set:
        """获取所有合法 trait 名称"""
        return VALID_TRAITS.copy()
