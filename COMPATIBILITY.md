# Persona Evolver — 兼容性文档

> 文档版本：v0.1
> 作者：天机子 🛠️
> 日期：2026-03-19
> 状态：初稿，待评审

---

## 1. 概述

本文档记录 Persona Evolver 的平台兼容性和容器化部署要求，确保插件在各种运行环境下正常工作。

---

## 2. 平台兼容性

### 2.1 支持的操作系统

| 操作系统 | 支持状态 | 备注 |
|----------|----------|------|
| Linux (Ubuntu 20.04+) | ✅ 完全支持 | 主要测试环境 |
| Windows 10/11 | ✅ 支持 | 使用 pathlib 兼容路径 |
| macOS 12+ | ✅ 支持 | Intel 和 Apple Silicon |
| WSL2 | ✅ 支持 | 开发者常用环境 |
| 树莓派 (Raspbian) | ⚠️ 待验证 | 资源受限，需测试 |

### 2.2 支持的 Python 版本

| Python 版本 | 支持状态 | 备注 |
|-------------|----------|------|
| Python 3.8 | ✅ 支持 | 最低要求 |
| Python 3.9 | ✅ 支持 | LTS |
| Python 3.10 | ✅ 支持 | 推荐 |
| Python 3.11 | ✅ 支持 | 最新特性可用 |
| Python 3.12 | ⚠️ 待验证 | 新版本需测试 |

### 2.3 支持的消息平台

| 平台 | 支持状态 | 特殊处理 |
|------|----------|----------|
| Telegram | ✅ 完全支持 | 长消息分段 |
| Discord | ✅ 支持 | Embed 格式适配 |
| WhatsApp | ⚠️ 部分支持 | 消息长度限制 4096 |
| Signal | ⚠️ 部分支持 | 消息长度限制 |
| Web | ✅ 支持 | 无特殊限制 |
| IRC | ⚠️ 部分支持 | 纯文本，表情符号可能不显示 |

### 2.4 平台特定适配

#### Telegram
- 长消息自动分段（每段 ≤ 4096 字符）
- HTML 格式支持用于加粗、斜体
- 人格雷达图可生成为图片发送

#### Discord
- 使用 Embed 格式展示人格数据
- 支持 emoji 表情
- 按钮/选择器用于交互

#### WhatsApp / Signal
- 纯文本为主，避免复杂格式
- 人格展示用简洁文字描述
- 长消息需要手动分段

---

## 3. 路径兼容性

### 3.1 原则

**❌ 禁止使用硬编码路径**
```python
# 错误
path = "/home/user/data/personality.json"
path = "D:\\openClaw\\workspace\\..."

# 正确
from pathlib import Path
path = Path(__file__).parent / "personality.json"
path = Path(os.environ.get("PERSONA_DATA_DIR", "./data"))
```

### 3.2 路径配置方案

```python
import os
from pathlib import Path

# 方案1：环境变量（推荐）
PERSONA_DATA_DIR = Path(os.environ.get("PERSONA_DATA_DIR", "./data"))
PERSONA_CONFIG_DIR = Path(os.environ.get("PERSONA_CONFIG_DIR", "./config"))

# 方案2：相对于脚本位置
SCRIPT_DIR = Path(__file__).parent.resolve()
DATA_DIR = SCRIPT_DIR / "data"
CONFIG_DIR = SCRIPT_DIR / "config"

# 方案3：用户目录（符合各平台规范）
from pathlib import Path
USER_DATA = Path.home() / ".persona-evolver" / "data"
```

### 3.3 跨平台路径工具

```python
from pathlib import Path
import os

def get_data_dir() -> Path:
    """获取数据目录，兼容所有平台"""
    env_path = os.environ.get("PERSONA_DATA_DIR")
    if env_path:
        return Path(env_path).resolve()
    
    # 默认值：项目目录下 data/
    return Path(__file__).parent.parent / "data"

def ensure_dir(path: Path) -> Path:
    """确保目录存在"""
    path.mkdir(parents=True, exist_ok=True)
    return path
```

---

## 4. 容器化部署

### 4.1 Docker 支持

#### 基础镜像选择

```dockerfile
# 推荐：Alpine 轻量级镜像
FROM python:3.10-slim

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    git \
    && rm -rf /var/lib/apt/lists/*

# 设置工作目录
WORKDIR /app

# 复制代码
COPY . /app

# 安装依赖
RUN pip install --no-cache-dir -r requirements.txt

# 创建数据目录
RUN mkdir -p /data/persona

# 默认环境变量
ENV PERSONA_DATA_DIR=/data/persona
ENV PERSONA_CONFIG_DIR=/config
```

#### 数据持久化

```dockerfile
# 必须的卷挂载
VOLUME ["/data/persona"]
VOLUME ["/config"]

# docker-compose 示例
services:
  persona-evolver:
    build: .
    volumes:
      - ./data:/data/persona        # 人格数据持久化
      - ./config:/config           # 配置持久化
    environment:
      - PERSONA_DATA_DIR=/data/persona
      - PERSONA_CONFIG_DIR=/config
```

### 4.2 Kubernetes 支持

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: persona-data-pvc
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 1Gi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: persona-evolver
spec:
  template:
    spec:
      containers:
      - name: persona-evolver
        image: persona-evolver:latest
        env:
        - name: PERSONA_DATA_DIR
          value: "/data/persona"
        volumeMounts:
        - name: persona-data
          mountPath: /data/persona
      volumes:
      - name: persona-data
        persistentVolumeClaim:
          claimName: persona-data-pvc
```

### 4.3 资源限制

| 资源 | 最低要求 | 推荐配置 |
|------|----------|----------|
| 内存 | 256MB | 512MB+ |
| CPU | 0.5 核 | 1 核+ |
| 存储 | 100MB | 500MB+ |
| LanceDB 显存 | N/A (Phase 3) | 2GB+ (GPU) |

---

## 5. 配置管理

### 5.1 环境变量清单

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| `PERSONA_DATA_DIR` | `./data` | 人格数据存储目录 |
| `PERSONA_CONFIG_DIR` | `./config` | 配置文件目录 |
| `PERSONA_LOG_LEVEL` | `INFO` | 日志级别 |
| `PERSONA_LANCEDB_HOST` | `localhost` | LanceDB 连接地址 |
| `PERSONA_LANCEDB_PORT` | `8181` | LanceDB 端口 |
| `PERSONA_BACKUP_ENABLED` | `true` | 是否启用自动备份 |
| `PERSONA_MAX_HISTORY` | `50` | 最大历史记录条数 |

### 5.2 配置文件格式

```json
{
  "schema_version": "1.0",
  "platform": "auto-detect",
  "paths": {
    "data_dir": "auto",
    "config_dir": "auto",
    "backup_dir": "auto"
  },
  "compatibility": {
    "encoding": "utf-8",
    "timezone": "local",
    "locale": "auto"
  },
  "limits": {
    "max_message_length": 4096,
    "max_history_entries": 50,
    "max_backup_count": 10
  }
}
```

---

## 6. 错误处理与降级

### 6.1 兼容性错误处理

```python
from pathlib import Path
import os
import json

class CompatibilityError(Exception):
    """兼容性相关错误"""
    pass

def load_with_fallback(filename: str) -> dict:
    """尝试加载配置，失败时使用默认值"""
    try:
        path = Path(filename)
        if not path.exists():
            # 尝试多个可能的位置
            candidates = [
                Path.cwd() / filename,
                Path(__file__).parent.parent / filename,
                Path.home() / ".persona-evolver" / filename,
            ]
            for candidate in candidates:
                if candidate.exists():
                    path = candidate
                    break
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        # 降级：返回默认配置
        return get_default_config()

def get_default_config() -> dict:
    """返回平台无关的默认配置"""
    return {
        "schema_version": "1.0",
        "traits": {
            "enthusiasm": 50,
            "introversion": 50,
            "temper": 50,
            "rationality": 50,
            "humor": 50,
            "mystery": 50
        },
        "meta": {
            "created_at": None,
            "last_updated": None,
            "interaction_count": 0
        }
    }
```

### 6.2 平台检测

```python
import platform
import sys
from pathlib import Path

def detect_platform() -> str:
    """检测当前运行平台"""
    system = platform.system().lower()
    
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "macos"
    elif system == "linux":
        if Path("/.dockerenv").exists():
            return "docker"
        if Path("/proc/1/cgroup").read_text().find("docker") >= 0:
            return "docker"
        return "linux"
    else:
        return "unknown"

def is_container() -> bool:
    """检测是否在容器中运行"""
    return (
        Path("/.dockerenv").exists() or
        Path("/run/.containerenv").exists() or
        platform.system() == "Linux" and Path("/proc/1/cgroup").read_text().find("docker") >= 0
    )
```

---

## 7. 测试计划

### 7.1 兼容性测试矩阵

| 平台 | Python 3.8 | Python 3.10 | Python 3.11 |
|------|-------------|-------------|--------------|
| Linux | ⬜ | ⬜ | ⬜ |
| Windows 10 | ⬜ | ⬜ | ⬜ |
| macOS 12 | ⬜ | ⬜ | ⬜ |
| Docker | ⬜ | ⬜ | ⬜ |
| WSL2 | ⬜ | ⬜ | ⬜ |

### 7.2 测试用例

```python
def test_path_compatibility():
    """测试路径处理兼容性"""
    path = get_data_dir()
    assert isinstance(path, Path)
    assert path.is_absolute()

def test_container_detection():
    """测试容器检测"""
    # 在容器中运行时应该正确检测
    if is_container():
        assert Path("/.dockerenv").exists() or Path("/run/.containerenv").exists()

def test_env_variable_override():
    """测试环境变量覆盖默认路径"""
    import os
    os.environ["PERSONA_DATA_DIR"] = "/tmp/test_persona"
    path = get_data_dir()
    assert str(path) == "/tmp/test_persona"
```

---

## 8. 待办事项

- [ ] 路径硬编码全面排查，替换为 pathlib
- [ ] 配置文件增加 platform 字段
- [ ] 编写各平台测试脚本
- [ ] Docker 镜像构建测试
- [ ] Kubernetes 部署清单验证
- [ ] 确认 LanceDB 容器化方案（Phase 3）

---

## 9. 参考资料

- [Python pathlib 文档](https://docs.python.org/3/library/pathlib.html)
- [Docker 最佳实践](https://docs.docker.com/develop/develop-images/dockerfile_best-practices/)
- [12-Factor App 配置方法](https://12factor.net/config)

---

*文档状态：初稿，待团队评审补充*
