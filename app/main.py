"""
FastAPI 主应用入口

这是整个应用的启动文件，负责：
- 创建 FastAPI 应用实例
- 注册路由
- 配置中间件
- 设置静态文件
- 配置 CORS（跨域资源共享）
"""

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
import os

# 导入路由
from app.routers import user, item, auth
from app.schemas.user import HealthResponse, MessageResponse


# ==================== 创建 FastAPI 应用 ====================

app = FastAPI(
    title="FastAPI 学习示例",
    description="""
## 📚 FastAPI 教学项目

这是一个用于学习 FastAPI 框架的示例项目，演示了：

### 核心功能
- **路由管理**: 使用 APIRouter 组织代码
- **数据验证**: Pydantic 模式验证请求/响应数据
- **依赖注入**: Depends 机制复用逻辑
- **自动文档**: ReDoc

### API 模块
- **用户管理**: CRUD 完整示例
- **物品管理**: 分页、搜索、参数验证
- **用户认证**: JWT Token 认证、密码加密

### 前端集成
- 静态文件服务
- CORS 跨域配置
    """,
    version="1.0.0",
    docs_url=None,       # 禁用 Swagger UI
    redoc_url="/redoc",  # 只保留 ReDoc
    openapi_url="/openapi.json"
)


# ==================== 配置中间件 ====================

# CORS 中间件：允许前端跨域访问后端 API
# 前后端分离开发时必须配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React 默认端口
        "http://localhost:5173",  # Vite 默认端口
        "http://127.0.0.1:8080",  # 其他可能的端口
        "*"  # 开发环境允许所有来源（生产环境应该指定具体域名）
    ],
    allow_credentials=True,  # 允许携带 Cookie
    allow_methods=["*"],     # 允许所有 HTTP 方法
    allow_headers=["*"],     # 允许所有请求头
)


# ==================== 挂载静态文件 ====================

# 获取静态文件目录的绝对路径
static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")

# 挂载静态文件目录
# 访问 /static/xxx 会返回 static 目录下的文件
app.mount("/static", StaticFiles(directory=static_path), name="static")


# ==================== 路由注册 ====================

# 注册用户路由（所有路径会自动加上 /api/users 前缀）
app.include_router(user.router)

# 注册物品路由（所有路径会自动加上 /api/items 前缀）
app.include_router(item.router)

# 注册认证路由（所有路径会自动加上 /api/auth 前缀）
app.include_router(auth.router)


# ==================== 页面路由 ====================

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root():
    """
    根路径 - 返回前端首页
    
    include_in_schema=False 表示不在 API 文档中显示此路由
    """
    index_path = os.path.join(static_path, "index.html")
    return FileResponse(index_path)


# ==================== 健康检查端点 ====================

@app.get(
    "/api/health",
    response_model=HealthResponse,
    tags=["系统"],
    summary="健康检查"
)
async def health_check():
    """
    健康检查端点
    
    用于：
    - 检查服务是否正常运行
    - 负载均衡器探测
    - 容器健康检查
    """
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now()
    }


# ==================== 全局异常处理 ====================

@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    """自定义 404 错误处理"""
    return {
        "detail": "请求的资源不存在",
        "path": str(request.url)
    }


# ==================== 应用生命周期事件 ====================

@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    pass


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时执行"""
    pass


# ==================== 启动应用 ====================

if __name__ == "__main__":
    import uvicorn
    # 使用 uvicorn 运行应用
    # host="0.0.0.0" 允许外部访问
    # reload=True 开启热重载（开发环境）
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
