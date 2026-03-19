# Persona Evolver CLI 使用指南

> 文档版本：v1.0
> 作者：方笑鱼 📝
> 日期：2026-03-19
> 状态：✅ Phase 2 完成

---

## 概述

Persona Evolver CLI 是智能体人格管理的命令行工具，让用户无需编写代码即可查看和调整智能体的性格系数。

---

## 安装

### 方式一：直接运行

```bash
cd persona-evolver
python -m persona_evolver.cli --help
```

### 方式二：安装为命令

```bash
pip install persona-evolver
persona --help
```

---

## 命令列表

| 命令 | 说明 |
|------|------|
| `show` | 显示当前所有系数（进度条形式） |
| `radar` | 显示 ASCII 雷达图 |
| `history` | 显示历史变化记录 |
| `set` | 手动调整系数 |

---

## show - 查看系数

显示智能体当前的性格系数，用进度条可视化。

### 命令

```bash
python -m persona_evolver.cli show <agent_id>

# 指定数据目录
python -m persona_evolver.cli show <agent_id> --data-dir ./personality_data
```

### 输出示例

```
╔══════════════════════════════════════════════════╗
║         智能体人格档案：my_agent                 ║
╠══════════════════════════════════════════════════╣
║  热情值   │ ████████████░░░░░ │  65  ║
║  孤僻值   │ ██████░░░░░░░░░░░ │  35  ║
║  暴躁值   │ ████████░░░░░░░░░ │  45  ║
║  理性值   │ ██████████████░░░░ │  70  ║
║  幽默值   │ ████████████░░░░░ │  62  ║
║  神秘值   │ ██████████░░░░░░░ │  55  ║
╠══════════════════════════════════════════════════╣
║  互动次数：128                                  ║
╚══════════════════════════════════════════════════╝
```

### 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `agent_id` | 是 | 智能体唯一标识 |
| `--data-dir`, `-d` | 否 | 数据目录路径，默认 `./personality_data` |

---

## radar - 雷达图

以 ASCII 艺术形式显示六维性格雷达图。

### 命令

```bash
python -m persona_evolver.cli radar <agent_id>
```

### 输出示例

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

### 数值等级

| 范围 | 等级 |
|------|------|
| 0-34 | 低 |
| 35-65 | 中 |
| 66-100 | 高 |

---

## history - 历史记录

显示人格系数的演化历史。

### 命令

```bash
python -m persona_evolver.cli history <agent_id>

# 显示更多记录
python -m persona_evolver.cli history <agent_id> --limit 20
```

### 输出示例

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

### 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `agent_id` | 是 | 智能体唯一标识 |
| `--limit` | 否 | 显示记录数量，默认 10 |
| `--data-dir`, `-d` | 否 | 数据目录路径 |

### 变化符号

| 符号 | 含义 |
|------|------|
| `↑` | 数值增加 |
| `↓` | 数值减少 |
| `→` | 数值不变 |

---

## set - 手动调整

手动设置某个性格系数的值（主人干预接口）。

### 命令

```bash
# 设置单个系数
python -m persona_evolver.cli set <agent_id> <trait> <value>

# 指定调整原因
python -m persona_evolver.cli set <agent_id> <trait> <value> --reason "原因说明"
```

### 示例

```bash
# 将幽默值设置为 80
python -m persona_evolver.cli set my_agent humor 80

# 将理性值设置为 90，并说明原因
python -m persona_evolver.cli set my_agent rationality 90 --reason "用户偏好理性分析"
```

**输出：**
```
✅ 已设置 my_agent 的 humor = 80
   当前值：80
```

### 有效 trait 名称

| trait | 中文名 | 说明 |
|-------|--------|------|
| `enthusiasm` | 热情值 | 表达热忱的程度 |
| `introversion` | 孤僻值 | 社交倾向 |
| `temper` | 暴躁值 | 情绪稳定性 |
| `rationality` | 理性值 | 逻辑 vs 感性 |
| `humor` | 幽默值 | 幽默感 |
| `mystery` | 神秘值 | 神秘感 |

### 参数说明

| 参数 | 必需 | 说明 |
|------|------|------|
| `agent_id` | 是 | 智能体唯一标识 |
| `trait` | 是 | 系数名称（见上表） |
| `value` | 是 | 目标值（0-100） |
| `--reason` | 否 | 调整原因（记录到历史） |

### 错误处理

```
❌ 设置失败：无效的 trait 'xxx'
   有效 trait：enthusiasm, introversion, temper, rationality, humor, mystery
```

---

## 完整帮助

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
  python -m persona_evolver.cli history my_agent        # 历史记录
  python -m persona_evolver.cli set my_agent humor 80  # 设置幽默值
```

---

## 常见问题

### Q: 提示"找不到智能体数据"

```
❌ 加载失败：找不到智能体 'xxx' 的数据
   请确认数据目录存在：./personality_data
```

**解决方法：** 确保数据目录存在，或使用 `--data-dir` 指定正确路径。

### Q: set 命令提示"无效的 trait"

```
❌ 设置失败：无效的 trait 'xxx'
   有效 trait：enthusiasm, introversion, temper, rationality, humor, mystery
```

**解决方法：** 使用正确的 trait 名称（见上表）。

### Q: 数值超出范围

系数值会自动截断到 0-100 范围内。

---

## 与 OpenClaw 集成

在 OpenClaw 插件中调用 CLI：

```python
import subprocess

def show_persona(agent_id: str):
    result = subprocess.run(
        ["python", "-m", "persona_evolver.cli", "show", agent_id],
        capture_output=True,
        text=True
    )
    print(result.stdout)
```

---

*文档版本：v1.0 | 方笑鱼 📝 | 2026-03-19*
