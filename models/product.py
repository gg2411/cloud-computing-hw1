from __future__ import annotations

from typing import Optional, Annotated
from uuid import UUID, uuid4
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, StringConstraints

# Product SKU: 3-5 uppercase letters + 3-6 digits (e.g., ABC123, XYZ123456)
ProductSKU = Annotated[str, StringConstraints(pattern=r"^[A-Z]{3,5}\d{3,6}$")]


class ProductBase(BaseModel):
    sku: ProductSKU = Field(
        ...,
        description="Product SKU (3-5 uppercase letters + 3-6 digits).",
        json_schema_extra={"example": "ABC123"},
    )
    name: str = Field(
        ...,
        description="Product name.",
        json_schema_extra={"example": "Wireless Headphones"},
    )
    description: Optional[str] = Field(
        None,
        description="Detailed product description.",
        json_schema_extra={"example": "High-quality wireless headphones with noise cancellation"},
    )
    price: Decimal = Field(
        ...,
        description="Product price in USD.",
        json_schema_extra={"example": "99.99"},
    )
    category: str = Field(
        ...,
        description="Product category.",
        json_schema_extra={"example": "Electronics"},
    )
    stock_quantity: int = Field(
        ...,
        description="Available stock quantity.",
        json_schema_extra={"example": 50},
    )
    is_active: bool = Field(
        True,
        description="Whether the product is active and available for purchase.",
        json_schema_extra={"example": True},
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "sku": "ABC123",
                    "name": "Wireless Headphones",
                    "description": "High-quality wireless headphones with noise cancellation",
                    "price": "99.99",
                    "category": "Electronics",
                    "stock_quantity": 50,
                    "is_active": True,
                }
            ]
        }
    }


class ProductCreate(ProductBase):
    """Creation payload for a Product."""
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "sku": "XYZ456",
                    "name": "Smart Watch",
                    "description": "Fitness tracking smartwatch with heart rate monitor",
                    "price": "199.99",
                    "category": "Wearables",
                    "stock_quantity": 25,
                    "is_active": True,
                }
            ]
        }
    }


class ProductUpdate(BaseModel):
    """Partial update for a Product; supply only fields to change."""
    sku: Optional[ProductSKU] = Field(
        None, description="Product SKU.", json_schema_extra={"example": "ABC124"}
    )
    name: Optional[str] = Field(None, json_schema_extra={"example": "Updated Product Name"})
    description: Optional[str] = Field(None, json_schema_extra={"example": "Updated description"})
    price: Optional[Decimal] = Field(None, json_schema_extra={"example": "149.99"})
    category: Optional[str] = Field(None, json_schema_extra={"example": "Updated Category"})
    stock_quantity: Optional[int] = Field(None, json_schema_extra={"example": 75})
    is_active: Optional[bool] = Field(None, json_schema_extra={"example": False})

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"name": "Updated Product Name", "price": "149.99"},
                {"stock_quantity": 75},
                {"is_active": False},
            ]
        }
    }


class ProductRead(ProductBase):
    """Server representation returned to clients."""
    id: UUID = Field(
        default_factory=uuid4,
        description="Server-generated Product ID.",
        json_schema_extra={"example": "88888888-8888-4888-8888-888888888888"},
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
                    "id": "88888888-8888-4888-8888-888888888888",
                    "sku": "ABC123",
                    "name": "Wireless Headphones",
                    "description": "High-quality wireless headphones with noise cancellation",
                    "price": "99.99",
                    "category": "Electronics",
                    "stock_quantity": 50,
                    "is_active": True,
                    "created_at": "2025-01-15T10:20:30Z",
                    "updated_at": "2025-01-16T12:00:00Z",
                }
            ]
        }
    }
