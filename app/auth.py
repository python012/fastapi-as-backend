"""
认证工具模块

提供 JWT Token 生成、验证、密码加密等核心功能
"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext

# ==================== 配置常量 ====================

# JWT 配置
SECRET_KEY = "your-secret-key-change-in-production"  # 生产环境必须使用强随机密钥
ALGORITHM = "HS256"  # JWT 签名算法
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # Token 过期时间（分钟）

# 密码加密配置
# bcrypt 是业界标准的密码哈希算法，安全性高
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ==================== 密码加密函数 ====================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码是否正确

    Args:
        plain_password: 用户输入的明文密码
        hashed_password: 数据库中存储的哈希密码

    Returns:
        bool: 密码匹配返回 True，否则返回 False

    使用场景：
        - 用户登录时验证密码
        - 修改密码前验证原密码
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    对密码进行哈希加密

    Args:
        password: 明文密码

    Returns:
        str: 加密后的哈希字符串

    使用场景：
        - 用户注册时加密密码
        - 用户修改密码时重新加密

    注意：
        - bcrypt 会自动生成随机 salt，所以每次加密结果不同
        - 永远不要存储明文密码！
    """
    return pwd_context.hash(password)


# ==================== JWT Token 相关函数 ====================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    创建 JWT Access Token

    Args:
        data: 要编码到 token 中的数据（通常是用户信息，如 username）
        expires_delta: token 的有效期（可选，默认使用配置的 30 分钟）

    Returns:
        str: 生成的 JWT token 字符串

    JWT 结构说明：
        - Header: 算法和令牌类型
        - Payload: 数据载荷（包含 exp 过期时间等）
        - Signature: 签名（防止篡改）

    使用示例：
        token = create_access_token(data={"sub": "username"})
    """
    to_encode = data.copy()

    # 设置过期时间
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    # 添加标准字段
    to_encode.update({"exp": expire})  # exp: expiration time（过期时间）
    to_encode.update({"iat": datetime.utcnow()})  # iat: issued at（签发时间）
    to_encode.update({"sub": data.get("username", "")})  # sub: subject（主题，通常是用户名）

    # 生成 JWT token
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """
    解码 JWT Access Token

    Args:
        token: JWT token 字符串

    Returns:
        Optional[dict]: 解码后的数据，如果 token 无效或过期则返回 None

    验证内容：
        - 签名是否正确（防止伪造）
        - 是否已过期
        - 格式是否正确

    注意：
        - 解码失败时抛出 JWTError 异常
        - 生产环境应该捕获异常并返回适当的错误信息
    """
    try:
        # 解码 token，验证签名和过期时间
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        # token 无效或过期
        return None
