from datetime import date, datetime
from decimal import Decimal
from typing import Dict, Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


class ContractBase(BaseModel):
    """Base contract schema with common fields."""

    property_id: UUID = Field(..., description="ID of the property being rented")
    tenant_id: UUID = Field(..., description="ID of the tenant")
    start_date: date = Field(..., description="Contract start date")
    end_date: date = Field(..., description="Contract end date")
    monthly_rent: Decimal = Field(..., gt=0, description="Monthly rent amount")
    deposit_amount: Optional[Decimal] = Field(None, ge=0, description="Security deposit amount")
    payment_day: int = Field(..., ge=1, le=31, description="Day of month for rent payment")
    late_fee: Optional[Decimal] = Field(None, ge=0, description="Late payment fee")
    late_fee_days: Optional[int] = Field(None, ge=0, description="Grace period days before late fee")
    contract_terms: Optional[str] = Field(None, description="Additional contract terms")
    notes: Optional[str] = Field(None, description="Internal notes")

    @validator("end_date")
    def end_date_after_start_date(cls, v, values):
        if "start_date" in values and v <= values["start_date"]:
            raise ValueError("End date must be after start date")
        return v

    @validator("monthly_rent", "deposit_amount", "late_fee")
    def validate_amounts(cls, v):
        if v is not None and v < 0:
            raise ValueError("Amount must be positive")
        return v


class ContractCreate(ContractBase):
    """Schema for creating a new contract."""

    pass


class ContractUpdate(BaseModel):
    """Schema for updating an existing contract."""

    start_date: Optional[date] = None
    end_date: Optional[date] = None
    monthly_rent: Optional[Decimal] = Field(None, gt=0)
    deposit_amount: Optional[Decimal] = Field(None, ge=0)
    payment_day: Optional[int] = Field(None, ge=1, le=31)
    late_fee: Optional[Decimal] = Field(None, ge=0)
    late_fee_days: Optional[int] = Field(None, ge=0)
    contract_terms: Optional[str] = None
    notes: Optional[str] = None
    status: Optional[str] = None

    @validator("end_date")
    def end_date_after_start_date(cls, v, values):
        if v is not None and "start_date" in values and values["start_date"] is not None:
            if v <= values["start_date"]:
                raise ValueError("End date must be after start date")
        return v


class ContractStatusUpdate(BaseModel):
    """Schema for updating contract status."""

    status: str = Field(..., description="New contract status")
    notes: Optional[str] = Field(None, description="Status change notes")

    @validator("status")
    def validate_status(cls, v):
        valid_statuses = ["draft", "pending", "active", "expired", "cancelled", "completed"]
        if v.lower() not in valid_statuses:
            raise ValueError(f'Status must be one of: {", ".join(valid_statuses)}')
        return v.lower()


class ContractRenewalRequest(BaseModel):
    """Schema for contract renewal requests."""

    new_end_date: date = Field(..., description="New contract end date")
    new_monthly_rent: Optional[Decimal] = Field(None, gt=0, description="New monthly rent (optional)")
    notes: Optional[str] = Field(None, description="Renewal notes")

    @validator("new_end_date")
    def validate_new_end_date(cls, v):
        if v <= date.today():
            raise ValueError("New end date must be in the future")
        return v


class ContractResponse(ContractBase):
    """Schema for contract responses."""

    id: UUID = Field(..., description="Contract ID")
    status: str = Field(..., description="Contract status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    created_by: UUID = Field(..., description="ID of user who created the contract")
    cancellation_date: Optional[date] = Field(None, description="Contract cancellation date")
    cancellation_reason: Optional[str] = Field(None, description="Cancellation reason")
    renewal_count: int = Field(default=0, description="Number of times contract was renewed")
    total_amount_paid: Optional[Decimal] = Field(None, description="Total amount paid to date")
    last_payment_date: Optional[date] = Field(None, description="Date of last payment")

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: float(v) if v is not None else None,
            UUID: lambda v: str(v) if v is not None else None,
            datetime: lambda v: v.isoformat() if v is not None else None,
            date: lambda v: v.isoformat() if v is not None else None,
        }


class ContractListResponse(BaseModel):
    """Schema for paginated contract list responses."""

    contracts: list[ContractResponse] = Field(..., description="List of contracts")
    total: int = Field(..., description="Total number of contracts")
    skip: int = Field(..., description="Number of contracts skipped")
    limit: int = Field(..., description="Number of contracts returned")


class ContractStatistics(BaseModel):
    """Schema for contract statistics."""

    total_contracts: int = Field(..., description="Total number of contracts")
    active_contracts: int = Field(..., description="Number of active contracts")
    pending_contracts: int = Field(..., description="Number of pending contracts")
    expired_contracts: int = Field(..., description="Number of expired contracts")
    cancelled_contracts: int = Field(..., description="Number of cancelled contracts")
    completed_contracts: int = Field(..., description="Number of completed contracts")
    total_monthly_value: Decimal = Field(..., description="Total monthly rental value")
    contracts_by_status: Dict[str, int] = Field(..., description="Contract count by status")
    average_contract_duration: Optional[int] = Field(None, description="Average contract duration in days")
    average_monthly_rent: Optional[Decimal] = Field(None, description="Average monthly rent")

    class Config:
        json_encoders = {Decimal: lambda v: float(v) if v is not None else None}


class ContractValidationResult(BaseModel):
    """Schema for contract validation results."""

    contract_id: UUID = Field(..., description="Contract ID")
    is_valid: bool = Field(..., description="Whether contract is valid")
    errors: list[str] = Field(default_factory=list, description="Validation errors")
    warnings: list[str] = Field(default_factory=list, description="Validation warnings")
    validated_at: datetime = Field(..., description="Validation timestamp")

    class Config:
        json_encoders = {
            UUID: lambda v: str(v) if v is not None else None,
            datetime: lambda v: v.isoformat() if v is not None else None,
        }


class ContractPaymentInfo(BaseModel):
    """Schema for contract payment information."""

    contract_id: UUID = Field(..., description="Contract ID")
    monthly_rent: Decimal = Field(..., description="Monthly rent amount")
    deposit_amount: Optional[Decimal] = Field(None, description="Security deposit amount")
    payment_day: int = Field(..., description="Monthly payment due day")
    late_fee: Optional[Decimal] = Field(None, description="Late payment fee")
    late_fee_days: Optional[int] = Field(None, description="Grace period for late fee")
    total_amount_paid: Optional[Decimal] = Field(None, description="Total amount paid")
    last_payment_date: Optional[date] = Field(None, description="Date of last payment")
    next_payment_due: Optional[date] = Field(None, description="Next payment due date")
    days_until_due: Optional[int] = Field(None, description="Days until next payment due")
    is_overdue: bool = Field(default=False, description="Whether payment is overdue")

    class Config:
        json_encoders = {
            Decimal: lambda v: float(v) if v is not None else None,
            UUID: lambda v: str(v) if v is not None else None,
            date: lambda v: v.isoformat() if v is not None else None,
        }


class ContractSummary(BaseModel):
    """Schema for contract summary information."""

    id: UUID
    property_address: str = Field(..., description="Property address")
    tenant_name: str = Field(..., description="Tenant name")
    status: str
    start_date: date
    end_date: date
    monthly_rent: Decimal
    days_remaining: Optional[int] = Field(None, description="Days until contract expires")
    is_expiring_soon: bool = Field(default=False, description="Whether contract expires within 30 days")

    class Config:
        from_attributes = True
        json_encoders = {
            Decimal: lambda v: float(v) if v is not None else None,
            UUID: lambda v: str(v) if v is not None else None,
            date: lambda v: v.isoformat() if v is not None else None,
        }
