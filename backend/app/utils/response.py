"""
统一 API 响应格式工具
所有接口返回格式：{"code": 200, "message": "success", "data": {...}}
"""
from typing import Any, Optional
from fastapi.responses import JSONResponse


def success(data: Any = None, message: str = "success") -> dict:
    """成功响应"""
    return {"code": 200, "message": message, "data": data}


def success_list(items: list, total: int, page: int, page_size: int) -> dict:
    """列表分页响应"""
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
        },
    }


def error(message: str, code: int = 400) -> JSONResponse:
    """错误响应"""
    return JSONResponse(
        status_code=code,
        content={"code": code, "message": message, "data": None},
    )
