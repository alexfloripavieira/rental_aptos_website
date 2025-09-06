from pydantic import BaseModel
from typing import Optional, Any, Dict
from datetime import datetime

class ApiResponse(BaseModel):
    """Schema padrão para respostas da API"""
    success: bool = True
    message: str
    data: Optional[Any] = None
    timestamp: datetime = None
    errors: Optional[Dict[str, Any]] = None

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }

class ErrorDetail(BaseModel):
    """Schema para detalhes de erro"""
    field: Optional[str] = None
    message: str
    code: Optional[str] = None

class ValidationError(BaseModel):
    """Schema para erros de validação"""
    detail: str
    errors: Optional[list[ErrorDetail]] = None

class PaginationInfo(BaseModel):
    """Schema para informações de paginação"""
    page: int
    per_page: int
    total_count: int
    has_more: bool
    total_pages: int