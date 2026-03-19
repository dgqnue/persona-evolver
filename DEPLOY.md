# Persona Evolver - 部署指南

## 快速开始

### 方式1：直接运行

```bash
cd persona-evolver
python3 -m unittest discover -s tests  # 运行测试
python3 -c "
from src.persona_core import PersonaCore
p = PersonaCore('my_agent')
p.load()
print(p.get_traits())
"
```

### 方式2：Docker 部署

```bash
# 构建并运行
docker-compose up -d

# 查看日志
docker-compose logs -f

# 进入容器
docker-compose exec persona-evolver bash
```

### 方式3：Kubernetes 部署

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: persona-evolver-config
data:
  PERSONA_DATA_DIR: "/data/persona"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: persona-evolver
spec:
  replicas: 1
  template:
    spec:
      containers:
      - name: persona-evolver
        image: persona-evolver:latest
        env:
        - name: PERSONA_DATA_DIR
          valueFrom:
            configMapKeyRef:
              name: persona-evolver-config
              key: PERSONA_DATA_DIR
        volumeMounts:
        - name: persona-data
          mountPath: /data
      volumes:
      - name: persona-data
        persistentVolumeClaim:
          claimName: persona-evolver-pvc
```

## 环境变量配置

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `PERSONA_DATA_DIR` | 数据存储目录 | `./personality_data` |
| `PERSONA_BACKUP_DIR` | 备份目录 | `{PERSONA_DATA_DIR}/backups` |

## 路径说明

- **Windows**: `C:\data\persona` 或 `.\personality_data`
- **Linux/macOS**: `/home/user/data` 或 `./personality_data`
- **Docker 容器内**: `/app/data`（建议通过 volume 挂载到宿主机）

## 数据持久化

### Docker 环境
```bash
# 创建数据卷
docker volume create persona-data

# 或使用绑定挂载
docker run -v /host/data:/app/data persona-evolver
```

### Kubernetes 环境
```bash
kubectl apply -f https://example.com/persona-pvc.yaml
```

## 权限说明

- 容器默认以 `nobody` 用户运行（更安全）
- 数据目录需要读写权限
- 如遇权限问题，可修改 `docker-compose.yml` 中的 `USER` 指令

## 健康检查

```bash
# Docker 健康检查
docker inspect --format='{{.State.Health.Status}}' persona-evolver

# K8s 就绪探针
kubectl get pods -l app=persona-evolver
```

## 故障排查

| 问题 | 解决方案 |
|------|----------|
| 数据写入失败 | 检查目录权限 `chmod 755 ./personality_data` |
| 容器内无法找到数据 | 确认 volume 挂载正确 |
| 端口被占用 | 设置 `PERSONA_BACKUP_DIR` 指向其他端口 |
| 中文乱码 | 确认环境变量 `LANG=zh_CN.UTF-8` |
