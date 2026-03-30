"""
认证相关的 Pydantic 模式

用于 JWT 认证过程中的请求和响应数据验证
"""

from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


# ==================== 用户认证相关模式 ====================

class UserCreate(BaseModel):
    """
    创建用户时的请求模式

    包含用户注册时需要提供的基本信息
    所有字段都会在 API 文档中自动显示说明
    """
    username: str = Field(..., min_length=3, max_length=50, description="用户名（3-50 字符）")
    email: str = Field(..., description="电子邮箱")
    full_name: Optional[str] = Field(None, max_length=100, description="全名（可选）")
    password: str = Field(..., min_length=6, description="密码（至少 6 位）")


class UserLogin(BaseModel):
    """
    用户登录请求模式

    OAuth2 Password Flow 要求使用 username 和 password 字段
    FastAPI 内置的 OAuth2PasswordBearer 依赖这个格式
    """
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")


class UserResponse(BaseModel):
    """
    用户响应模式 - 返回给前端的数据结构

    不包含密码等敏感信息
    """
    id: int
    username: str
    email: str
    full_name: Optional[str] = None
    created_at: datetime
    is_active: bool = True

    class Config:
        from_attributes = True  # 允许从 ORM 对象读取数据


class Token(BaseModel):
    """
    JWT Token 响应模式

    登录成功后返回 access_token 和 token_type
    token_type 通常为 "bearer"，客户端在请求头中使用：Authorization: Bearer <token>
    """
    access_token: str = Field(..., description="JWT 访问令牌")
    token_type: str = Field("bearer", description="令牌类型")


class TokenData(BaseModel):
    """
    Token 解析后的数据结构

    用于在依赖注入函数中存储从 JWT 中提取的用户信息
    """
    username: Optional[str] = None  # 从 token 中解析出的用户名


# ==================== 物品相关模式 ====================

class ItemBase(BaseModel):
    """物品基础模式"""
    name: str = Field(..., min_length=1, max_length=100, description="物品名称")
    description: Optional[str] = Field(None, description="物品描述")
    price: float = Field(..., gt=0, description="价格（必须大于 0）")


class ItemCreate(ItemBase):
    """创建物品时的请求模式"""
    pass


class ItemResponse(ItemBase):
    """物品响应模式"""
    id: int
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== 通用响应模式 ====================

class MessageResponse(BaseModel):
    """
    通用消息响应模式
    用于返回简单的成功/失败消息
    """
    message: str
    success: bool = True


class HealthResponse(BaseModel):
    """健康检查响应模式"""
    status: str
    version: str
    timestamp: datetime
