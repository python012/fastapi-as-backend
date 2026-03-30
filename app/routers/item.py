"""
物品相关路由模块

演示 CRUD 操作的完整示例，包括：
- 路径参数（Path Parameters）
- 查询参数（Query Parameters）
- 请求体（Request Body）
- 分页处理
"""

from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Optional
from datetime import datetime

from app.schemas.user import ItemCreate, ItemResponse, MessageResponse

# 创建路由器
router = APIRouter(prefix="/api/items", tags=["物品管理"])


# ==================== 模拟数据库 ====================

fake_items_db: List[dict] = []
item_id_counter = 0


# ==================== API 端点 ====================

@router.post(
    "/",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="创建新物品"
)
async def create_item(item: ItemCreate, owner_id: int = Query(..., description="物主 ID")):
    """
    创建新物品
    
    Query 参数用于定义查询字符串参数
    Query(..., description=...) 表示必填参数并添加描述
    
    Args:
        item: 物品数据（请求体）
        owner_id: 物主 ID（查询参数，如 /api/items/?owner_id=1）
    """
    global item_id_counter
    
    # 简单验证物主是否存在（实际项目中会检查数据库）
    if owner_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的物主 ID"
        )
    
    item_id_counter += 1
    new_item = {
        "id": item_id_counter,
        "name": item.name,
        "description": item.description,
        "price": item.price,
        "owner_id": owner_id,
        "created_at": datetime.now()
    }
    fake_items_db.append(new_item)
    
    return new_item


@router.get(
    "/",
    response_model=List[ItemResponse],
    summary="获取物品列表"
)
async def get_items(
    skip: int = Query(0, ge=0, description="跳过的记录数"),
    limit: int = Query(10, ge=1, le=100, description="返回的记录数"),
    keyword: Optional[str] = Query(None, description="搜索关键词")
):
    """
    获取物品列表（支持分页和搜索）
    
    Query 参数验证：
    - skip: 分页偏移量，必须 >= 0
    - limit: 每页数量，必须在 1-100 之间
    - keyword: 可选的搜索关键词
    
    Args:
        skip: 跳过的记录数
        limit: 返回的记录数
        keyword: 搜索关键词（模糊匹配物品名称）
        
    Returns:
        List[ItemResponse]: 物品列表
    """
    # 过滤数据
    result = fake_items_db
    
    # 关键词搜索
    if keyword:
        result = [
            item for item in result
            if keyword.lower() in item["name"].lower()
        ]
    
    # 分页
    return result[skip:skip + limit]


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
    summary="获取物品详情"
)
async def get_item(item_id: int):
    """
    获取单个物品详情
    
    Path 参数会自动从 URL 中提取并转换为 int 类型
    如果类型转换失败，FastAPI 会自动返回 422 错误
    """
    for item in fake_items_db:
        if item["id"] == item_id:
            return item
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"物品 ID {item_id} 不存在"
    )


@router.put(
    "/{item_id}",
    response_model=ItemResponse,
    summary="更新物品"
)
async def update_item(item_id: int, item_update: ItemCreate):
    """更新指定物品的信息"""
    for item in fake_items_db:
        if item["id"] == item_id:
            # 更新字段
            for key, value in item_update.model_dump().items():
                item[key] = value
            return item
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"物品 ID {item_id} 不存在"
    )


@router.delete(
    "/{item_id}",
    response_model=MessageResponse,
    summary="删除物品"
)
async def delete_item(item_id: int):
    """删除指定物品"""
    for item in fake_items_db:
        if item["id"] == item_id:
            fake_items_db.remove(item)
            return {"message": f"物品 {item['name']} 已删除", "success": True}
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=f"物品 ID {item_id} 不存在"
    )
