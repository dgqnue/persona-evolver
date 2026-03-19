"""
TraitAdjuster - 性格系数调整算法

核心机制：
1. 变化阈值：变化小于 ±5 时不调整（减少噪声影响）
2. 惯性机制：系数低于 30 或高于 70 时，调整幅度衰减（像真实性格一样难改变）
3. 衰减平滑：新值 = 旧值 * 0.9 + 目标值 * 0.1（防止剧变）
4. 信任度累积：多次同类互动后权重增加
"""

from typing import Optional


class TraitAdjuster:
    """性格系数调整器"""

    # 配置常量
    DECAY_FACTOR = 0.9       # 衰减因子：新值权重
    THRESHOLD = 5            # 变化阈值：小于此值不调整
    INERTIA_LOW = 30         # 惯性下限
    INERTIA_HIGH = 70        # 惯性上限
    INERTIA_FACTOR = 0.5     # 惯性系数：高分/低分时的调整衰减

    @classmethod
    def should_adjust(cls, current_value: int, target_value: int) -> bool:
        """
        判断是否应该调整系数
        变化小于阈值时不调整
        """
        diff = abs(target_value - current_value)
        return diff >= cls.THRESHOLD

    @classmethod
    def calculate_inertia(cls, current_value: int) -> float:
        """
        计算惯性因子
        - 系数在 30-70 之间：惯性为 1.0（正常调整）
        - 系数 < 30 或 > 70：惯性为 0.5（更难改变，像真实性格）
        
        例如：
        - 某系数当前 25（低于30），目标要调到 50
        - 没有惯性：一步到位
        - 有惯性：需要更多次的确认才会稳定在目标值
        """
        if current_value < cls.INERTIA_LOW:
            return cls.INERTIA_FACTOR
        elif current_value > cls.INERTIA_HIGH:
            return cls.INERTIA_FACTOR
        return 1.0

    @classmethod
    def adjust(
        cls,
        current_value: int,
        target_value: int,
        confidence: float = 0.5,
        trait: Optional[str] = None
    ) -> int:
        """
        计算调整后的新系数值

        算法流程：
        1. 检查变化是否超过阈值
        2. 应用惯性机制（极端值更难改变）
        3. 计算调整量 = (目标 - 当前) * 信任度 * 惯性
        4. 衰减平滑：新值 = 当前 + 调整量 * (1 - 衰减因子)
        5. 边界截断到 0-100
        6. 确保至少移动 1（如果应该调整的话）

        Args:
            current_value: 当前系数值 (0-100)
            target_value: 目标系数值 (0-100)
            confidence: 信任度 (0.0-1.0)，来自 BehaviorTracker 的分析结果
            trait: 系数名称（用于日志，可选）

        Returns:
            调整后的新系数值 (0-100)
        """
        # 1. 变化阈值判断
        if not cls.should_adjust(current_value, target_value):
            return current_value

        # 2. 惯性机制：极端值更难改变
        inertia = cls.calculate_inertia(current_value)

        # 3. 计算调整量
        diff = target_value - current_value
        adjusted_diff = diff * confidence * inertia

        # 4. 衰减平滑
        # 新值 = 当前 + 调整量 * (1 - 衰减因子)
        # 衰减因子 0.9 意味着每次只移动10%的距离，防止剧变
        adjustment = adjusted_diff * (1 - cls.DECAY_FACTOR)

        # 计算原始新值
        raw_new_value = current_value + adjustment

        # 5. 边界截断
        new_value = max(0, min(100, raw_new_value))

        # 6. 确保至少移动 1（如果应该调整但计算后没动）
        # 使用 int(value + 0.5) 替代 round() 避免 banker's rounding
        final_value = int(new_value + 0.5) if new_value >= 0 else int(new_value - 0.5)

        if final_value == current_value and abs(diff) >= cls.THRESHOLD:
            # 移动方向：向目标方向移动至少1
            if diff > 0:
                final_value = current_value + 1
            else:
                final_value = current_value - 1
            final_value = max(0, min(100, final_value))

        return final_value

    @classmethod
    def batch_adjust(
        cls,
        current_traits: dict,
        target_traits: dict,
        confidences: dict
    ) -> dict:
        """
        批量调整多个系数
        
        Args:
            current_traits: 当前系数字典 {"trait_name": value}
            target_traits: 目标系数字典 {"trait_name": value}
            confidences: 信任度字典 {"trait_name": confidence}
        
        Returns:
            调整后的新系数字典
        """
        result = {}
        for trait in current_traits:
            current = current_traits[trait]
            target = target_traits.get(trait, current)
            confidence = confidences.get(trait, 0.5)
            result[trait] = cls.adjust(current, target, confidence, trait)
        return result


# 场景权重配置
SCENE_WEIGHTS = {
    "chat": {                    # 闲聊
        "enthusiasm": 0.3,
        "humor": 0.3,
        "introversion": -0.2,    # 负数：聊天时外向倾向增加
    },
    "work": {                    # 工作咨询
        "rationality": 0.4,
        "enthusiasm": 0.1,
    },
    "emotional_support": {       # 情感支持
        "temper": 0.3,
        "enthusiasm": 0.3,
    }
}


def get_affected_traits(event_type: str) -> list:
    """获取某场景影响的系数列表"""
    return list(SCENE_WEIGHTS.get(event_type, SCENE_WEIGHTS["chat"]).keys())
