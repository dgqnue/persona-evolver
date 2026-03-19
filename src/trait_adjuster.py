"""
TraitAdjuster - 性格系数调整算法

核心算法：
- 变化阈值：±5 以内不调整
- 惯性机制：高分/低分更难调整
- 衰减平滑：新值 = 旧值 * 0.9 + 目标值 * 0.1
"""

from typing import Optional


class TraitAdjuster:
    """
    性格系数调整器
    采用：衰减平滑 + 惯性机制 + 变化阈值
    """

    # 配置常量
    DECAY_FACTOR = 0.9       # 衰减因子（旧值权重）
    THRESHOLD = 5             # 变化阈值
    INERTIA_LOW = 30          # 惯性下限
    INERTIA_HIGH = 70         # 惯性上限
    INERTIA_FACTOR = 0.5      # 惯性系数（高分/低分时的调整衰减）

    @classmethod
    def should_adjust(cls, current: int, target: int) -> bool:
        """
        判断是否应该调整
        变化小于阈值时不调整
        """
        diff = abs(target - current)
        return diff >= cls.THRESHOLD

    @classmethod
    def apply_inertia(cls, current: int, diff: float) -> float:
        """
        应用惯性机制
        当系数处于极端值（<30 或 >70）时，调整幅度减小
        """
        inertia = 1.0
        if current < cls.INERTIA_LOW:
            # 低于30分，像性格一样难拉回来
            inertia = cls.INERTIA_FACTOR
        elif current > cls.INERTIA_HIGH:
            # 高于70分，同样有惯性
            inertia = cls.INERTIA_FACTOR
        return diff * inertia

    @classmethod
    def calculate_new_value(
        cls,
        current_value: int,
        target_value: int,
        confidence: float = 1.0,
        trait: Optional[str] = None
    ) -> int:
        """
        计算调整后的新系数值

        算法：
        1. 变化阈值判断（abs(diff) < 5 → 不调整）
        2. 惯性机制（极端值时调整幅度减半）
        3. 衰减平滑：新值 = 旧值 * 0.9 + 目标值 * 0.1
        4. 边界截断 [0, 100]

        Args:
            current_value: 当前系数值
            target_value: 目标系数值（从行为分析得出）
            confidence: 置信度 (0.0 ~ 1.0)
            trait: trait 名称（可选，用于未来扩展）

        Returns:
            调整后的新系数值
        """
        # 1. 变化阈值判断
        if not cls.should_adjust(current_value, target_value):
            return current_value

        # 2. 计算差值
        diff = target_value - current_value

        # 3. 应用惯性机制
        diff = cls.apply_inertia(current_value, diff)

        # 4. 应用置信度
        diff = diff * confidence

        # 5. 衰减平滑公式：新值 = 旧值 * 0.9 + 目标值 * 0.1
        # 即：新值 = 旧值 + (目标值 - 旧值) * 0.1 * inertia * confidence
        new_value = current_value + diff * (1 - cls.DECAY_FACTOR)

        # 6. 边界截断
        return max(0, min(100, int(round(new_value))))

    @classmethod
    def adjust(cls, current: int, target: int, confidence: float = 1.0, trait: str = None) -> int:
        """
        调整系数的简写方法
        """
        return cls.calculate_new_value(current, target, confidence, trait)

    @classmethod
    def get_config(cls) -> dict:
        """获取当前配置"""
        return {
            "decay_factor": cls.DECAY_FACTOR,
            "threshold": cls.THRESHOLD,
            "inertia_low": cls.INERTIA_LOW,
            "inertia_high": cls.INERTIA_HIGH,
            "inertia_factor": cls.INERTIA_FACTOR
        }
