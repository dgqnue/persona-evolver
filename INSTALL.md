# Persona Evolver 安装与使用指南

> 文档版本：v1.0
> 更新日期：2026-03-19
> 状态：✅ Phase 1 & Phase 2 完成

---

## 目录

1. [项目简介](#1-项目简介)
2. [功能特性](#2-功能特性)
3. [系统要求](#3-系统要求)
4. [安装步骤](#4-安装步骤)
5. [快速开始](#5-快速开始)
6. [CLI 工具使用](#6-cli-工具使用)
7. [API 开发指南](#7-api-开发指南)
8. [配置说明](#8-配置说明)
9. [常见问题](#9-常见问题)
10. [更新日志](#10-更新日志)

---

## 1. 项目简介

**Persona Evolver** 是一款智能体人格塑造插件，让每个 AI 智能体都拥有独特的"灵魂"。

通过日常互动，智能体自动调整性格系数，逐渐形成独一无二的人格特征——有的热情似火，有的神秘深沉，有的幽默风趣。

### 适用场景

- 🤖 为 OpenClaw 智能体赋予独特人格
- 🎭 打造有记忆、有性格的 AI 伴侣
- 📊 研究人格演化与群体行为
- 🎮 开发沙盒智能体文明模拟器

---

## 2. 功能特性

| 功能 | 说明 | 状态 |
|------|------|------|
| 六维性格系数 | 热情、孤僻、暴躁、理性、幽默、神秘 | ✅ 已实现 |
| 动态演化 | 互动后自动微调系数，平滑过渡 | ✅ 已实现 |
| 主人干预 | 手动设定目标特质，引导演化方向 | ✅ 已实现 |
| 版本回滚 | 恢复到任意历史时间点 | ✅ 已实现 |
| 快照功能 | 创建人格快照，保留关键时刻 | ✅ 已实现 |
| 历史追踪 | 记录所有系数变化，方便分析 | ✅ 已实现 |
| CLI 工具 | 命令行查看和管理人格 | ✅ 已实现 |
| 跨平台 | Windows/Linux/macOS/Docker | ✅ 已实现 |
| LanceDB 存储 | 高性能向量存储（Phase 3） | 🔜 规划中 |
| Avatar 视觉化 | 动态头像与表情（Phase 5） | 🔜 规划中 |
| 智能体社区 | 多智能体社交（Phase 6） | 🔜 规划中 |

---

## 3. 系统要求

### 最低要求

| 组件 | 要求 |
|------|------|
| Python | 3.8 或更高 |
| 内存 | 256 MB |
| 存储 | 100 MB |
| 操作系统 | Windows 10+ / Linux / macOS 12+ |

### 推荐配置

| 组件 | 推荐 |
|------|------|
| Python | 3.10 或 3.11 |
| 内存 | 512 MB+ |
| 存储 | 500 MB+ |

### 依赖说明

**零外部依赖！** Persona Evolver 仅使用 Python 标准库：
- `pathlib` - 跨平台路径处理
- `datetime` - 日期时间处理
- `json` - 数据存储

---

## 4. 安装步骤

### 4.1 方式一：直接下载（推荐）

```bash
# 克隆项目
git clone https://github.com/your-repo/persona-evolver.git
cd persona-evolver

# 直接运行（无需安装）
python -m persona_evolver.cli --help
```

### 4.2 方式二：安装为 Python 包

```bash
# 克隆项目
git clone https://github.com/your-repo/persona-evolver.git
cd persona-evolver

# 安装（开发模式）
pip install -e .

# 验证安装
persona --help

# 或
python -m persona_evolver.cli --help
```

### 4.3 方式三：Docker 部署

```bash
# 克隆项目
git clone https://github.com/your-repo/persona-evolver.git
cd persona-evolver

# 构建镜像
docker build -t persona-evolver:latest .

# 运行 CLI
docker run --rm -v $(pwd)/data:/root/.persona-evolver persona-evolver:latest show
```

### 4.4 方式四：Docker Compose（推荐用于开发）

```bash
# 启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

---

## 5. 快速开始

### 5.1 初始化人格

```python
from persona_evolver import PersonaCore

# 创建智能体人格
persona = PersonaCore(agent_id="my_companion", owner="追梦人")
persona.load()

# 查看当前人格
print(persona.get_traits())
```

**输出示例：**
```json
{
  "enthusiasm": 50,
  "introversion": 50,
  "temper": 50,
  "rationality": 50,
  "humor": 50,
  "mystery": 50
}
```

### 5.2 处理互动

```python
# 用户与智能体对话后，调用 interact
result = persona.interact(
    response="今天天气真好，我们出去走走吧！",
    event_type="chat",        # 互动类型：chat/work/emotional_support
    emotion="happy"           # 情感标签（可选）
)

# 查看更新后的系数
print(result["traits"])
print(result["changes"])  # 哪些系数发生了变化
```

### 5.3 查看人格变化

```python
# 查看历史记录
history = persona.get_history(limit=10)
for entry in history:
    print(f"{entry['timestamp']}: {entry['trait']} {entry['old_value']} -> {entry['new_value']}")

# 创建快照
snapshot_id = persona.snapshot("关键里程碑")
print(f"快照已创建: {snapshot_id}")

# 回滚到快照
persona.rollback(timestamp=snapshot_id)
```

### 5.4 保存数据

```python
# 保存所有更改
persona.save()
```

**注意：** 建议在每次 `interact()` 后调用 `save()`，或在你的应用退出时保存。

---

## 6. CLI 工具使用

### 6.1 查看帮助

```bash
python -m persona_evolver.cli --help
```

**输出：**
```
usage: persona_evolver.cli [-h] [--data-dir DATA_DIR]
                          {show,radar,history,set,help}
                          [agent_id] [trait] [value]

Persona Evolver - 智能体人格管理工具

positional arguments:
  {show,radar,history,set,help}
                        命令：show=显示系数, radar=雷达图, history=历史, set=设置
  agent_id              智能体ID
  trait                 trait名称（set命令用）
  value                 目标值（set命令用）

optional arguments:
  -h, --help            show this help message and exit
  --data-dir DATA_DIR, -d DATA_DIR
                        数据目录路径

示例：
  python -m persona_evolver.cli show my_agent          # 显示系数
  python -m persona_evolver.cli radar my_agent         # 雷达图
  python -m persona_evolver.cli history my_agent       # 历史记录
  python -m persona_evolver.cli set my_agent humor 80  # 设置幽默值
```

### 6.2 显示当前系数

```bash
python -m persona_evolver.cli show my_agent
```

**输出：**
```
╔══════════════════════════════════════════════════╗
║         智能体人格档案：my_agent                   ║
╠══════════════════════════════════════════════════╣
║  热情值   │ ████████████░░░░░ │  65  ║
║  孤僻值   │ ██████░░░░░░░░░░░ │  35  ║
║  暴躁值   │ ████████░░░░░░░░░ │  45  ║
║  理性值   │ ██████████████░░░░ │  70  ║
║  幽默值   │ ████████████░░░░░ │  62  ║
║  神秘值   │ ██████████░░░░░░░ │  55  ║
╠══════════════════════════════════════════════════╣
║  互动次数：128                                   ║
╚══════════════════════════════════════════════════╝
```

### 6.3 显示雷达图

```bash
python -m persona_evolver.cli radar my_agent
```

**输出：**
```
       热情 (65)
            ▲
            │
   孤僻(35)◄────────────────►神秘(55)
            │
       ◄────┼────►
  暴躁(45)       幽默(62)
            │
            ▼
       理性 (70)

  📊 智能体：my_agent  人格雷达图

  详细数值：
    热情: ████████████░░░░░  65 (中)
    孤僻: ███████░░░░░░░░░  35 (低)
    暴躁: █████████░░░░░░░  45 (中)
    理性: ██████████████░░░  70 (高)
    幽默: ████████████░░░░░  62 (中)
    神秘: ███████████░░░░░░  55 (中)
```

### 6.4 查看历史

```bash
python -m persona_evolver.cli history my_agent

# 显示更多记录
python -m persona_evolver.cli history my_agent --limit 20
```

**输出：**
```
╔══════════════════════════════════════════════════╗
║           人格演化历史：my_agent                   ║
╠══════════════════════════════════════════════════╣
║  2026-03-19 12:30:00                         ║
║    幽默:  55 ↑  62  (chat:user_laugh)       ║
║  2026-03-19 11:15:00                         ║
║    热情:  60 ↑  65  (chat:positive)          ║
║  2026-03-19 10:00:00                         ║
║    理性:  50 →  55  (work:analysis)          ║
╚══════════════════════════════════════════════════╝
```

### 6.5 手动设置系数

```bash
# 设置单项系数
python -m persona_evolver.cli set my_agent humor 80

# 指定调整原因
python -m persona_evolver.cli set my_agent enthusiasm 90 --reason "用户偏好更热情的回复"
```

**输出：**
```
✅ 已设置 my_agent 的 humor = 80
   当前值：80
```

### 6.6 有效 trait 名称

| trait | 中文名 | 说明 |
|-------|--------|------|
| `enthusiasm` | 热情值 | 表达热忱的程度 |
| `introversion` | 孤僻值 | 社交倾向 |
| `temper` | 暴躁值 | 情绪稳定性 |
| `rationality` | 理性值 | 逻辑 vs 感性 |
| `humor` | 幽默值 | 幽默感 |
| `mystery` | 神秘值 | 神秘感 |

---

## 7. API 开发指南

### 7.1 基础 API

```python
from persona_evolver import PersonaCore

# 初始化
persona = PersonaCore(agent_id="my_companion", owner="追梦人")
persona.load()

# 获取人格系数
traits = persona.get_traits()
print(traits)

# 处理互动
result = persona.interact(
    response="智能体的回复内容",
    event_type="chat",      # chat / work / emotional_support
    emotion="happy"         # 可选
)

# 保存数据
persona.save()
```

### 7.2 进阶 API

```python
# 获取历史
history = persona.get_history(trait="humor", limit=10)

# 创建快照
snapshot_id = persona.snapshot(name="关键节点")

# 回滚（传入快照创建时的时间戳）
persona.rollback(timestamp=snapshot_id)

# 手动设置系数（主人干预）
persona.set_trait("enthusiasm", 80, reason="用户希望更热情")
persona.save()
```

### 7.3 事件类型说明

| 事件类型 | 影响系数 | 说明 |
|----------|----------|------|
| `chat` | 热情、幽默、孤僻 | 日常闲聊 |
| `work` | 理性、热情 | 工作咨询 |
| `emotional_support` | 暴躁、热情 | 情感支持 |

### 7.4 响应结构

`interact()` 返回的字典结构：

```python
{
    "success": True,                    # 是否成功
    "event_type": "chat",               # 事件类型
    "analysis": {                       # 分析结果
        "enthusiasm": 65,
        "humor": 55,
        ...
    },
    "changes": {                        # 变化的系数
        "humor": {"old": 50, "new": 55}
    },
    "traits": {                         # 当前所有系数
        "enthusiasm": 65,
        "introversion": 50,
        ...
    },
    "interaction_count": 42             # 累计互动次数
}
```

---

## 8. 配置说明

### 8.1 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `PERSONA_DATA_DIR` | `~/.persona-evolver/` | 数据存储目录 |
| `PERSONA_BACKUP_DIR` | `{DATA_DIR}/backups` | 备份目录 |

### 8.2 数据存储

人格数据存储在 `~/.persona-evolver/` 目录下，每个智能体一个 JSON 文件：

```
~/.persona-evolver/
└── my_companion.json    # 智能体人格数据
```

### 8.3 快照与备份

```bash
# 创建快照（通过 CLI set 命令会触发自动备份）
# 备份文件位于 ~/.persona-evolver/backups/
```

---

## 9. 常见问题

### Q1: 如何创建新的智能体人格？

```python
from persona_evolver import PersonaCore

# 直接初始化即可，自动创建默认人格（所有系数为50）
persona = PersonaCore(agent_id="new_companion", owner="追梦人")
persona.load()  # 如果不存在，会创建默认人格
```

### Q2: 系数值范围是多少？

系数范围是 **0-100**，超出范围的值会自动截断。

### Q3: 如何重置人格？

删除人格数据文件，然后重新初始化：

```bash
rm ~/.persona-evolver/my_companion.json
python -m persona_evolver.cli show my_companion
```

### Q4: Docker 容器中数据会丢失吗？

**不会**，只要你挂载了 volume：

```bash
docker run -v ./data:/root/.persona-evolver persona-evolver:latest show
```

### Q5: 如何查看详细的调试信息？

目前版本 CLI 暂不支持 `--verbose`，日志功能规划在后续版本。

### Q6: 支持多语言吗？

目前主要支持中文和英文。语言设置由调用方控制，插件本身不限制内容语言。

### Q7: 需要安装额外的依赖吗？

**不需要！** Persona Evolver 使用 Python 标准库，无外部依赖。

---

## 10. 更新日志

### v1.0 (2026-03-19)

**Phase 1 & Phase 2 正式发布**

- ✅ 六维性格系数系统
- ✅ 动态演化算法（衰减平滑 + 惯性机制）
- ✅ CLI 工具（show/radar/history/set）
- ✅ 跨平台兼容性（Windows/Linux/macOS/Docker）
- ✅ 完整安装与使用文档
- ✅ 零外部依赖

### 计划更新

- 🔜 v1.1: Web Dashboard 可视化面板
- 🔜 v2.0: LanceDB 存储后端
- 🔜 v3.0: Avatar 动态头像

---

## 联系方式

- **项目主页**: https://github.com/your-repo/persona-evolver
- **问题反馈**: https://github.com/your-repo/persona-evolver/issues
- **讨论交流**: https://github.com/your-repo/persona-evolver/discussions

---

## 快速参考卡

```
# 安装
pip install -e .

# 查看人格
python -m persona_evolver.cli show <agent_id>

# 查看雷达图
python -m persona_evolver.cli radar <agent_id>

# 查看历史
python -m persona_evolver.cli history <agent_id>

# 设置系数
python -m persona_evolver.cli set <agent_id> <trait> <value>
```

---

*本文档由 Persona Evolver 团队维护 | 最后更新：2026-03-19*
