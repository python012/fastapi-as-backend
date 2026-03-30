# FastAPI 教学项目

> 📚 **这是一个专门用于学习 FastAPI 框架的教学项目**
>
> 项目目的：通过完整的示例代码和详细的中文注释，帮助有 Python 基础的学习者快速掌握 FastAPI 后端开发。

---

## 🎯 适合人群

- ✅ 有 Python 基础（了解函数、类、装饰器）
- ✅ 想学习现代 Python Web 框架
- ✅ 想快速搭建 RESTful API

## 📚 学习前置知识

建议先了解：
- Python 基础语法（函数、类、装饰器）
- HTTP 基础（GET/POST/PUT/DELETE）
- JSON 数据格式

---

## 🗺️ 完整学习路线

```
第 1 天：环境搭建 + 初识 FastAPI          → 目标：运行项目，看到 API 文档
第 2 天：数据验证（Pydantic）             → 目标：理解请求/响应数据如何验证
第 3 天：路由与参数                      → 目标：掌握 Path/Query/Body 参数
第 4 天：CRUD 实战                       → 目标：完成完整的增删改查
第 5 天：依赖注入                        → 目标：理解 Depends 的妙用
第 6 天：JWT 认证                       → 目标：实现用户登录和权限保护
第 7 天：前后端交互                     → 目标：理解完整的数据流
```

---

## 🚀 第 1 天：环境搭建 + 初识 FastAPI

### 目标
运行项目，看到 API 文档界面

### 步骤

**1.1 安装依赖**
```bash
pip install -r requirements.txt
```

**1.2 启动服务**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
看到以下输出表示成功：
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

**1.3 打开浏览器访问**

| 地址 | 说明 |
|------|------|
| http://localhost:8000 | 前端页面 |
| http://localhost:8000/redoc | API 文档（重点） |

**1.4 浏览 ReDoc 文档**
- 展开几个 API 端点看看
- 看看请求参数和响应格式

### ✅ 今日学习成果
- 成功运行 FastAPI 应用
- 知道 API 文档在哪里

### 📖 推荐阅读
- `app/main.py` - 看应用是如何启动的

---

## 🚀 第 2 天：数据验证（Pydantic）

### 目标
理解 FastAPI 如何自动验证请求数据

### 步骤

**2.1 打开数据模式文件**
阅读 `app/schemas/user.py`，找到：

```python
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str
    password: str = Field(..., min_length=6)
```

**2.2 理解验证规则**
| 语法 | 含义 |
|------|------|
| `...` | 必填字段 |
| `min_length=3` | 最小长度 3 |
| `max_length=50` | 最大长度 50 |
| `str` | 必须是字符串 |

**2.3 测试验证效果**
1. 打开 ReDoc 文档
2. 找到 `POST /api/auth/register`
3. 故意输入不合法数据（如密码只有 2 位）
4. 观察返回的 422 错误

### ✅ 今日学习成果
- 理解 Pydantic BaseModel
- 知道 Field 如何设置验证规则
- 明白 422 错误的含义

### 📖 推荐阅读
- `app/schemas/user.py` 完整阅读

---

## 🚀 第 3 天：路由与参数

### 目标
掌握三种参数的用法

### 步骤

**3.1 理解三种参数**

| 参数类型 | 示例 URL | 代码写法 |
|---------|---------|---------|
| Path | `/users/123` | `user_id: int` |
| Query | `/items?skip=0` | `skip: int = Query(0)` |
| Body | `{"name": "手机"}` | `item: ItemCreate` |

**3.2 阅读路由代码**
打开 `app/routers/item.py`：

```python
# Path 参数 - 从 URL 路径自动提取
@router.get("/{item_id}")
async def get_item(item_id: int):
    ...

# Query 参数 - 带默认值和验证
@router.get("/")
async def get_items(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100)
):
    ...

# Body 参数 - 用 Pydantic 模式
@router.post("/")
async def create_item(item: ItemCreate):
    ...
```

**3.4 在 ReDoc 中测试**
- 测试 `GET /api/items/1`（Path 参数）
- 测试 `GET /api/items/?skip=0&limit=5`（Query 参数）
- 测试 `POST /api/items/`（Body 参数）

### ✅ 今日学习成果
- 区分三种参数的使用场景
- 会在代码中定义不同类型的参数

### 📖 推荐阅读
- `app/routers/item.py` - 三种参数都有示例

---

## 🚀 第 4 天：CRUD 实战

### 目标
完成完整的增删改查

### 步骤

**4.1 理解 CRUD 对应关系**

| 操作 | HTTP 方法 | 端点示例 |
|------|----------|---------|
| Create | POST | `/api/users/` |
| Read | GET | `/api/users/1` |
| Update | PUT | `/api/users/1` |
| Delete | DELETE | `/api/users/1` |

**4.2 阅读完整 CRUD 代码**
打开 `app/routers/user.py`，逐个端点阅读：

1. `create_user` - 创建用户
2. `get_all_users` - 获取列表
3. `get_user` - 获取单个
4. `update_user` - 更新用户
5. `delete_user` - 删除用户

**4.3 注意数据验证**
```python
# 检查用户名是否已存在
for existing_user in fake_users_db:
    if existing_user["username"] == user.username:
        raise HTTPException(status_code=400, detail="用户名已被使用")
```

**4.4 在 ReDoc 中完整测试**
按顺序测试：注册 → 获取列表 → 获取单个 → 更新 → 删除

### ✅ 今日学习成果
- 掌握 RESTful API 设计规范
- 能独立编写 CRUD 接口

### 📖 推荐阅读
- `app/routers/user.py` - 完整 CRUD 示例

---

## 🚀 第 5 天：依赖注入（Depends）

### 目标
理解 FastAPI 最强大的特性

### 步骤

**5.1 什么是依赖注入？**
简单说就是：**复用代码，自动注入**

**5.2 阅读依赖函数**
在 `app/routers/auth.py` 中找到：

```python
async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """获取当前登录用户"""
    payload = decode_access_token(token)
    # ... 验证逻辑
    return user
```

**5.3 看依赖如何使用**
```python
@router.get("/me")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    # current_user 自动注入，不需要手动获取
    return current_user
```

**5.4 思考：为什么要用 Depends？**
- 复用登录验证逻辑
- 代码更清晰，职责分离
- 自动处理 401 错误

### ✅ 今日学习成果
- 理解 Depends 的工作原理
- 能看懂依赖注入的代码

### 📖 推荐阅读
- `app/routers/auth.py` 中的 `get_current_user` 函数

---

## 🚀 第 6 天：JWT 认证

### 目标
实现用户登录和 Token 验证

### 📖 什么是 JWT？

**JWT（JSON Web Token）** 是一种开放标准（RFC 7519），用于在网络应用环境间安全地传输信息。

#### 为什么需要 JWT？

HTTP 是无状态协议，服务器不记录用户状态。JWT 解决了**如何在无状态的 HTTP 中保持用户登录状态**的问题。

#### JWT 的结构

JWT 由三部分组成，用点号（`.`）分隔：

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJ6aGFuZ3NhbiIsImV4cCI6MTcxNzE0NDAwMH0.abc123...
│                              │                              │
└─── Header（头部）─────────────┴─── Payload（载荷）───────────┴─── Signature（签名）
```

| 部分 | 说明 |
|------|------|
| **Header** | 描述令牌类型和加密算法（如 HS256） |
| **Payload** | 存放实际数据（如用户名、过期时间） |
| **Signature** | 用密钥对前两部分签名，防止篡改 |

#### JWT 工作流程

```
┌─────────────┐
│  1. 用户登录  │
└──────┬──────┘
       │ 发送用户名 + 密码
       ▼
┌─────────────────┐
│  2. 服务器验证   │
│  验证通过则生成  │
│  JWT 并返回      │
└──────┬──────────┘
       │ 返回 access_token
       ▼
┌─────────────────┐
│ 3. 客户端存储    │
│  并保存 Token   │
└──────┬──────────┘
       │ 后续请求携带
       │ Authorization: Bearer <token>
       ▼
┌─────────────────┐
│ 4. 服务器验证    │
│  Token 有效性   │
│  有效则返回数据  │
└─────────────────┘
```

#### JWT 的优势

| 优势 | 说明 |
|------|------|
| **无状态** | 服务器不需要存储 session，容易扩展 |
| **跨域支持** | 可以在不同域名间共享认证信息 |
| **自包含** | Token 中包含所有必要信息，无需查库 |
| **安全** | 使用签名防止篡改 |

#### 在本项目中的 JWT

打开 `app/auth.py` 查看核心代码：

```python
# 创建 Token
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    to_encode.update({"exp": expire})  # 设置过期时间
    to_encode.update({"sub": data.get("username", "")})  # 用户名
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# 验证 Token
def decode_access_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None  # Token 无效或过期
```

### 步骤

**6.1 了解 JWT 认证流程**

```
1. 用户登录 → 2. 后端验证 → 3. 返回 Token → 4. 客户端携带 Token 访问
```

**6.2 注册新用户**
在 ReDoc 中调用 `POST /api/auth/register`：
```json
{
  "username": "testuser",
  "email": "test@example.com",
  "password": "123456"
}
```

**6.3 登录获取 Token**
调用 `POST /api/auth/login`，成功后返回：
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**6.4 使用 Token 访问受保护的接口**
- 在 ReDoc 中找"Authorize"按钮（如果有）
- 或手动在请求头添加：`Authorization: Bearer <你的 token>`

**6.5 阅读认证代码**
- `app/auth.py` - Token 生成和验证
- `app/routers/auth.py` - 登录/注册端点

### ✅ 今日学习成果
- 理解 JWT 的结构和工作原理
- 理解 JWT 认证的基本流程
- 知道如何保护需要登录的接口

### 📖 推荐阅读
- `app/auth.py` - 核心认证逻辑

---

## 🚀 第 7 天：前后端交互

### 目标
理解完整的数据流

### 步骤

**7.1 阅读前端代码**
打开 `static/js/main.js`，找到 Fetch 请求：

```javascript
// 创建用户的前端代码
async function createUser(userData) {
    const response = await fetch('/api/users/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(userData)
    });
    const result = await response.json();
    // 处理响应...
}
```

**7.2 理解数据流**
```
前端表单 → JSON → 后端 API → Pydantic 验证 → 业务逻辑 → 返回 JSON → 前端渲染
```

**7.3 修改前端试试**
- 修改 `static/index.html` 的标题
- 刷新浏览器看看变化

### ✅ 今日学习成果
- 理解前后端如何通过 API 交互
- 能修改简单的前端功能

### 📖 推荐阅读
- `static/js/main.js` - 前端如何调用 API

---

## 📋 完整 API 端点参考

### 认证相关

| 方法 | 路径 | 说明 | 需要登录 |
|------|------|------|---------|
| POST | `/api/auth/register` | 用户注册 | ❌ |
| POST | `/api/auth/login` | 用户登录 | ❌ |
| GET | `/api/auth/me` | 获取当前用户 | ✅ |
| POST | `/api/auth/logout` | 用户登出 | ✅ |

### 用户管理

| 方法 | 路径 | 说明 | 需要登录 |
|------|------|------|---------|
| POST | `/api/users/` | 创建用户 | ❌ |
| GET | `/api/users/` | 获取所有用户 | ✅ |
| GET | `/api/users/{id}` | 获取单个用户 | ✅ |
| PUT | `/api/users/{id}` | 更新用户 | ✅ |
| DELETE | `/api/users/{id}` | 删除用户 | ✅ |

### 物品管理

| 方法 | 路径 | 说明 | 需要登录 |
|------|------|------|---------|
| POST | `/api/items/?owner_id=1` | 创建物品 | ❌ |
| GET | `/api/items/?skip=0&limit=10` | 获取列表 | ❌ |
| GET | `/api/items/?keyword=手机` | 搜索物品 | ❌ |
| GET | `/api/items/{id}` | 获取详情 | ❌ |
| PUT | `/api/items/{id}` | 更新物品 | ❌ |
| DELETE | `/api/items/{id}` | 删除物品 | ❌ |

---

## 🛠️ 常见问题

**Q: 修改代码后没有生效？**
> 确保启动时加了 `--reload` 参数，或者手动重启服务。

**Q: 422 错误是什么意思？**
> 数据验证失败。查看响应中的 `detail` 字段，会告诉你具体哪个字段有问题。

**Q: 数据重启后消失了？**
> 当前使用内存存储（列表），重启后数据清空。这是为了教学简化，真实项目会用数据库。

**Q: 如何查看详细的错误信息？**
> 在 ReDoc 中测试 API，错误会返回详细的 JSON 格式信息。

---

## 📚 推荐学习资源

| 资源 | 链接 |
|------|------|
| FastAPI 官方文档 | https://fastapi.tiangolo.com/ |
| FastAPI 中文文档 | https://fastapi.tiangolo.com/zh/ |
| Pydantic 文档 | https://docs.pydantic.dev/ |

---

## 🎓 学完后的下一步

掌握本项目后，可以尝试：

- [ ] 集成 SQLAlchemy + SQLite/MySQL 数据库
- [ ] 使用 Alembic 进行数据库迁移
- [ ] 添加邮箱验证、密码重置功能
- [ ] 实现 Refresh Token 机制
- [ ] 编写单元测试（pytest）
- [ ] 添加结构化日志
- [ ] Docker 容器化部署

---

**祝你学习愉快！** 🎉

遇到问题可以在 ReDoc 中测试 API，或查阅官方文档。
