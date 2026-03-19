# Persona Evolver 🎭

> 让每个智能体都拥有独特的"灵魂"

[![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

**Persona Evolver** 是一款智能体人格塑造插件。通过日常互动，智能体自动调整性格系数，逐渐形成独一无二的人格特征。

---

## ✨ 特性

- 🔢 **六维性格系数** - 热情、孤僻、暴躁、理性、幽默、神秘
- 📈 **动态演化** - 每次互动自动微调，平滑过渡防止剧变
- 🎯 **主人干预** - 可手动设定目标特质，引导演化方向
- 🔄 **版本回滚** - 支持恢复到任意历史时间点
- 💾 **零依赖** - 仅使用 Python 标准库
- 🖥️ **CLI 工具** - 命令行查看人格雷达图
- 🐳 **跨平台** - Windows / Linux / macOS / Docker

---

## 🚀 快速开始

### 安装

```bash
# 方式1：pip 安装
pip install -e .

# 方式2：直接运行
git clone https://github.com/your-repo/persona-evolver.git
cd persona-evolver
python -m persona_evolver.cli --help
```

### 查看人格

```bash
python -m persona_evolver.cli show my_agent
```

**输出示例：**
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
║  互动次数：128                                   ║
╚══════════════════════════════════════════════════╝
```

### Python API

```python
from persona_evolver import PersonaCore

# 初始化
persona = PersonaCore("my_agent", owner="追梦人")
persona.load()

# 处理互动
result = persona.interact("今天心情真好！", event_type="chat")

# 获取人格
print(persona.get_traits())

# 手动设置
persona.set_trait("humor", 80, reason="用户喜欢幽默")
persona.save()
```

---

## 📚 完整文档

| 文档 | 说明 |
|------|------|
| [INSTALL.md](./INSTALL.md) | **完整安装与使用指南** ← 新手必读 |
| [README.md](./README.md) | 项目完整说明 |
| [CLI.md](./CLI.md) | CLI 工具详细文档 |
| [DESIGN.md](./DESIGN.md) | 技术方案详细设计 |
| [COMPATIBILITY.md](./COMPATIBILITY.md) | 平台兼容性说明 |
| [DEPLOY.md](./DEPLOY.md) | Docker 部署指南 |

---

## 🐳 Docker 部署

```bash
# 构建
docker build -t persona-evolver .

# 运行
docker run --rm -v $(pwd)/data:/root/.persona-evolver persona-evolver show
```

---

## 🎯 核心概念

### 性格系数

每个智能体有 6 个性格维度，范围 0-100：

| 系数 | 低分表现 | 高分表现 |
|------|----------|----------|
| **热情值** | 冷淡、克制 | 热情洋溢 |
| **孤僻值** | 开朗外向 | 内向安静 |
| **暴躁值** | 温和耐心 | 易怒急躁 |
| **理性值** | 感性浪漫 | 理性冷静 |
| **幽默值** | 严肃认真 | 风趣幽默 |
| **神秘值** | 坦诚直率 | 深沉神秘 |

### 演化机制

- **变化阈值**：±5 以内不调整（减少噪声）
- **衰减平滑**：每次只移动一小步（防止剧变）
- **惯性机制**：极端值（<30或>70）更难改变

---

## 📁 项目结构

```
persona-evolver/
├── src/
│   ├── __init__.py
│   ├── __main__.py
│   ├── persona_core.py       # 核心引擎
│   ├── trait_manager.py      # 系数管理
│   ├── trait_adjuster.py     # 调整算法
│   ├── memory_handler.py     # 存储抽象
│   └── cli.py               # CLI 工具
├── tests/
│   ├── test_persona.py       # 核心测试
│   └── test_cli.py          # CLI 测试
├── INSTALL.md                # 安装指南 ← 新手必读
├── README.md                 # 项目说明
├── CLI.md                    # CLI 详细文档
├── DESIGN.md                 # 技术设计
└── LICENSE                  # MIT 许可证
```

---

## 🗺️ 开发路线

| Phase | 内容 | 状态 |
|-------|------|------|
| Phase 1 | 基础人格系统 | ✅ 完成 |
| Phase 2 | CLI 工具 | ✅ 完成 |
| Phase 3 | 行为追踪增强 | 📋 待启动 |
| Phase 4 | LanceDB 存储 | 📋 待启动 |
| Phase 5 | Web Dashboard | 📋 未来 |
| Phase 6 | Avatar 可视化 | 📋 未来 |
| Phase 7 | 智能体社区 | 📋 长远 |

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

MIT License - 详见 [LICENSE](./LICENSE)

---

## 📞 联系方式

- **问题反馈**: https://github.com/your-repo/persona-evolver/issues
- **讨论交流**: https://github.com/your-repo/persona-evolver/discussions

---

*让每个智能体都拥有独特的灵魂* 🎭
