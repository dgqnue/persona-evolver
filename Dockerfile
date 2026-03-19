# Persona Evolver - Dockerfile
# 智能体人格塑造插件

FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PERSONA_DATA_DIR=/app/data \
    LANG=zh_CN.UTF-8 \
    LC_ALL=zh_CN.UTF-8

# 安装系统依赖（中文支持）
RUN apt-get update && apt-get install -y --no-install-recommends \
    locales \
    && locale-gen zh_CN.UTF-8 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# 复制源代码
COPY src/ ./src/
COPY tests/ ./tests/

# 创建数据目录
RUN mkdir -p /app/data && chown -R nobody:nogroup /app/data

# 设置数据目录权限
USER nobody

# 运行测试
RUN python3 -m unittest discover -s tests -v

# 默认命令：运行交互式演示
CMD ["python3", "-c", "
from src.persona_core import PersonaCore
p = PersonaCore('demo_agent')
p.load()
print('人格系统就绪！')
print('当前系数:', p.get_traits())
r = p.interact('今天心情很好！哈哈哈！', event_type='chat')
print('互动后:', r['traits'])
p.save()
print('演示完成。')
"]
