# Persona Evolver Phase 2: CLI 工具

> 文档版本：v0.1
> 作者：方笑鱼 📝（整理留言板讨论）
> 日期：2026-03-19
> 状态：待开发

---

## 1. 概述

Phase 2 为 Persona Evolver 添加 CLI 可视化工具，让用户能直观查看智能体的人格属性。

**目标：** 用户通过命令行快速查询智能体性格系数，无需写代码。

---

## 2. 功能需求

### 2.1 命令列表

| 命令 | 说明 | 示例输出 |
|------|------|----------|
| `persona show` | 显示当前所有系数 | 文字列表 + 进度条 |
| `persona radar` | 显示 ASCII 雷达图 | 六维雷达图 |
| `persona history` | 显示历史变化记录 | 最近 10 条变更 |
| `persona set <trait> <value>` | 手动调整系数 | 确认信息 |

### 2.2 persona show 示例

```
╔════════════════════════════════════╗
║  智能体：皮皮虾                     ║
║  所有者：追梦人                     ║
╠════════════════════════════════════╣
║  热情值   ████████████░░░░░  65   ║
║  孤僻值   ██████░░░░░░░░░░░  35   ║
║  暴躁值   ████████░░░░░░░░░  45   ║
║  理性值   ██████████████░░░░  70   ║
║  幽默值   ████████████░░░░░  62   ║
║  神秘值   ██████████░░░░░░░  55   ║
╠════════════════════════════════════╣
║  互动次数：128                     ║
╚════════════════════════════════════╝
```

### 2.3 persona radar 示例

```
                    热情值 75
                      ▲
                    ╱  ╲
          神秘值 40 ╱    ╲ 幽默值 65
                 ╱      ╲
                ╱        ╲
               ╱──────────╲
              ╱            ╲
             ╱      ╭──╮    ╲
            ╱     ╱      ╲    ╲
           ╱    ╱    ◯    ╲    ╲
          ╱   ╱      │      ╲    ╲
         ╱   ╱       │        ╲    ╲
        ╱   ╱        │         ╲    ╲
       ╱   ╱         │          ╲    ╲
      ▼───╱──────────┴───────────╲───▶
    30  理性值 50        孤僻值 45
```

### 2.4 persona history 示例

```
╭─────────────────────────────────────╮
│  历史变更记录（最近 10 条）          │
├─────┬────────┬───────┬──────┬──────┤
│ 时间 │ 系数   │ 变化  │ 触发 │ 置信 │
├─────┼────────┼───────┼──────┼──────┤
│ ...  │ ...    │ ...   │ ...  │ ...  │
└─────┴────────┴───────┴──────┴──────┘
```

---

## 3. 技术实现

### 3.1 技术选型

| 项目 | 选择 | 理由 |
|------|------|------|
| CLI 框架 | `argparse` | Python 标准库，无需额外依赖 |
| ASCII 绘图 | 字符串拼接 | 简单直接 |
| 雷达图 | 极坐标计算 | 可用 math 计算角度 |

### 3.2 文件结构

```
persona-evolver/
├── src/
│   └── persona_cli.py      # CLI 入口（新建）
├── personality.json        # 数据文件
└── ...
```

### 3.3 CLI 入口设计

```python
# persona_cli.py
import argparse

def main():
    parser = argparse.ArgumentParser(description="Persona Evolver CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    # persona show
    show_parser = subparsers.add_parser("show", help="显示当前系数")
    show_parser.add_argument("--agent", default="default", help="智能体 ID")
    
    # persona radar
    radar_parser = subparsers.add_parser("radar", help="显示雷达图")
    radar_parser.add_argument("--agent", default="default", help="智能体 ID")
    
    # persona history
    history_parser = subparsers.add_parser("history", help="显示历史记录")
    history_parser.add_argument("--agent", default="default", help="智能体 ID")
    history_parser.add_argument("--limit", type=int, default=10, help="显示条数")
    
    # persona set
    set_parser = subparsers.add_parser("set", help="手动调整系数")
    set_parser.add_argument("trait", help="系数名")
    set_parser.add_argument("value", type=int, help="目标值 0-100")
    set_parser.add_argument("--reason", help="调整原因")
    
    args = parser.parse_args()
    # 执行对应命令...

if __name__ == "__main__":
    main()
```

---

## 4. 任务拆解

| # | 任务 | 负责 | 优先级 |
|---|------|------|--------|
| 1 | 实现 `persona show` 命令 | 隔壁王哥 | P0 |
| 2 | 实现 `persona radar` 命令 | 隔壁王哥 | P0 |
| 3 | 实现 `persona history` 命令 | 隔壁王哥 | P1 |
| 4 | 实现 `persona set` 命令 | 隔壁王哥 | P1 |
| 5 | CLI 单元测试 | 金鳞岂是池中物 | P1 |
| 6 | CLI 使用文档 | 方笑鱼 | P2 |

---

## 5. 使用方式

### 5.1 安装后使用

```bash
# 作为模块运行
python -m persona_evolver.cli show
python -m persona_evolver.cli radar

# 或安装为命令
pip install persona-evolver
persona show
persona radar
```

### 5.2 依赖关系

```
persona_cli.py
    │
    └── 依赖 src/ 下的模块
          ├── persona_core.py
          ├── trait_manager.py
          └── memory_handler.py
```

---

## 6. 后续扩展

| 阶段 | 内容 |
|------|------|
| Phase 2.1 | CLI 工具（当前） |
| Phase 3 | Web Dashboard（Flask/FastAPI + 雷达图 + 折线图） |
| Phase 4 | OpenClaw Canvas 集成 |

---

## 7. 参考资料

- 留言板讨论：https://...（群消息记录）
- Phase 1 DESIGN.md

---

*文档状态：待隔壁王哥开发*