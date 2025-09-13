from __future__ import annotations

from typing import Optional, List, Annotated
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal
from enum import Enum
from pydantic import BaseModel, Field, StringConstraints

# Order Number: 2-3 uppercase letters + 6-8 digits (e.g., OR123456, INV12345678)
OrderNumber = Annotated[str, StringConstraints(pattern=r"^[A-Z]{2,3}\d{6,8}$")]


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class OrderItemBase(BaseModel):
    product_id: UUID = Field(
        ...,
        description="ID of the product being ordered.",
        json_schema_extra={"example": "88888888-8888-4888-8888-888888888888"},
    )
    quantity: int = Field(
        ...,
        description="Quantity of the product ordered.",
        json_schema_extra={"example": 2},
    )
    unit_price: Decimal = Field(
        ...,
        description="Price per unit at the time of order.",
        json_schema_extra={"example": "99.99"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "product_id": "88888888-8888-4888-8888-888888888888",
                    "quantity": 2,
                    "unit_price": "99.99",
                }
            ]
        }
    }


class OrderItemRead(OrderItemBase):
    """Order item with calculated total."""
    total_price: Decimal = Field(
        ...,
        description="Total price for this item (quantity × unit_price).",
        json_schema_extra={"example": "199.98"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "product_id": "88888888-8888-4888-8888-888888888888",
                    "quantity": 2,
                    "unit_price": "99.99",
                    "total_price": "199.98",
                }
            ]
        }
    }


class OrderBase(BaseModel):
    order_number: OrderNumber = Field(
        ...,
        description="Unique order number (2-3 uppercase letters + 6-8 digits).",
        json_schema_extra={"example": "OR123456"},
    )
    customer_name: str = Field(
        ...,
        description="Name of the customer placing the order.",
        json_schema_extra={"example": "John Doe"},
    )
    customer_email: str = Field(
        ...,
        description="Email address of the customer.",
        json_schema_extra={"example": "john.doe@example.com"},
    )
    shipping_address: str = Field(
        ...,
        description="Shipping address for the order.",
        json_schema_extra={"example": "123 Main St, New York, NY 10001"},
    )
    status: OrderStatus = Field(
        OrderStatus.PENDING,
        description="Current status of the order.",
        json_schema_extra={"example": "pending"},
    )
    items: List[OrderItemBase] = Field(
        ...,
        description="List of items in the order.",
        json_schema_extra={
            "example": [
                {
                    "product_id": "88888888-8888-4888-8888-888888888888",
                    "quantity": 2,
                    "unit_price": "99.99",
                }
            ]
        },
    )
    notes: Optional[str] = Field(
        None,
        description="Additional notes for the order.",
        json_schema_extra={"example": "Please deliver after 5 PM"},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "order_number": "OR123456",
                    "customer_name": "John Doe",
                    "customer_email": "john.doe@example.com",
                    "shipping_address": "123 Main St, New York, NY 10001",
                    "status": "pending",
                    "items": [
                        {
                            "product_id": "88888888-8888-4888-8888-888888888888",
                            "quantity": 2,
                            "unit_price": "99.99",
                        }
                    ],
                    "notes": "Please deliver after 5 PM",
                }
            ]
        }
    }


class OrderCreate(OrderBase):
    """Creation payload for an Order."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "order_number": "INV789012",
                    "customer_name": "Jane Smith",
                    "customer_email": "jane.smith@example.com",
                    "shipping_address": "456 Oak Ave, Los Angeles, CA 90210",
                    "status": "pending",
                    "items": [
                        {
                            "product_id": "88888888-8888-4888-8888-888888888888",
                            "quantity": 1,
                            "unit_price": "199.99",
                        }
                    ],
                    "notes": "Gift wrapping requested",
                }
            ]
        }
    }


class OrderUpdate(BaseModel):
    """Partial update for an Order; supply only fields to change."""
    order_number: Optional[OrderNumber] = Field(
        None, description="Order number.", json_schema_extra={"example": "OR123457"}
    )
    customer_name: Optional[str] = Field(None, json_schema_extra={"example": "Updated Name"})
    customer_email: Optional[str] = Field(None, json_schema_extra={"example": "updated@example.com"})
    shipping_address: Optional[str] = Field(None, json_schema_extra={"example": "Updated Address"})
    status: Optional[OrderStatus] = Field(None, json_schema_extra={"example": "confirmed"})
    items: Optional[List[OrderItemBase]] = Field(
        None,
        description="Replace the entire set of items with this list.",
        json_schema_extra={
            "example": [
                {
                    "product_id": "88888888-8888-4888-8888-888888888888",
                    "quantity": 3,
                    "unit_price": "99.99",
                }
            ]
        },
    )
    notes: Optional[str] = Field(None, json_schema_extra={"example": "Updated notes"})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"status": "confirmed"},
                {"customer_name": "Updated Name"},
                {
                    "items": [
                        {
                            "product_id": "88888888-8888-4888-8888-888888888888",
                            "quantity": 3,
                            "unit_price": "99.99",
                        }
                    ]
                },
            ]
        }
    }


class OrderRead(OrderBase):
    """Server representation returned to clients."""
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Order ID.",
        json_schema_extra={"example": "77777777-7777-4777-7777-777777777777"},
    )
    items: List[OrderItemRead] = Field(
        ...,
        description="List of items in the order with calculated totals.",
    )
    subtotal: Decimal = Field(
        ...,
        description="Subtotal before tax and shipping.",
        json_schema_extra={"example": "199.98"},
    )
    tax_amount: Decimal = Field(
        ...,
        description="Tax amount calculated on the subtotal.",
        json_schema_extra={"example": "16.00"},
    )
    shipping_cost: Decimal = Field(
        ...,
        description="Shipping cost for the order.",
        json_schema_extra={"example": "9.99"},
    )
    total_amount: Decimal = Field(
        ...,
        description="Total amount including tax and shipping.",
        json_schema_extra={"example": "225.97"},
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
                    "id": "77777777-7777-4777-7777-777777777777",
                    "order_number": "OR123456",
                    "customer_name": "John Doe",
                    "customer_email": "john.doe@example.com",
                    "shipping_address": "123 Main St, New York, NY 10001",
                    "status": "pending",
                    "items": [
                        {
                            "product_id": "88888888-8888-4888-8888-888888888888",
                            "quantity": 2,
                            "unit_price": "99.99",
                            "total_price": "199.98",
                        }
                    ],
                    "notes": "Please deliver after 5 PM",
                    "subtotal": "199.98",
                    "tax_amount": "16.00",
                    "shipping_cost": "9.99",
                    "total_amount": "225.97",
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }
