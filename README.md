# Persona Evolver

让每个智能体都拥有独特的"灵魂"，通过与同伴的日常互动，逐渐形成自己的性格、习惯和偏好，成为真正有温度的伙伴。

---

## 概述

**Persona Evolver** 是一个智能体人格塑造插件。它为每个智能体维护一组性格系数（0-100），通过日常互动自动微调这些系数，让智能体逐渐形成独特的"人格"。

### 核心特性

- 🔢 **六维性格系数**：热情、孤僻、暴躁、理性、幽默、神秘
- 📈 **动态演化**：每次互动后自动微调，防止剧变
- 🎯 **主人干预**：可手动设定目标特质
- 🔄 **版本回滚**：支持恢复到历史任意时间点
- 💾 **持久化存储**：Phase 1 使用 JSON，Phase 3 升级为 LanceDB
- 🖥️ **CLI 工具**：命令行查看和管理人格系数

---

## 快速开始

### 安装

```bash
# 克隆项目
git clone <repository-url>
cd persona-evolver

# 或直接使用
python persona_cli.py --help
```

### 基本用法

```python
from persona_core import PersonaCore

# 初始化
persona = PersonaCore("皮皮虾")
persona.load()

# 处理一次互动
result = persona.interact("今天心情真好！", event_type="chat")
print(result["updated_traits"])

# 获取当前人格
print(persona.get_traits())

# 手动设定系数
persona.set_trait("humor", 80, reason="用户喜欢幽默风格")

# 保存
persona.save()
```

---

## CLI 工具

### 查看人格系数

```bash
# 查看当前智能体的人格系数
python persona_cli.py show

# 指定智能体
python persona_cli.py --agent 皮皮虾 show

# 指定数据目录
python persona_cli.py --agent 皮皮虾 --data-dir ./data show
```

**输出示例：**
```
皮皮虾 的人格特质
========================================
🔥 热情值      [███████████████░░░░░]  75
🌙 内向值      [██████████░░░░░░░░░░]  50
⚡ 暴躁值      [██████████░░░░░░░░░░]  50
🧠 理性值      [██████████░░░░░░░░░░]  50
😂 幽默值      [███████████████░░░░░]  80
🎭 神秘值      [██████████░░░░░░░░░░]  50
========================================
互动次数：128
```

### 查看雷达图

```bash
python persona_cli.py --agent 皮皮虾 radar
```

**输出示例：**
```
皮皮虾 - 性格雷达图
==================================================
          热情    幽默    理性    暴躁    内向    神秘  
 90                                     
 80   ○                                 
 70   ●                                 
 60                                     
 50         ●     ●     ●     ●     ●   
 40                                     
 30                                     
 20                                     
 10                                     
          ────────────────────────────────────
            热情    幽默    理性    暴躁    内向    神秘  
          数值：75 / 80 / 50 / 50 / 50 / 50
==================================================
```

### 查看历史记录

```bash
# 查看最近10条历史
python persona_cli.py history

# 指定条数
python persona_cli.py history 20
```

**输出示例：**
```
皮皮虾 - 最近 5 条历史记录
============================================================
2026-03-19 12:30 [🔥 热情值] 50 → 75 (+25) [manual_set]
2026-03-19 11:15 [😂 幽默值] 60 → 65 (+5) [chat:user_laugh]
2026-03-19 10:00 [🧠 理性值] 50 → 55 (+5) [work:analysis]
============================================================
```

### 手动设置系数

```bash
# 设置幽默值为80
python persona_cli.py set humor 80

# 设置理性值为90
python persona_cli.py set rationality 90
```

**有效 trait 名称：**
| trait | 说明 |
|-------|------|
| `enthusiasm` | 热情值 |
| `introversion` | 内向值 |
| `temper` | 暴躁值 |
| `rationality` | 理性值 |
| `humor` | 幽默值 |
| `mystery` | 神秘值 |

### 创建备份

```bash
python persona_cli.py backup
```

**输出示例：**
```
✅ 备份已创建：/home/user/.persona-evolver/backups/皮皮虾/personality_20260319_131500.json
```

---

## CLI 完整帮助

```bash
$ python persona_cli.py --help

usage: persona_cli.py [-h] [--agent AGENT] [-d DATA_DIR]
                      {show,radar,history,set,backup} ...

Persona Evolver CLI - 查看和管理智能体人格

positional arguments:
  {show,radar,history,set,backup}
                        子命令
    show                显示当前人格系数
    radar               显示 ASCII 雷达图
    history             显示历史变化
    set                 设置系数
    backup              创建备份

options:
  -h, --help            show this help message
  --agent, -a           智能体ID (默认: 皮皮虾)
  --data-dir, -d        数据目录 (默认: ~/.persona-evolver/)
```

---

## API 参考

### PersonaCore

主类，统一入口。

| 方法 | 说明 |
|------|------|
| `PersonaCore(agent_id, data_dir)` | 初始化，agent_id 唯一标识 |
| `load()` | 从文件加载人格数据 |
| `save()` | 保存人格数据到文件 |
| `interact(response, event_type)` | 处理互动，返回系数变化 |
| `get_traits()` | 获取当前所有系数 |
| `set_trait(trait, value, reason)` | 手动设定系数 |
| `get_history(trait, limit)` | 获取历史记录 |
| `snapshot(name)` | 创建快照 |
| `backup()` | 创建备份 |

### 互动类型 (event_type)

| 类型 | 说明 | 主要影响系数 |
|------|------|-------------|
| `chat` | 闲聊 | 热情、幽默、内向 |
| `work` | 工作咨询 | 理性、热情 |
| `emotional_support` | 情感支持 | 暴躁、热情 |

---

## 性格系数说明

每个系数范围 0-100：

| 系数 | 低分表现 | 高分表现 |
|------|----------|----------|
| **热情值** (enthusiasm) | 冷淡、克制 | 热情洋溢 |
| **内向值** (introversion) | 开朗外向 | 内向安静 |
| **暴躁值** (temper) | 温和耐心 | 易怒急躁 |
| **理性值** (rationality) | 感性浪漫 | 理性冷静 |
| **幽默值** (humor) | 严肃认真 | 风趣幽默 |
| **神秘值** (mystery) | 坦诚直率 | 深沉神秘 |

---

## 项目结构

```
persona-evolver/
├── persona_core.py       # 核心引擎
├── trait_manager.py      # 系数管理
├── trait_adjuster.py     # 调整算法
├── behavior_tracker.py   # 行为追踪
├── event_system.py       # 事件系统
├── memory_handler.py     # 存储抽象
├── persona_cli.py        # CLI 工具
├── personality.json      # 示例配置
├── tests/
│   └── test_persona.py   # 单元测试
├── DESIGN.md            # 详细技术方案
├── SPEC.md              # 项目规格说明
├── COMPATIBILITY.md     # 平台兼容性说明
├── DEPLOY.md            # 部署文档
└── README.md            # 本文档
```

---

## 开发阶段

| Phase | 内容 | 状态 |
|-------|------|------|
| Phase 1 | 基础人格系统 | ✅ 完成 |
| Phase 2 | CLI 工具 | ✅ 完成 |
| Phase 3 | 行为追踪增强 | 📋 待启动 |
| Phase 4 | 记忆整合（LanceDB） | 📋 待启动 |
| Phase 5 | Web Dashboard | 📋 未来规划 |
| Phase 6 | Avatar 可视化 | 📋 未来规划 |
| Phase 7 | 智能体社区 | 📋 长远规划 |

---

## 与 OpenClaw 集成

```python
from persona_core import PersonaCore

class PersonaEvolverPlugin:
    def __init__(self, agent_id, data_dir=None):
        self.persona = PersonaCore(agent_id, data_dir)
        self.persona.load()

    def on_response(self, response, event_type="chat"):
        result = self.persona.interact(response, event_type)
        self.persona.save()
        return result
```

---

## 注意事项

- 数据目录默认 `~/.persona-evolver/`，可通过环境变量 `PERSONA_DATA_DIR` 或 `--data-dir` 修改
- 容器环境建议挂载持久化存储到 `~/.persona-evolver/`
- 系数变化有阈值保护（±5 以内不调整）
- 高于 70 或低于 30 的系数有"惯性"，更难回归中值
- 建议定期调用 `save()` 保存变化

---

## 容器部署

```bash
# 构建镜像
docker build -t persona-evolver .

# 运行（需要挂载数据目录）
docker run -v ./personality_data:/root/.persona-evolver persona-evolver show
```

详见 [DEPLOY.md](./DEPLOY.md)

---

## 许可证

MIT

---

*文档版本：v0.3*
*最后更新：2026-03-19*
