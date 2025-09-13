from __future__ import annotations

from typing import Optional, Annotated
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, StringConstraints

# Transaction ID: 8-12 alphanumeric characters (e.g., TXN12345678, PAYMENT123456)
TransactionID = Annotated[str, StringConstraints(pattern=r"^[A-Z0-9]{8,12}$")]


class PaymentMethod(str, Enum):
    CREDIT_CARD = "credit_card"
    DEBIT_CARD = "debit_card"
    PAYPAL = "paypal"
    BANK_TRANSFER = "bank_transfer"
    CASH = "cash"
    CRYPTOCURRENCY = "cryptocurrency"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentBase(BaseModel):
    transaction_id: TransactionID = Field(
        ...,
        description="Unique transaction identifier (8-12 alphanumeric characters).",
        json_schema_extra={"example": "TXN12345678"},
    )
    amount: Decimal = Field(
        ...,
        description="Payment amount in USD.",
        json_schema_extra={"example": "99.99"},
    )
    method: PaymentMethod = Field(
        ...,
        description="Payment method used.",
        json_schema_extra={"example": "credit_card"},
    )
    status: PaymentStatus = Field(
        PaymentStatus.PENDING,
        description="Current payment status.",
        json_schema_extra={"example": "pending"},
    )
    order_id: UUID = Field(
        ...,
        description="ID of the order this payment is for.",
        json_schema_extra={"example": "77777777-7777-4777-7777-777777777777"},
    )
    customer_id: UUID = Field(
        ...,
        description="ID of the customer making the payment.",
        json_schema_extra={"example": "11111111-1111-4111-8111-111111111111"},
    )
    notes: Optional[str] = Field(
        None,
        description="Additional notes about the payment.",
        json_schema_extra={"example": "Payment processed successfully"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "transaction_id": "TXN12345678",
                    "amount": "99.99",
                    "method": "credit_card",
                    "status": "pending",
                    "order_id": "77777777-7777-4777-7777-777777777777",
                    "customer_id": "11111111-1111-4111-8111-111111111111",
                    "notes": "Payment processed successfully",
                }
            ]
        }
    }


class PaymentCreate(PaymentBase):
    """Creation payload for a Payment."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "transaction_id": "PAY78901234",
                    "amount": "199.99",
                    "method": "paypal",
                    "status": "pending",
                    "order_id": "88888888-8888-4888-8888-888888888888",
                    "customer_id": "22222222-2222-4222-8222-222222222222",
                    "notes": "Express payment",
                }
            ]
        }
    }


class PaymentUpdate(BaseModel):
    """Partial update for a Payment; supply only fields to change."""
    transaction_id: Optional[TransactionID] = Field(
        None, description="Transaction ID.", json_schema_extra={"example": "TXN12345679"}
    )
    amount: Optional[Decimal] = Field(None, json_schema_extra={"example": "149.99"})
    method: Optional[PaymentMethod] = Field(None, json_schema_extra={"example": "debit_card"})
    status: Optional[PaymentStatus] = Field(None, json_schema_extra={"example": "completed"})
    order_id: Optional[UUID] = Field(None, json_schema_extra={"example": "99999999-9999-4999-8999-999999999999"})
    customer_id: Optional[UUID] = Field(None, json_schema_extra={"example": "33333333-3333-4333-8333-333333333333"})
    notes: Optional[str] = Field(None, json_schema_extra={"example": "Updated payment notes"})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"status": "completed", "notes": "Payment successful"},
                {"amount": "149.99"},
                {"method": "bank_transfer"},
            ]
        }
    }


class PaymentRead(PaymentBase):
    """Server representation returned to clients."""
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Payment ID.",
        json_schema_extra={"example": "44444444-4444-4444-8444-444444444444"},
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
                    "id": "44444444-4444-4444-8444-444444444444",
                    "transaction_id": "TXN12345678",
                    "amount": "99.99",
                    "method": "credit_card",
                    "status": "completed",
                    "order_id": "77777777-7777-4777-7777-777777777777",
                    "customer_id": "11111111-1111-4111-8111-111111111111",
                    "notes": "Payment processed successfully",
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }
