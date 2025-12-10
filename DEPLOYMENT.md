# BitTrade 部署指南

## 📦 Docker 部署（推荐）

### 前置要求
- Docker 20.10+
- Docker Compose 2.0+

### 快速部署

1. **构建并启动所有服务**
```bash
docker-compose up -d
```

2. **查看服务状态**
```bash
docker-compose ps
```

3. **查看日志**
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

4. **停止服务**
```bash
docker-compose down
```

5. **重新构建**
```bash
docker-compose up -d --build
```

### 访问应用

- **前端**: http://localhost:3088
- **后端API**: http://localhost:9088
- **API文档**: http://localhost:9088/docs

---

## 🖥️ 本地开发部署

### 后端部署

1. **创建虚拟环境**（如果还没有）
```bash
python -m venv venv
```

2. **激活虚拟环境**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **安装依赖**
```bash
cd backend
pip install -r requirements.txt
```

4. **配置环境变量**（可选）
复制 `.env.example` 为 `.env` 并配置

5. **启动后端**
```bash
# 使用启动脚本（推荐）
..\start_backend.bat

# 或手动启动
python -m uvicorn app.main:app --reload
```

### 前端部署

1. **安装依赖**
```bash
cd frontend
npm install
```

2. **启动开发服务器**
```bash
# 使用启动脚本（推荐）
..\start_frontend.bat

# 或手动启动
npm run dev
```

3. **构建生产版本**
```bash
npm run build
```

---

## 🚀 生产环境部署

### 使用 Docker Compose（推荐）

1. **修改配置**
编辑 `docker-compose.yml`，根据需要调整端口和环境变量

2. **构建并启动**
```bash
docker-compose up -d --build
```

3. **配置反向代理**（可选）
使用 Nginx 或 Traefik 作为反向代理

### 不使用 Docker

1. **后端部署**
```bash
cd backend
pip install -r requirements.txt
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

2. **前端部署**
```bash
cd frontend
npm run build
# 将 dist 目录部署到 Nginx 或其他 Web 服务器
```

---

## 🔧 配置说明

### 环境变量

创建 `.env` 文件（参考 `.env.example`）：

```env
# Tushare Token（可选）
TUSHARE_TOKEN=your_token_here

# 环境
ENV=production

# 数据库路径
DATABASE_PATH=./data/bittrade.db
```

### Nginx 配置示例

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # 前端
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # WebSocket
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

---

## 📊 性能优化建议

### 后端优化
1. 使用 Gunicorn 多进程部署
2. 配置 Redis 缓存（替代内存缓存）
3. 使用 PostgreSQL 替代 SQLite（大数据量时）

### 前端优化
1. 启用 Gzip 压缩
2. 配置 CDN 加速静态资源
3. 使用懒加载优化首屏加载

---

## 🔐 安全建议

1. **使用 HTTPS**
   - 配置 SSL 证书
   - 强制 HTTPS 重定向

2. **限制 CORS**
   - 在生产环境配置具体的允许域名

3. **数据库安全**
   - 定期备份数据
   - 使用强密码（如果使用 PostgreSQL）

4. **日志管理**
   - 定期清理日志文件
   - 配置日志轮转

---

## 🐛 故障排查

### 后端无法启动
1. 检查 Python 版本（需要 3.9+）
2. 确认所有依赖已安装
3. 查看日志文件 `logs/bittrade_*.log`

### 前端无法访问后端
1. 检查 CORS 配置
2. 确认后端服务正常运行
3. 检查 API 基础 URL 配置

### Docker 容器无法启动
1. 检查端口是否被占用
2. 查看容器日志 `docker-compose logs`
3. 确认 Docker 服务正常运行

---

## 📞 技术支持

如遇问题，请：
1. 查看日志文件
2. 访问 API 文档 `/docs`
3. 提交 Issue 到 GitHub

---

## 更新日志

### v2.0.0（增强版）
- ✅ 添加日志系统
- ✅ 统一API响应格式
- ✅ 集成缓存机制
- ✅ 添加Pinia状态管理
- ✅ 支持暗黑模式
- ✅ WebSocket实时数据推送
- ✅ 机器学习策略
- ✅ 风险管理模块
- ✅ 多策略对比
- ✅ Docker部署支持
