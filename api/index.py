"""
Vercel Serverless 入口文件

将 FastAPI 应用适配为 Vercel Python Serverless Function 格式
"""

import sys
import os

# 添加父目录到 Python 路径，以便导入 app 模块
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 导入 FastAPI 应用实例
from app.main import app

# Vercel Python runtime 使用 Mangum 将 ASGI 应用转换为 Serverless 格式
# Mangum 是一个适配层，让 ASGI 应用（如 FastAPI）能在 AWS Lambda 等 Serverless 环境运行
try:
    from mangum import Mangum
    handler = Mangum(app, lifespan="off")
except ImportError:
    # 如果 mangum 未安装，提供一个友好的错误提示
    def handler(event, context):
        return {
            'statusCode': 500,
            'body': 'Mangum library not installed. Run: pip install mangum'
        }
