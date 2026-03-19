# event_system.py — 事件驱动系统
# 负责事件注册、分发、处理器管理
# 作者：隔壁王哥 💻
# 日期：2026-03-19

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Callable, Optional, Any
from enum import Enum

from behavior_tracker import BehaviorTracker


class EventType(Enum):
    """事件类型枚举"""
    CHAT = "chat"
    WORK = "work"
    EMOTIONAL_SUPPORT = "emotional_support"
    UNKNOWN = "unknown"


@dataclass
class InteractionEvent:
    """互动事件数据类"""
    event_type: str          # "chat", "work", "emotional_support"
    content: str             # 对话原文
    user_id: str             # 用户标识
    timestamp: datetime      # 时间戳
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)


@dataclass
class EventResult:
    """事件处理结果"""
    success: bool
    event_type: str
    analysis: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class EventSystem:
    """事件驱动中枢 - 事件注册、分发、处理器管理"""

    def __init__(self):
        self._handlers: Dict[str, List[Callable]] = {}
        self._behavior_tracker = BehaviorTracker()

        # 默认处理器
        self._default_handlers = {
            EventType.CHAT: self._handle_chat,
            EventType.WORK: self._handle_work,
            EventType.EMOTIONAL_SUPPORT: self._handle_emotional,
        }

    def register(self, event_type: str, handler: Callable[[InteractionEvent], Dict]) -> None:
        """
        注册事件处理器
        :param event_type: 事件类型
        :param handler: 处理函数，接受 InteractionEvent，返回分析结果字典
        """
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def emit(self, event: InteractionEvent) -> EventResult:
        """
        触发事件处理
        :param event: 互动事件
        :return: 事件处理结果
        """
        try:
            # 获取事件类型处理器
            handlers = self._handlers.get(event.event_type, [])
            default_handler = self._default_handlers.get(
                EventType(event.event_type) if event.event_type in [e.value for e in EventType] else EventType.UNKNOWN
            )

            # 使用默认处理器先做基础分析
            if default_handler:
                analysis = default_handler(event)
            else:
                analysis = {"error": f"Unknown event type: {event.event_type}"}

            # 调用自定义处理器（链式处理）
            for handler in handlers:
                try:
                    custom_result = handler(event)
                    if custom_result:
                        analysis.update(custom_result)
                except Exception as e:
                    analysis[f"handler_error_{handler.__name__}"] = str(e)

            return EventResult(success=True, event_type=event.event_type, analysis=analysis)

        except Exception as e:
            return EventResult(success=False, event_type=event.event_type, error=str(e))

    def handle(self, content: str, user_id: str, event_type: str = None,
               metadata: Dict[str, Any] = None) -> EventResult:
        """
        便捷方法：直接处理对话内容
        :param content: 对话内容
        :param user_id: 用户ID
        :param event_type: 事件类型（不指定则自动检测）
        :param metadata: 额外元数据
        :return: 事件处理结果
        """
        # 自动检测场景
        if event_type is None:
            event_type = self._behavior_tracker.detect_scene(content)

        # 创建事件
        event = InteractionEvent(
            event_type=event_type,
            content=content,
            user_id=user_id,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )

        return self.emit(event)

    def _handle_chat(self, event: InteractionEvent) -> Dict[str, Any]:
        """处理闲聊事件"""
        analysis = self._behavior_tracker.analyze(event.content, "chat")

        # 闲聊场景：主要影响热情、幽默、内向
        trait_changes = {
            "enthusiasm": analysis.get("enthusiasm", 0.5),
            "humor": analysis.get("humor", 0.5),
            "introversion": analysis.get("introversion", 0.5),
        }

        return {
            "scene": "chat",
            "analysis": analysis,
            "affected_traits": list(trait_changes.keys()),
            "trait_changes": trait_changes,
            "confidence": 0.7  # 闲聊判断置信度中等
        }

    def _handle_work(self, event: InteractionEvent) -> Dict[str, Any]:
        """处理工作咨询事件"""
        analysis = self._behavior_tracker.analyze(event.content, "work")

        # 工作场景：主要影响理性、热情
        trait_changes = {
            "rationality": analysis.get("rationality", 0.5),
            "enthusiasm": analysis.get("enthusiasm", 0.5),
        }

        return {
            "scene": "work",
            "analysis": analysis,
            "affected_traits": list(trait_changes.keys()),
            "trait_changes": trait_changes,
            "confidence": 0.8  # 工作场景判断置信度较高
        }

    def _handle_emotional(self, event: InteractionEvent) -> Dict[str, Any]:
        """处理情感支持事件"""
        analysis = self._behavior_tracker.analyze(event.content, "emotional_support")

        # 情感支持场景：主要影响暴躁值、热情
        trait_changes = {
            "temper": analysis.get("temper", 0.5),
            "enthusiasm": analysis.get("enthusiasm", 0.5),
        }

        return {
            "scene": "emotional_support",
            "analysis": analysis,
            "affected_traits": list(trait_changes.keys()),
            "trait_changes": trait_changes,
            "confidence": 0.75  # 情感场景判断置信度中等
        }

    def get_analysis(self, content: str, event_type: str) -> Dict[str, Any]:
        """
        分析对话内容，返回行为特征（不触发事件）
        :param content: 对话内容
        :param event_type: 事件类型
        :return: 分析结果
        """
        return self._behavior_tracker.analyze(content, event_type)

    def list_handlers(self, event_type: str = None) -> Dict[str, List[str]]:
        """
        列出已注册的事件处理器
        :param event_type: 可选，按事件类型筛选
        :return: 处理器列表
        """
        if event_type:
            return {event_type: [h.__name__ for h in self._handlers.get(event_type, [])]}
        return {k: [h.__name__ for h in v] for k, v in self._handlers.items()}


# 场景权重映射（供 TraitAdjuster 使用）
SCENE_WEIGHTS = {
    "chat": {
        "enthusiasm": 0.3,
        "humor": 0.3,
        "introversion": -0.2,
    },
    "work": {
        "rationality": 0.4,
        "enthusiasm": 0.1,
    },
    "emotional_support": {
        "temper": 0.3,
        "enthusiasm": 0.3,
    }
}


def get_affected_traits(event_type: str) -> List[str]:
    """获取某场景影响的系数列表"""
    return list(SCENE_WEIGHTS.get(event_type, SCENE_WEIGHTS["chat"]).keys())


def get_scene_weights(event_type: str) -> Dict[str, float]:
    """获取某场景的权重映射"""
    return SCENE_WEIGHTS.get(event_type, SCENE_WEIGHTS["chat"])


# 简单测试
if __name__ == "__main__":
    system = EventSystem()

    test_cases = [
        ("今天心情很好，谢谢你的帮助！", "user_001", None),
        ("这个bug真烦人，草，早点搞定", "user_002", None),
        ("代码写完了，你们看看怎么样？", "user_003", None),
        ("最近压力好大，感觉有点累...", "user_004", None),
    ]

    print("=" * 60)
    print("EventSystem 测试")
    print("=" * 60)

    for content, user_id, event_type in test_cases:
        result = system.handle(content, user_id, event_type)
        print(f"\n内容: {content}")
        print(f"用户: {user_id}")
        print(f"事件类型: {result.event_type}")
        print(f"成功: {result.success}")
        if result.analysis:
            print(f"影响系数: {result.analysis.get('trait_changes', {})}")
            print(f"置信度: {result.analysis.get('confidence', 0):.2f}")
        if result.error:
            print(f"错误: {result.error}")
