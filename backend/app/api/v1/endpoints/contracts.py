from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.contract import (ContractCreate, ContractRenewalRequest,
                                  ContractResponse, ContractUpdate)
from app.services.contract_service import ContractService


# Pydantic models for request bodies
class ContractStatusRequest(BaseModel):
    status: str
    notes: Optional[str] = None


class ContractStatisticsResponse(BaseModel):
    total_contracts: int
    active_contracts: int
    pending_contracts: int
    expired_contracts: int
    cancelled_contracts: int
    completed_contracts: int
    total_monthly_value: float
    contracts_by_status: Dict[str, int]


router = APIRouter()


@router.post("/", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
async def create_contract(
    contract_data: ContractCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    """Create a new rental contract."""
    contract_service = ContractService(db)
    try:
        contract = contract_service.create_contract(contract_data.dict(), current_user.id)
        return contract
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error creating contract: {str(e)}"
        )


@router.get("/", response_model=List[ContractResponse])
async def list_contracts(
    skip: int = Query(0, ge=0, description="Number of contracts to skip"),
    limit: int = Query(100, ge=1, le=100, description="Number of contracts to return"),
    property_id: Optional[UUID] = Query(None, description="Filter by property ID"),
    tenant_id: Optional[UUID] = Query(None, description="Filter by tenant ID"),
    status_filter: Optional[str] = Query(None, description="Filter by contract status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List contracts with optional filters."""
    contract_service = ContractService(db)

    filters = {}
    if property_id:
        filters["property_id"] = property_id
    if tenant_id:
        filters["tenant_id"] = tenant_id
    if status_filter:
        filters["status"] = status_filter

    contracts = contract_service.get_contracts(skip=skip, limit=limit, filters=filters)
    return contracts


@router.get("/{contract_id}", response_model=ContractResponse)
async def get_contract(
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific contract by ID."""
    contract_service = ContractService(db)
    contract = contract_service.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
    return contract


@router.put("/{contract_id}", response_model=ContractResponse)
async def update_contract(
    contract_data: ContractUpdate,
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a contract."""
    contract_service = ContractService(db)
    try:
        contract = contract_service.update_contract(contract_id, contract_data.dict(exclude_unset=True))
        if not contract:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
        return contract
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a contract."""
    contract_service = ContractService(db)
    success = contract_service.delete_contract(contract_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")


@router.patch("/{contract_id}/status", response_model=ContractResponse)
async def change_contract_status(
    status_request: ContractStatusRequest,
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Change contract status with validation."""
    contract_service = ContractService(db)
    try:
        contract = contract_service.change_contract_status(
            contract_id, status_request.status, status_request.notes, current_user.id
        )
        if not contract:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
        return contract
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{contract_id}/renew", response_model=ContractResponse)
async def renew_contract(
    renewal_data: ContractRenewalRequest,
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Renew an existing contract."""
    contract_service = ContractService(db)
    try:
        contract = contract_service.renew_contract(
            contract_id, renewal_data.new_end_date, renewal_data.new_monthly_rent, renewal_data.notes, current_user.id
        )
        if not contract:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
        return contract
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{contract_id}/cancel", response_model=ContractResponse)
async def cancel_contract(
    contract_id: UUID = Path(..., description="Contract ID"),
    cancellation_date: Optional[date] = Query(None, description="Cancellation date (defaults to today)"),
    reason: Optional[str] = Query(None, description="Cancellation reason"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Cancel a contract."""
    contract_service = ContractService(db)
    try:
        contract = contract_service.cancel_contract(contract_id, cancellation_date, reason, current_user.id)
        if not contract:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")
        return contract
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/property/{property_id}/active", response_model=List[ContractResponse])
async def get_active_contracts_for_property(
    property_id: UUID = Path(..., description="Property ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all active contracts for a specific property."""
    contract_service = ContractService(db)
    contracts = contract_service.get_active_contracts_for_property(property_id)
    return contracts


@router.get("/tenant/{tenant_id}/history", response_model=List[ContractResponse])
async def get_tenant_contract_history(
    tenant_id: UUID = Path(..., description="Tenant ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get contract history for a specific tenant."""
    contract_service = ContractService(db)
    contracts = contract_service.get_tenant_contracts(tenant_id)
    return contracts


@router.get("/expiring", response_model=List[ContractResponse])
async def get_expiring_contracts(
    days: int = Query(30, ge=1, le=365, description="Number of days to look ahead"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get contracts expiring within the specified number of days."""
    contract_service = ContractService(db)
    contracts = contract_service.get_expiring_contracts(days)
    return contracts


@router.get("/statistics", response_model=ContractStatisticsResponse)
async def get_contract_statistics(
    start_date: Optional[date] = Query(None, description="Start date for statistics"),
    end_date: Optional[date] = Query(None, description="End date for statistics"),
    property_id: Optional[UUID] = Query(None, description="Filter by property ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get contract statistics with optional date range and property filter."""
    contract_service = ContractService(db)
    stats = contract_service.get_contract_statistics(start_date, end_date, property_id)
    return ContractStatisticsResponse(**stats)


@router.post("/{contract_id}/validate", response_model=Dict[str, Any])
async def validate_contract(
    contract_id: UUID = Path(..., description="Contract ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Validate a contract for business rule compliance."""
    contract_service = ContractService(db)
    contract = contract_service.get_contract(contract_id)
    if not contract:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contract not found")

    validation_result = contract_service.validate_contract(contract)
    return {
        "contract_id": contract_id,
        "is_valid": validation_result["is_valid"],
        "errors": validation_result.get("errors", []),
        "warnings": validation_result.get("warnings", []),
        "validated_at": datetime.utcnow().isoformat(),
    }
