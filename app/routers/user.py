"""
用户相关路由模块

演示 CRUD 操作和 JWT 鉴权保护的路由
"""

from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
from datetime import datetime

# 导入模式
from app.schemas.user import UserCreate, UserResponse, MessageResponse

# 导入认证相关的依赖
from app.auth import get_password_hash
from app.routers.auth import get_current_user, fake_users_db, user_id_counter

# 创建路由器实例
router = APIRouter(prefix="/api/users", tags=["用户管理"])


# ==================== 依赖注入函数 ====================

async def get_user_or_404(user_id: int) -> dict:
    """
    依赖注入函数：获取用户或返回 404

    用于验证用户 ID 是否存在
    """
    for user in fake_users_db:
        if user["id"] == user_id:
            return user
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"用户 ID {user_id} 不存在"
    )


# ==================== API 端点 ====================

@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建新用户",
    description="创建一个新用户账户（公开端点，无需认证）"
)
async def create_user(user: UserCreate):
    """
    创建新用户

    参数验证自动完成：
    - FastAPI 会根据 UserCreate 模式验证请求体
    - 如果验证失败，自动返回 422 错误和详细错误信息

    Args:
        user: UserCreate 模式定义的用户数据

    Returns:
        UserResponse: 创建成功的用户信息
    """
    global user_id_counter

    # 检查用户名是否已存在
    for existing_user in fake_users_db:
        if existing_user["username"] == user.username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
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


@router.get(
    "/",
    response_model=List[UserResponse],
    summary="获取所有用户",
    description="返回系统中所有用户的列表（需要认证）"
)
async def get_all_users(current_user: dict = Depends(get_current_user)):
    """
    获取所有用户列表

    需要 JWT token 认证才能访问
    """
    return fake_users_db


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="获取单个用户",
    description="根据用户 ID 获取用户详细信息（需要认证）"
)
async def get_user(user_id: int, user: dict = Depends(get_user_or_404), current_user: dict = Depends(get_current_user)):
    """
    获取指定 ID 的用户

    需要 JWT token 认证才能访问

    Args:
        user_id: 用户 ID（从 URL 路径获取）
        user: 通过依赖注入获取的用户数据
        current_user: 当前登录用户（用于权限验证）

    Returns:
        UserResponse: 用户信息
    """
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="更新用户信息",
    description="更新指定用户的个人信息（需要认证）"
)
async def update_user(
    user_id: int,
    user_update: UserCreate,
    existing_user: dict = Depends(get_user_or_404),
    current_user: dict = Depends(get_current_user)
):
    """
    更新用户信息

    需要 JWT token 认证才能访问

    Args:
        user_id: 用户 ID
        user_update: 新的用户数据
        existing_user: 现有用户数据（通过依赖注入）
        current_user: 当前登录用户

    Returns:
        UserResponse: 更新后的用户信息
    """
    # 更新用户数据
    for key, value in user_update.model_dump().items():
        if key != "password":  # 不更新密码（需要单独处理）
            existing_user[key] = value

    return existing_user


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="删除用户",
    description="删除指定的用户账户（需要认证）"
)
async def delete_user(user_id: int, user: dict = Depends(get_user_or_404), current_user: dict = Depends(get_current_user)):
    """
    删除用户

    需要 JWT token 认证才能访问

    Args:
        user_id: 用户 ID
        user: 通过依赖注入获取的用户数据
        current_user: 当前登录用户

    Returns:
        MessageResponse: 删除成功的消息
    """
    fake_users_db.remove(user)
    return {"message": f"用户 {user['username']} 已删除", "success": True}
