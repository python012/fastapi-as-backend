# FastAPI 教学项目 - CLAUDE.md

## 项目概述

这是一个**FastAPI 教学项目**，用于帮助有 Python 基础的学习者快速掌握 FastAPI 后端开发。

## 技术栈

- **FastAPI** 0.109.0 - Web 框架
- **Pydantic** 2.5.3 - 数据验证
- **Uvicorn** 0.27.0 - ASGI 服务器
- **Jinja2** 3.1.3 - 模板引擎
- **python-multipart** 0.0.6 - 表单处理
- **PyJWT** 2.8.0 - JWT Token 生成
- **python-jose** 3.3.0 - JWT 编解码
- **passlib** 1.7.4 - 密码加密（bcrypt）

## 项目结构

```
fastapi-as-backend/
├── app/
│   ├── main.py              # 应用入口，CORS，静态文件
│   ├── auth.py              # JWT 工具（token 生成、密码加密）
│   ├── routers/
│   │   ├── user.py          # 用户 CRUD（需认证）
│   │   ├── item.py          # 物品 CRUD（分页/搜索）
│   │   └── auth.py          # 认证路由（登录、注册）
│   └── schemas/
│       └── user.py          # Pydantic 模式
├── static/
│   ├── index.html           # 前端页面
│   └── js/main.js           # 前端交互
└── requirements.txt
```

## 启动命令

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API 端点

| 前缀 | 描述 |
|------|------|
| `/api/auth/register` | 用户注册（公开） |
| `/api/auth/login` | 用户登录（获取 Token） |
| `/api/auth/me` | 获取当前用户信息（需认证） |
| `/api/auth/logout` | 用户登出（需认证） |
| `/api/users` | 用户管理（CRUD，需认证） |
| `/api/items` | 物品管理（分页/搜索） |
| `/api/health` | 健康检查 |
| `/redoc` | ReDoc API 文档 |
| `/` | 前端页面 |

## 数据存储

当前使用**内存存储**（列表），重启后数据清空。设计用于教学演示，非生产环境。

## 开发注意事项

1. 所有代码包含详细中文注释
2. 密码使用 bcrypt 加密存储
3. JWT Token 默认 30 分钟过期
4. 内存存储数据，重启后清空
5. CORS 已配置允许本地开发端口
6. SECRET_KEY 生产环境必须更换

## 扩展方向

- 集成 SQLAlchemy + 数据库（MySQL/PostgreSQL/SQLite）
- 日志系统（logging）
- 单元测试（pytest + TestClient）
- 邮箱验证、密码重置
- Refresh Token 机制
- 权限控制（RBAC）
