from __future__ import annotations

from typing import Optional, Annotated
from uuid import UUID, uuid4
from datetime import datetime
from pydantic import BaseModel, Field, EmailStr, StringConstraints

# Customer ID: 2-4 uppercase letters + 6-8 digits (e.g., CUST123456, VIP12345678)
CustomerID = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2,4}\d{6,8}$")]


class CustomerBase(BaseModel):
    customer_id: CustomerID = Field(
        ...,
        description="Unique customer identifier (2-4 uppercase letters + 6-8 digits).",
        json_schema_extra={"example": "CUST123456"},
    )
    first_name: str = Field(
        ...,
        description="Customer's first name.",
        json_schema_extra={"example": "John"},
    )
    last_name: str = Field(
        ...,
        description="Customer's last name.",
        json_schema_extra={"example": "Doe"},
    )
    email: EmailStr = Field(
        ...,
        description="Customer's email address.",
        json_schema_extra={"example": "john.doe@example.com"},
    )
    phone: Optional[str] = Field(
        None,
        description="Customer's phone number.",
        json_schema_extra={"example": "+1-555-123-4567"},
    )
    address: str = Field(
        ...,
        description="Customer's primary address.",
        json_schema_extra={"example": "123 Main St, New York, NY 10001"},
    )
    is_active: bool = Field(
        True,
        description="Whether the customer account is active.",
        json_schema_extra={"example": True},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "customer_id": "CUST123456",
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@example.com",
                    "phone": "+1-555-123-4567",
                    "address": "123 Main St, New York, NY 10001",
                    "is_active": True,
                }
            ]
        }
    }


class CustomerCreate(CustomerBase):
    """Creation payload for a Customer."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "customer_id": "VIP789012",
                    "first_name": "Jane",
                    "last_name": "Smith",
                    "email": "jane.smith@example.com",
                    "phone": "+1-555-987-6543",
                    "address": "456 Oak Ave, Los Angeles, CA 90210",
                    "is_active": True,
                }
            ]
        }
    }


class CustomerUpdate(BaseModel):
    """Partial update for a Customer; supply only fields to change."""
    customer_id: Optional[CustomerID] = Field(
        None, description="Customer ID.", json_schema_extra={"example": "CUST123457"}
    )
    first_name: Optional[str] = Field(None, json_schema_extra={"example": "Updated First Name"})
    last_name: Optional[str] = Field(None, json_schema_extra={"example": "Updated Last Name"})
    email: Optional[EmailStr] = Field(None, json_schema_extra={"example": "updated@example.com"})
    phone: Optional[str] = Field(None, json_schema_extra={"example": "+1-555-999-8888"})
    address: Optional[str] = Field(None, json_schema_extra={"example": "Updated Address"})
    is_active: Optional[bool] = Field(None, json_schema_extra={"example": False})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"first_name": "Updated Name", "email": "newemail@example.com"},
                {"phone": "+1-555-999-8888"},
                {"is_active": False},
            ]
        }
    }


class CustomerRead(CustomerBase):
    """Server representation returned to clients."""
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Customer ID.",
        json_schema_extra={"example": "11111111-1111-4111-8111-111111111111"},
    )
    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Creation timestamp (UTC).",
        json_schema_extra={"example": "2025-01-15T10:20:30Z"},
    )
    updated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last update timestamp (UTC).",
        json_schema_extra={"example": "2025-01-16T12:00:00Z"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "id": "11111111-1111-4111-8111-111111111111",
                    "customer_id": "CUST123456",
                    "first_name": "John",
                    "last_name": "Doe",
                    "email": "john.doe@example.com",
                    "phone": "+1-555-123-4567",
                    "address": "123 Main St, New York, NY 10001",
                    "is_active": True,
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }
