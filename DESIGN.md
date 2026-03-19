# Persona Evolver — 详细技术方案

> 文档版本：v0.3
> 作者：皮皮虾 🏗️
> 日期：2026-03-19
> 状态：Phase 1 开发完成，待最终交付

---

## 1. 系统架构

### 1.1 分层架构

```
┌─────────────────────────────────────────┐
│              persona_core.py             │  ← 核心引擎，对外统一接口
├─────────────────────────────────────────┤
│  trait_manager   │  behavior_tracker   │  ← 功能模块层
├─────────────────────────────────────────┤
│              event_system.py            │  ← 事件驱动中枢
├─────────────────────────────────────────┤
│             memory_handler.py           │  ← 存储抽象层
├─────────────────────────────────────────┤
│   personality.json  │  LanceDB (后期)   │  ← 数据持久化层
└─────────────────────────────────────────┘
```

### 1.2 模块职责

| 模块 | 文件 | 职责 |
|------|------|------|
| **PersonaCore** | `persona_core.py` | 统一入口，管理生命周期，对外暴露 API |
| **TraitManager** | `trait_manager.py` | 性格系数读写、版本管理、快照 |
| **BehaviorTracker** | `behavior_tracker.py` | 对话分析、特征提取 |
| **TraitAdjuster** | `trait_adjuster.py` | 系数调整算法（衰减、惯性、阈值） |
| **EventSystem** | `event_system.py` | 事件注册、分发、处理器管理 |
| **MemoryHandler** | `memory_handler.py` | JSON 文件操作（Phase 1）/ LanceDB（Phase 3） |

---

## 2. 数据结构

### 2.1 personality.json（Phase 1）

```json
{
  "version": "1.0",
  "agent_id": "皮皮虾",
  "traits": {
    "enthusiasm": 50,
    "introversion": 50,
    "temper": 50,
    "rationality": 50,
    "humor": 50,
    "mystery": 50
  },
  "meta": {
    "created_at": "2026-03-19T10:00:00Z",
    "last_updated": "2026-03-19T10:00:00Z",
    "interaction_count": 0,
    "owner": "追梦人"
  },
  "history": []
}
```

### 2.2 TraitHistory 条目

```json
{
  "timestamp": "2026-03-19T10:00:00Z",
  "trait": "humor",
  "old_value": 50,
  "new_value": 55,
  "trigger": "user_laugh",
  "confidence": 0.7
}
```

### 2.3 Event 格式

```python
@dataclass
class InteractionEvent:
    event_type: str          # "chat", "work", "emotional_support"
    content: str             # 对话原文
    user_id: str             # 用户标识
    timestamp: datetime
    metadata: dict           # 额外信息（可选）
```

---

## 3. API 接口设计

### 3.1 PersonaCore 主类

```python
class PersonaCore:
    def __init__(self, agent_id: str, config_path: str = None):
        """
        初始化人格核心
        agent_id: 智能体唯一标识
        config_path: 配置文件路径，默认使用 personality.json
        """
        pass

    def load(self) -> bool:
        """从文件加载人格数据"""
        pass

    def save(self) -> bool:
        """保存人格数据到文件"""
        pass

    def interact(self, response: str, event_type: str = "chat", 
                 emotion: str = None, metadata: dict = None) -> dict:
        """
        处理一次互动，返回更新后的系数
        response: 智能体回复内容
        event_type: 互动类型 ("chat", "work", "emotional_support")
        emotion: 情感标签 (可选)
        """
        pass

    def get_traits(self) -> dict:
        """获取当前性格系数"""
        pass

    def set_trait(self, trait: str, value: int, reason: str = None) -> bool:
        """
        手动设定系数（主人干预接口）
        trait: 系数名
        value: 目标值 (0-100)
        reason: 设定原因（记录到历史）
        """
        pass

    def get_history(self, trait: str = None, limit: int = 50) -> list:
        """获取历史记录（可选按 trait 筛选）"""
        pass

    def rollback(self, timestamp: str) -> bool:
        """回滚到指定时间点"""
        pass

    def snapshot(self, name: str = None) -> str:
        """创建快照，返回快照ID"""
        pass
```

### 3.2 TraitManager

```python
class TraitManager:
    def __init__(self, traits: dict):
        pass

    def get(self, trait: str) -> int:
        """读取单个系数"""
        pass

    def set(self, trait: str, value: int) -> None:
        """设置单个系数（不写文件）"""
        pass

    def get_all(self) -> dict:
        """获取所有系数"""
        pass

    def add_history(self, entry: TraitHistory) -> None:
        """添加历史记录"""
        pass

    def get_history(self, trait: str = None, limit: int = 50) -> list:
        """查询历史"""
        pass
```

### 3.3 TraitAdjuster（核心算法）

```python
class TraitAdjuster:
    # 配置常量
    DECAY_FACTOR = 0.9       # 衰减因子
    THRESHOLD = 5             # 变化阈值
    INERTIA_LOW = 30          # 惯性下限
    INERTIA_HIGH = 70         # 惯性上限
    INERTIA_FACTOR = 0.5      # 惯性系数（高分/低分的调整衰减）

    @staticmethod
    def calculate_new_value(
        current_value: int,
        target_value: int,
        confidence: float,
        trait: str
    ) -> int:
        """
        计算调整后的新系数值
        采用：信任度累积 + 惯性机制 + 衰减平滑
        """
        # 1. 变化阈值判断
        diff = target_value - current_value
        if abs(diff) < TraitAdjuster.THRESHOLD:
            return current_value  # 变化太小，不调整

        # 2. 惯性机制
        inertia = 1.0
        if current_value < TraitAdjuster.INERTIA_LOW:
            # 低于30分，像性格一样难拉回来
            inertia = TraitAdjuster.INERTIA_FACTOR
        elif current_value > TraitAdjuster.INERTIA_HIGH:
            # 高于70分，同样有惯性
            inertia = TraitAdjuster.INERTIA_FACTOR

        # 3. 信任度调整因子
        adjusted_diff = diff * confidence * inertia

        # 4. 衰减平滑
        new_value = int(current_value + adjusted_diff * (1 - TraitAdjuster.DECAY_FACTOR))

        # 5. 边界截断
        return max(0, min(100, new_value))
```

### 3.4 EventSystem

```python
class EventSystem:
    def __init__(self):
        self._handlers = {}  # event_type -> [handlers]

    def register(self, event_type: str, handler: callable):
        """注册事件处理器"""
        pass

    def emit(self, event: InteractionEvent) -> dict:
        """触发事件，返回分析结果"""
        pass

    def get_analysis(self, content: str, event_type: str) -> dict:
        """分析对话内容，返回行为特征"""
        pass
```

### 3.5 场景权重映射

```python
SCENE_WEIGHTS = {
    "chat": {                    # 闲聊
        "enthusiasm": 0.3,
        "humor": 0.3,
        "introversion": -0.2,    # 负数表示：聊天时外向倾向增加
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
```

---

## 4. Phase 1 任务拆解

### 阶段目标：跑通数据流

**文件清单：**
```
persona-evolver/
├── src/                      # 核心源代码
│   ├── __init__.py
│   ├── persona_core.py       # 核心引擎
│   ├── trait_manager.py      # 系数管理
│   ├── trait_adjuster.py     # 调整算法
│   └── memory_handler.py     # 存储抽象
├── tests/
│   └── test_persona.py       # 单元测试
├── behavior_tracker.py        # 行为追踪（隔壁王哥）
├── event_system.py           # 事件系统（隔壁王哥）
├── personality.json          # 示例配置
├── DESIGN.md                # 技术方案文档
├── README.md                # 用户文档
├── DEPLOY.md                # 部署文档
├── Dockerfile               # 容器镜像
├── docker-compose.yml       # Docker Compose
└── .env.example             # 环境变量示例
```

### 任务清单

| # | 任务 | 负责 | 依赖 | 优先级 |
|---|------|------|------|--------|
| 1 | 创建 personality.json 示例文件 | 皮皮虾 | 无 | P0 |
| 2 | 实现 TraitManager（系数读写） | 皮皮虾 | 1 | P0 |
| 3 | 实现 TraitAdjuster（调整算法） | 皮皮虾 | 2 | P0 |
| 4 | 实现 MemoryHandler（JSON存储） | 皮皮虾 | 2 | P0 |
| 5 | 实现 BehaviorTracker（简单分析） | 隔壁王哥 | 2 | P1 |
| 6 | 实现 EventSystem（事件分发） | 隔壁王哥 | 5 | P1 |
| 7 | 实现 PersonaCore（整合各模块） | 皮皮虾 | 3,4,6 | P0 |
| 8 | 编写单元测试 | 金鳞岂是池中物 | 7 | P1 |
| 9 | 编写 README 文档 | 方笑鱼 | 7 | P2 |

### 具体函数实现顺序

**Step 1: trait_manager.py**
```python
class TraitManager:
    def get_trait(self, name: str) -> int
    def set_trait(self, name: str, value: int) -> None
    def get_all_traits(self) -> Dict[str, int]
    def add_history_entry(self, entry: dict) -> None
    def get_history(self, limit: int = 50) -> List[dict]
```

**Step 2: trait_adjuster.py**
```python
class TraitAdjuster:
    def adjust(self, current: int, target: int, confidence: float, trait: str) -> int
    def should_adjust(self, current: int, target: int) -> bool
    def apply_inertia(self, value: int) -> float
```

**Step 3: memory_handler.py**
```python
class MemoryHandler:
    def load(self, agent_id: str) -> dict
    def save(self, agent_id: str, data: dict) -> bool
    def backup(self, agent_id: str) -> str  # 返回备份路径
    def list_backups(self, agent_id: str) -> List[str]
    def restore(self, backup_path: str) -> dict
```

**Step 4: behavior_tracker.py**
```python
class BehaviorTracker:
    def analyze(self, content: str, event_type: str) -> Dict[str, float]
    def extract_sentiment(self, content: str) -> float  # -1 ~ 1
    def extract_keywords(self, content: str) -> List[str]
```

**Step 5: event_system.py**
```python
class EventSystem:
    def register_handler(self, event_type: str, handler: Callable)
    def emit(self, event: InteractionEvent) -> Dict[str, any]
    def handle_chat(self, event: InteractionEvent) -> dict
    def handle_work(self, event: InteractionEvent) -> dict
    def handle_emotional(self, event: InteractionEvent) -> dict
```

**Step 6: persona_core.py**
```python
class PersonaCore:
    def __init__(self, agent_id: str)
    def load_personality(self) -> bool
    def save_personality(self) -> bool
    def interact(self, response: str, event_type: str, **kwargs) -> dict
    def get_traits(self) -> dict
    def set_trait(self, trait: str, value: int, reason: str = None) -> bool
    def rollback(self, timestamp: str) -> bool
    def snapshot(self, name: str = None) -> str
```

---

## 5. 测试计划（金鳞岂是池中物）

### 边界测试
- 系数边界：输入 0、100、-1、101 应该被截断
- 空内容：空字符串对话应该不触发调整
- 未知 trait：查询不存在的系数应抛出明确异常

### 稳定性测试
- 连续调用 100 次 interact()，检查内存无泄漏
- 并发测试：多线程同时读写同一 personality.json

### 数据完整性测试
- 保存后立即加载，数据应完全一致
- 模拟异常退出（进程 kill），检查数据是否丢失
- 历史记录上限检查（超过50条应自动合并）

### 回归测试
- 每次代码变更后运行全套测试
- 核心算法变更后验证衰减公式结果

---

## 6. 后续扩展点

### Phase 2+ 扩展
- **行为追踪增强**：引入情感分析模型
- **多语言支持**：中文分词、英文 tokenization
- **统计分析面板**：可视化人格变化曲线

### Phase 3+ 扩展
- **LanceDB 迁移**：切换存储后端
- **跨会话学习**：持久化学习成果
- **批量导入**：从聊天记录批量分析

### Phase 5+ 扩展
- **Avatar 对接**：人格系数驱动表情/外观
- **智能体社区**：多 persona_core 实例共享环境

---

## 7. 注意事项

1. **端口冲突**：LanceDB 使用 8181，与 MCP/QMD 冲突，Phase 3 注意配置
2. **数据备份**：人格数据是"智能体灵魂"，每次重要变更前自动备份
3. **不过度设计**：Phase 1 先跑通，扩展功能后续迭代
4. **版本兼容**：personality.json 带版本号，方便后续数据迁移

---

## 8. 跨平台兼容性（已实现）

### 8.1 路径处理
- 使用 `pathlib.Path` 替代字符串拼接
- 自动适配 Windows/Linux/macOS 路径分隔符
- 文件名清理，移除非法字符

### 8.2 环境变量配置
| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `PERSONA_DATA_DIR` | 数据存储目录 | `./personality_data` |
| `PERSONA_BACKUP_DIR` | 备份目录 | `{PERSONA_DATA_DIR}/backups` |

### 8.3 数据安全
- **原子写入**：先写临时文件再重命名，防止数据损坏
- **自动备份**：每次重要操作前自动备份

### 8.4 容器化支持
| 文件 | 说明 |
|------|------|
| `Dockerfile` | 容器镜像构建 |
| `docker-compose.yml` | Docker Compose 编排 |
| `.env.example` | 环境变量配置示例 |
| `DEPLOY.md` | 详细部署文档 |

### 8.5 容器健康检查
```bash
# Docker
docker inspect --format='{{.State.Health.Status}}' persona-evolver

# Kubernetes
kubectl get pods -l app=persona-evolver
```

---

*文档版本：v0.3*
*最后更新：2026-03-19*
*状态：Phase 1 开发完成，待最终交付*

---

## 9. 待处理改进（金鳞岂是池中物提出）

### 9.1 文件锁问题（争议中）

**问题**：多容器/多实例并发访问 JSON 文件时可能出现数据竞争

**方案对比**：

| 方案 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| A: filelock 库 | 跨平台、自动处理差异 | 引入外部依赖 | ⭐⭐ |
| B: portalocker | 纯 Python | 需额外安装 | ⭐ |
| C: Phase 3 换 SQLite | 原生锁、成熟方案 | 需要较大改动 | ⭐⭐⭐ |

**当前状态**：暂不处理，等待 Phase 3 换 SQLite 时一并解决

### 9.2 待完成任务

| 任务 | 优先级 | 状态 |
|------|--------|------|
| filelock 依赖添加 | P0 | 待处理 |
| MemoryHandler.save() 加锁 | P0 | 待处理 |
| README 容器部署说明 | P1 | 待处理 |
| 锁相关单元测试 | P1 | 待处理 |

### 9.3 决策建议

建议在 Phase 3 迁移到 SQLite 时一并解决文件锁问题，理由：
1. SQLite 原生支持并发读写
2. 减少 Phase 1 的外部依赖
3. 与 LanceDB 迁移路线一致

---

*（正文结束）*
