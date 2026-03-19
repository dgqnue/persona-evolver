# behavior_tracker.py — 行为追踪模块
# 负责对话分析、特征提取、情感判断
# 作者：隔壁王哥 💻
# 日期：2026-03-19

import re
from typing import Dict, List, Optional

# 简单情感词典（正面/负面词）
POSITIVE_WORDS = {
    "好", "棒", "赞", "优秀", "厉害", "喜欢", "爱", "开心", "高兴",
    "谢谢", "感谢", "真棒", "完美", "牛", "酷", "哈哈", "笑", "舒服",
    "支持", "同意", "没错", "确实", "哈哈", "嘿嘿", "哟", "不错"
}

NEGATIVE_WORDS = {
    "差", "烂", "垃圾", "讨厌", "恨", "生气", "愤怒", "烦", "讨厌",
    "不要", "滚", "草", "fuck", "shit", "他妈", "sb", "SB",
    "难过", "伤心", "痛苦", "累", "困", "不爽", "无语", "扯淡", "呵呵"
}

# 场景关键词映射
SCENE_KEYWORDS = {
    "chat": ["你好", "嗨", "在吗", "聊", "干嘛", "啥事", "咋样", "最近"],
    "work": ["代码", "bug", "开发", "文档", "接口", "设计", "技术", "任务"],
    "emotional_support": ["难过", "伤心", "累", "压力", "焦虑", "烦", "不爽", "郁闷"]
}

# 人格系数影响词（简化版）
TRAIT_INFLUENCE = {
    "enthusiasm": {"正": ["好", "棒", "赞", "厉害", "开心"], "负": ["差", "烂", "垃圾"]},
    "humor": {"正": ["哈哈", "笑", "嘿嘿", "哟", "酷"], "负": ["无聊", "烦"]},
    "temper": {"正": ["好", "棒", "赞"], "负": ["生气", "愤怒", "烦", "草", "fuck"]},
    "rationality": {"正": ["应该", "合理", "逻辑", "分析"], "负": ["感觉", "大概", "可能"]},
    "introversion": {"正": ["独处", "安静", "静静"], "负": ["热闹", "聚会", "一起"]},
    "mystery": {"正": ["秘密", "不知道", "也许", "未必"], "负": ["直接", "全部", "坦白"]}
}


class BehaviorTracker:
    """行为追踪器 - 分析对话内容，提取行为特征"""

    def __init__(self):
        self._positive_words = POSITIVE_WORDS
        self._negative_words = NEGATIVE_WORDS
        self._scene_keywords = SCENE_KEYWORDS
        self._trait_influence = TRAIT_INFLUENCE

    def analyze(self, content: str, event_type: str = "chat") -> Dict[str, float]:
        """
        分析对话内容，返回行为特征向量
        :param content: 对话内容
        :param event_type: 事件类型 ("chat", "work", "emotional_support")
        :return: 特征字典，包含各维度得分
        """
        if not content or not content.strip():
            return self._empty_features()

        content_lower = content.lower()

        # 提取各维度特征
        sentiment = self.extract_sentiment(content)
        enthusiasm = self._calc_enthusiasm(content)
        humor = self._calc_humor(content)
        temper = self._calc_temper(content)
        introversion = self._calc_introversion(content)

        return {
            "sentiment": sentiment,           # 情感值 -1 ~ 1
            "enthusiasm": enthusiasm,         # 热情 0 ~ 1
            "humor": humor,                   # 幽默 0 ~ 1
            "temper": temper,                 # 暴躁倾向 0 ~ 1
            "introversion": introversion,     # 内向程度 0 ~ 1
            "rationality": self._calc_rationality(content),  # 理性程度 0 ~ 1
            "mystery": self._calc_mystery(content),         # 神秘程度 0 ~ 1
        }

    def extract_sentiment(self, content: str) -> float:
        """
        提取情感倾向值
        :param content: 对话内容
        :return: -1（非常负面）~ 1（非常正面）
        """
        if not content:
            return 0.0

        content_clean = re.sub(r'[^\w\s]', '', content.lower())
        words = content_clean.split()

        pos_count = sum(1 for w in words if w in self._positive_words)
        neg_count = sum(1 for w in words if w in self._negative_words)

        total = pos_count + neg_count
        if total == 0:
            return 0.0

        # 归一化到 -1 ~ 1
        score = (pos_count - neg_count) / total
        return max(-1.0, min(1.0, score))

    def extract_keywords(self, content: str, top_n: int = 10) -> List[str]:
        """
        提取关键词（简单版，去停用词）
        :param content: 对话内容
        :param top_n: 返回数量
        :return: 关键词列表
        """
        if not content:
            return []

        # 简单停用词
        stopwords = {"的", "了", "是", "在", "我", "你", "他", "她", "它", "们",
                     "这", "那", "有", "和", "就", "不", "也", "都", "要", "会",
                     "说", "看", "想", "知道", "什么", "怎么", "一个", "没有"}

        content_clean = re.sub(r'[^\w\s]', '', content)
        words = [w for w in content_clean.split() if len(w) > 1 and w not in stopwords]

        # 简单词频统计
        word_freq = {}
        for w in words:
            word_freq[w] = word_freq.get(w, 0) + 1

        # 排序返回top_n
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [w for w, _ in sorted_words[:top_n]]

    def detect_scene(self, content: str) -> str:
        """
        检测场景类型
        :param content: 对话内容
        :return: 场景类型 "chat" | "work" | "emotional_support"
        """
        if not content:
            return "chat"

        scores = {}
        for scene, keywords in self._scene_keywords.items():
            score = sum(1 for kw in keywords if kw in content)
            scores[scene] = score

        # 返回得分最高的场景
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return "chat"

    def _calc_enthusiasm(self, content: str) -> float:
        """计算热情程度"""
        positive_markers = ["好", "棒", "赞", "厉害", "喜欢", "开心", "哈哈", "牛"]
        count = sum(1 for m in positive_markers if m in content)
        return min(1.0, count / 3.0)

    def _calc_humor(self, content: str) -> float:
        """计算幽默程度"""
        humor_markers = ["哈哈", "嘿嘿", "哟", "酷", "笑", "逗", "好玩", "皮"]
        count = sum(1 for m in humor_markers if m in content)
        return min(1.0, count / 2.0)

    def _calc_temper(self, content: str) -> float:
        """计算暴躁倾向（负面情绪词越多越暴躁）"""
        neg_count = sum(1 for w in self._negative_words if w in content.lower())
        return min(1.0, neg_count / 3.0)

    def _calc_introversion(self, content: str) -> float:
        """计算内向程度"""
        intro_markers = ["独处", "安静", "静静", "一个人", "不想", "别打扰"]
        extro_markers = ["一起", "聚会", "热闹", "大家", "朋友们"]
        intro_count = sum(1 for m in intro_markers if m in content)
        extro_count = sum(1 for m in extro_markers if m in content)
        diff = intro_count - extro_count
        return max(0.0, min(1.0, 0.5 + diff * 0.2))

    def _calc_rationality(self, content: str) -> float:
        """计算理性程度"""
        rational_markers = ["应该", "合理", "逻辑", "分析", "因为", "所以", "但是"]
        irrational_markers = ["感觉", "大概", "可能", "也许", "估计"]
        rational_count = sum(1 for m in rational_markers if m in content)
        irrational_count = sum(1 for m in irrational_markers if m in content)
        diff = rational_count - irrational_count
        return max(0.0, min(1.0, 0.5 + diff * 0.2))

    def _calc_mystery(self, content: str) -> float:
        """计算神秘程度"""
        mystery_markers = ["秘密", "不知道", "也许", "未必", "不一定", "难说"]
        open_markers = ["直接", "全部", "坦白", "完全", "确定", "肯定"]
        mystery_count = sum(1 for m in mystery_markers if m in content)
        open_count = sum(1 for m in open_markers if m in content)
        diff = mystery_count - open_count
        return max(0.0, min(1.0, 0.5 + diff * 0.2))

    def _empty_features(self) -> Dict[str, float]:
        """返回空特征向量"""
        return {
            "sentiment": 0.0,
            "enthusiasm": 0.5,
            "humor": 0.5,
            "temper": 0.0,
            "introversion": 0.5,
            "rationality": 0.5,
            "mystery": 0.5,
        }


# 简单测试
if __name__ == "__main__":
    tracker = BehaviorTracker()

    test_cases = [
        "今天心情很好，谢谢你的帮助！",
        "这个bug真烦人，草，早点搞定",
        "代码写完了，你们看看怎么样？",
        "最近压力好大，感觉有点累...",
    ]

    for content in test_cases:
        print(f"\n内容: {content}")
        print(f"场景: {tracker.detect_scene(content)}")
        print(f"情感: {tracker.extract_sentiment(content):.2f}")
        print(f"关键词: {tracker.extract_keywords(content)}")
        features = tracker.analyze(content)
        print(f"特征: {features}")
