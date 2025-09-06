from typing import Optional, Any, Dict
from datetime import datetime
from app.schemas.common import ApiResponse

def create_response(
    message: str,
    data: Optional[Any] = None,
    success: bool = True,
    errors: Optional[Dict[str, Any]] = None
) -> ApiResponse:
    """
    Cria uma resposta padrão da API
    
    Args:
        message: Mensagem de resposta
        data: Dados a serem retornados
        success: Indica se a operação foi bem-sucedida
        errors: Erros, se houver
        
    Returns:
        ApiResponse: Resposta formatada
    """
    return ApiResponse(
        success=success,
        message=message,
        data=data,
        timestamp=datetime.now(),
        errors=errors
    )

def create_error_response(
    message: str,
    errors: Optional[Dict[str, Any]] = None,
    data: Optional[Any] = None
) -> ApiResponse:
    """
    Cria uma resposta de erro da API
    
    Args:
        message: Mensagem de erro
        errors: Detalhes dos erros
        data: Dados adicionais, se houver
        
    Returns:
        ApiResponse: Resposta de erro formatada
    """
    return ApiResponse(
        success=False,
        message=message,
        data=data,
        timestamp=datetime.now(),
        errors=errors
    )

def create_validation_error_response(
    message: str = "Erro de validação",
    field_errors: Optional[Dict[str, str]] = None
) -> ApiResponse:
    """
    Cria uma resposta para erros de validação
    
    Args:
        message: Mensagem principal de erro
        field_errors: Erros específicos por campo
        
    Returns:
        ApiResponse: Resposta de erro de validação
    """
    errors = {}
    if field_errors:
        errors["validation_errors"] = field_errors
        
    return ApiResponse(
        success=False,
        message=message,
        timestamp=datetime.now(),
        errors=errors
    )