"""
用户认证路由模块

提供用户登录、Token 获取、当前用户查询等认证相关端点
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import timedelta
from typing import List

from app.auth import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES,
)
from app.schemas.user import (
    UserCreate,
    UserLogin,
    UserResponse,
    Token,
    TokenData,
    MessageResponse,
)

# ==================== 配置 ====================

# OAuth2 认证方案
# tokenUrl 指定获取 token 的端点路径
# 客户端会 POST 到该端点获取 access_token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")

# 创建路由器
router = APIRouter(prefix="/api/auth", tags=["用户认证"])


# ==================== 模拟数据库 ====================

from datetime import datetime

fake_users_db: List[dict] = []
user_id_counter = 0


# ==================== 依赖注入函数 ====================

async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    获取当前登录用户的依赖函数

    这是 JWT 鉴权的核心，用于保护需要登录的路由

    Args:
        token: 从请求头中自动提取的 JWT token
               OAuth2PasswordBearer 会从 Authorization: Bearer <token> 中提取

    Returns:
        dict: 当前用户的数据

    Raises:
        HTTPException 401: token 无效、过期或用户不存在

    工作流程：
        1. 从请求头提取 token
        2. 解码 token 获取用户名
        3. 从数据库查询用户
        4. 返回用户数据给路由函数

    使用示例：
        @router.get("/protected")
        async def protected_route(current_user: dict = Depends(get_current_user)):
            return {"message": f"Hello, {current_user['username']}"}
    """
    # 解码 token
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的访问令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 从 token 中提取用户名（sub 字段）
    username: str = payload.get("sub")
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌中缺少用户信息",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 从数据库中查找用户
    for user in fake_users_db:
        if user["username"] == username:
            return user

    # 用户不存在
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="用户不存在",
        headers={"WWW-Authenticate": "Bearer"},
    )


# ==================== API 端点 ====================

@router.post("/register", response_model=UserResponse, summary="用户注册")
async def register(user: UserCreate):
    """
    用户注册端点

    创建新用户账户，密码会被加密存储

    请求示例：
        POST /api/auth/register
        {
            "username": "zhangsan",
            "email": "zhangsan@example.com",
            "full_name": "张三",
            "password": "123456"
        }
    """
    global user_id_counter

    # 检查用户名是否已存在
    for existing_user in fake_users_db:
        if existing_user["username"] == user.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
            )

    # 检查邮箱是否已存在
    for existing_user in fake_users_db:
        if existing_user["email"] == user.email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )

    # 创建用户（密码加密存储）
    user_id_counter += 1
    new_user = {
        "id": user_id_counter,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "hashed_password": get_password_hash(user.password),  # 加密密码
        "created_at": datetime.now(),
        "is_active": True
    }
    fake_users_db.append(new_user)

    return new_user


@router.post("/login", response_model=Token, summary="用户登录")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    用户登录端点（OAuth2 Password Flow）

    使用 application/x-www-form-urlencoded 格式提交
    FastAPI 的 OAuth2PasswordRequestForm 会自动解析表单数据

    请求示例（curl）：
        curl -X POST "http://localhost:8000/api/auth/login" \\
             -d "username=zhangsan" -d "password=123456"

    或在 Swagger UI 中直接使用 "Authorize" 按钮登录

    Returns:
        Token: 包含 access_token 和 token_type
    """
    # 验证用户是否存在并检查密码
    for user in fake_users_db:
        if user["username"] == form_data.username:
            if not verify_password(form_data.password, user["hashed_password"]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="用户名或密码错误",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            break
    else:
        # 用户不存在
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",  # 不暴露用户是否存在的细节
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 创建 access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"username": form_data.username},
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """
    获取当前登录用户的信息

    需要在请求头中携带有效的 JWT token：
    Authorization: Bearer <token>

    在 Swagger UI 中，先点击 "Authorize" 按钮登录，然后可以直接调用此接口
    """
    return current_user


@router.post("/logout", response_model=MessageResponse, summary="用户登出")
async def logout(current_user: dict = Depends(get_current_user)):
    """
    用户登出端点

    注意：JWT 是无状态的，登出实际上是客户端删除 token
    如果需要实现 token 黑名单机制，可以记录已登出的 token 直到过期

    当前实现仅返回成功消息
    """
    return {
        "message": f"用户 {current_user['username']} 已登出",
        "success": True
    }
