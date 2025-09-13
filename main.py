from __future__ import annotations

import os
import socket
from datetime import datetime

from typing import Dict, List
from uuid import UUID

from fastapi import FastAPI, HTTPException
from fastapi import Query, Path
from typing import Optional

from models.person import PersonCreate, PersonRead, PersonUpdate
from models.address import AddressCreate, AddressRead, AddressUpdate
from models.product import ProductCreate, ProductRead, ProductUpdate
from models.order import OrderCreate, OrderRead, OrderUpdate, OrderItemRead, OrderStatus
from models.customer import CustomerCreate, CustomerRead, CustomerUpdate
from models.payment import PaymentCreate, PaymentRead, PaymentUpdate, PaymentStatus, PaymentMethod
from models.health import Health

port = int(os.environ.get("FASTAPIPORT", 8000))

# -----------------------------------------------------------------------------
# Fake in-memory "databases"
# -----------------------------------------------------------------------------
persons: Dict[UUID, PersonRead] = {}
addresses: Dict[UUID, AddressRead] = {}
products: Dict[UUID, ProductRead] = {}
orders: Dict[UUID, OrderRead] = {}
customers: Dict[UUID, CustomerRead] = {}
payments: Dict[UUID, PaymentRead] = {}

app = FastAPI(
    title="E-Commerce Microservice API",
    description="Demo FastAPI app using Pydantic v2 models for Person, Address, Product, Order, Customer, and Payment",
    version="0.1.0",
)

# -----------------------------------------------------------------------------
# Address endpoints
# -----------------------------------------------------------------------------

def make_health(echo: Optional[str], path_echo: Optional[str]=None) -> Health:
    return Health(
        status=200,
        status_message="OK",
        timestamp=datetime.utcnow().isoformat() + "Z",
        ip_address=socket.gethostbyname(socket.gethostname()),
        echo=echo,
        path_echo=path_echo
    )

@app.get("/health", response_model=Health)
def get_health_no_path(echo: str | None = Query(None, description="Optional echo string")):
    # Works because path_echo is optional in the model
    return make_health(echo=echo, path_echo=None)

@app.get("/health/{path_echo}", response_model=Health)
def get_health_with_path(
    path_echo: str = Path(..., description="Required echo in the URL path"),
    echo: str | None = Query(None, description="Optional echo string"),
):
    return make_health(echo=echo, path_echo=path_echo)

@app.post("/addresses", response_model=AddressRead, status_code=201)
def create_address(address: AddressCreate):
    if address.id in addresses:
        raise HTTPException(status_code=400, detail="Address with this ID already exists")
    addresses[address.id] = AddressRead(**address.model_dump())
    return addresses[address.id]

@app.get("/addresses", response_model=List[AddressRead])
def list_addresses(
    street: Optional[str] = Query(None, description="Filter by street"),
    city: Optional[str] = Query(None, description="Filter by city"),
    state: Optional[str] = Query(None, description="Filter by state/region"),
    postal_code: Optional[str] = Query(None, description="Filter by postal code"),
    country: Optional[str] = Query(None, description="Filter by country"),
):
    results = list(addresses.values())

    if street is not None:
        results = [a for a in results if a.street == street]
    if city is not None:
        results = [a for a in results if a.city == city]
    if state is not None:
        results = [a for a in results if a.state == state]
    if postal_code is not None:
        results = [a for a in results if a.postal_code == postal_code]
    if country is not None:
        results = [a for a in results if a.country == country]

    return results

@app.get("/addresses/{address_id}", response_model=AddressRead)
def get_address(address_id: UUID):
    if address_id not in addresses:
        raise HTTPException(status_code=404, detail="Address not found")
    return addresses[address_id]

@app.patch("/addresses/{address_id}", response_model=AddressRead)
def update_address(address_id: UUID, update: AddressUpdate):
    if address_id not in addresses:
        raise HTTPException(status_code=404, detail="Address not found")
    stored = addresses[address_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    addresses[address_id] = AddressRead(**stored)
    return addresses[address_id]

# -----------------------------------------------------------------------------
# Product endpoints
# -----------------------------------------------------------------------------

@app.post("/products", response_model=ProductRead, status_code=201)
def create_product(product: ProductCreate):
    if product.sku in [p.sku for p in products.values()]:
        raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    product_read = ProductRead(**product.model_dump())
    products[product_read.id] = product_read
    return product_read

@app.get("/products", response_model=List[ProductRead])
def list_products(
    sku: Optional[str] = Query(None, description="Filter by product SKU"),
    name: Optional[str] = Query(None, description="Filter by product name"),
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, description="Filter by minimum price"),
    max_price: Optional[float] = Query(None, description="Filter by maximum price"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    in_stock: Optional[bool] = Query(None, description="Filter by stock availability"),
):
    results = list(products.values())

    if sku is not None:
        results = [p for p in results if p.sku == sku]
    if name is not None:
        results = [p for p in results if name.lower() in p.name.lower()]
    if category is not None:
        results = [p for p in results if p.category.lower() == category.lower()]
    if min_price is not None:
        results = [p for p in results if float(p.price) >= min_price]
    if max_price is not None:
        results = [p for p in results if float(p.price) <= max_price]
    if is_active is not None:
        results = [p for p in results if p.is_active == is_active]
    if in_stock is not None:
        if in_stock:
            results = [p for p in results if p.stock_quantity > 0]
        else:
            results = [p for p in results if p.stock_quantity == 0]

    return results

@app.get("/products/{product_id}", response_model=ProductRead)
def get_product(product_id: UUID):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    return products[product_id]

@app.patch("/products/{product_id}", response_model=ProductRead)
def update_product(product_id: UUID, update: ProductUpdate):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Check if SKU is being updated and if it already exists
    if update.sku is not None:
        existing_sku = any(p.sku == update.sku and p.id != product_id for p in products.values())
        if existing_sku:
            raise HTTPException(status_code=400, detail="Product with this SKU already exists")
    
    stored = products[product_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    products[product_id] = ProductRead(**stored)
    return products[product_id]

@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: UUID):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found")
    del products[product_id]
    return None

# -----------------------------------------------------------------------------
# Person endpoints
# -----------------------------------------------------------------------------
@app.post("/persons", response_model=PersonRead, status_code=201)
def create_person(person: PersonCreate):
    # Each person gets its own UUID; stored as PersonRead
    person_read = PersonRead(**person.model_dump())
    persons[person_read.id] = person_read
    return person_read

@app.get("/persons", response_model=List[PersonRead])
def list_persons(
    uni: Optional[str] = Query(None, description="Filter by Columbia UNI"),
    first_name: Optional[str] = Query(None, description="Filter by first name"),
    last_name: Optional[str] = Query(None, description="Filter by last name"),
    email: Optional[str] = Query(None, description="Filter by email"),
    phone: Optional[str] = Query(None, description="Filter by phone number"),
    birth_date: Optional[str] = Query(None, description="Filter by date of birth (YYYY-MM-DD)"),
    city: Optional[str] = Query(None, description="Filter by city of at least one address"),
    country: Optional[str] = Query(None, description="Filter by country of at least one address"),
):
    results = list(persons.values())

    if uni is not None:
        results = [p for p in results if p.uni == uni]
    if first_name is not None:
        results = [p for p in results if p.first_name == first_name]
    if last_name is not None:
        results = [p for p in results if p.last_name == last_name]
    if email is not None:
        results = [p for p in results if p.email == email]
    if phone is not None:
        results = [p for p in results if p.phone == phone]
    if birth_date is not None:
        results = [p for p in results if str(p.birth_date) == birth_date]

    # nested address filtering
    if city is not None:
        results = [p for p in results if any(addr.city == city for addr in p.addresses)]
    if country is not None:
        results = [p for p in results if any(addr.country == country for addr in p.addresses)]

    return results

@app.get("/persons/{person_id}", response_model=PersonRead)
def get_person(person_id: UUID):
    if person_id not in persons:
        raise HTTPException(status_code=404, detail="Person not found")
    return persons[person_id]

@app.patch("/persons/{person_id}", response_model=PersonRead)
def update_person(person_id: UUID, update: PersonUpdate):
    if person_id not in persons:
        raise HTTPException(status_code=404, detail="Person not found")
    stored = persons[person_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    persons[person_id] = PersonRead(**stored)
    return persons[person_id]

# -----------------------------------------------------------------------------
# Order endpoints
# -----------------------------------------------------------------------------

def calculate_order_totals(items: List[OrderItemRead]) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    """Calculate subtotal, tax, shipping, and total for an order."""
    from decimal import Decimal
    
    subtotal = sum(item.total_price for item in items)
    tax_rate = Decimal("0.08")  # 8% tax rate
    tax_amount = subtotal * tax_rate
    shipping_cost = Decimal("9.99") if subtotal < Decimal("100.00") else Decimal("0.00")
    total_amount = subtotal + tax_amount + shipping_cost
    
    return subtotal, tax_amount, shipping_cost, total_amount

@app.post("/orders", response_model=OrderRead, status_code=201)
def create_order(order: OrderCreate):
    # Check if order number already exists
    if order.order_number in [o.order_number for o in orders.values()]:
        raise HTTPException(status_code=400, detail="Order with this number already exists")
    
    # Validate that all products exist and are active
    for item in order.items:
        if item.product_id not in products:
            raise HTTPException(status_code=400, detail=f"Product {item.product_id} not found")
        product = products[item.product_id]
        if not product.is_active:
            raise HTTPException(status_code=400, detail=f"Product {product.name} is not active")
        if product.stock_quantity < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for product {product.name}")
    
    # Create order items with calculated totals
    order_items = []
    for item in order.items:
        product = products[item.product_id]
        total_price = item.quantity * item.unit_price
        order_item = OrderItemRead(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            total_price=total_price
        )
        order_items.append(order_item)
    
    # Calculate totals
    subtotal, tax_amount, shipping_cost, total_amount = calculate_order_totals(order_items)
    
    # Create order
    order_data = order.model_dump()
    order_data["items"] = [item.model_dump() for item in order_items]
    order_data["subtotal"] = subtotal
    order_data["tax_amount"] = tax_amount
    order_data["shipping_cost"] = shipping_cost
    order_data["total_amount"] = total_amount
    
    order_read = OrderRead(**order_data)
    orders[order_read.id] = order_read
    
    # Update product stock quantities
    for item in order.items:
        products[item.product_id].stock_quantity -= item.quantity
    
    return order_read

@app.get("/orders", response_model=List[OrderRead])
def list_orders(
    order_number: Optional[str] = Query(None, description="Filter by order number"),
    customer_name: Optional[str] = Query(None, description="Filter by customer name"),
    customer_email: Optional[str] = Query(None, description="Filter by customer email"),
    status: Optional[OrderStatus] = Query(None, description="Filter by order status"),
    min_total: Optional[float] = Query(None, description="Filter by minimum total amount"),
    max_total: Optional[float] = Query(None, description="Filter by maximum total amount"),
):
    results = list(orders.values())

    if order_number is not None:
        results = [o for o in results if o.order_number == order_number]
    if customer_name is not None:
        results = [o for o in results if customer_name.lower() in o.customer_name.lower()]
    if customer_email is not None:
        results = [o for o in results if o.customer_email.lower() == customer_email.lower()]
    if status is not None:
        results = [o for o in results if o.status == status]
    if min_total is not None:
        results = [o for o in results if float(o.total_amount) >= min_total]
    if max_total is not None:
        results = [o for o in results if float(o.total_amount) <= max_total]

    return results

@app.get("/orders/{order_id}", response_model=OrderRead)
def get_order(order_id: UUID):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders[order_id]

@app.patch("/orders/{order_id}", response_model=OrderRead)
def update_order(order_id: UUID, update: OrderUpdate):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Check if order number is being updated and if it already exists
    if update.order_number is not None:
        existing_order_number = any(o.order_number == update.order_number and o.id != order_id for o in orders.values())
        if existing_order_number:
            raise HTTPException(status_code=400, detail="Order with this number already exists")
    
    stored = orders[order_id].model_dump()
    update_data = update.model_dump(exclude_unset=True)
    
    # If items are being updated, recalculate totals
    if "items" in update_data:
        # Validate new items
        for item in update_data["items"]:
            if item["product_id"] not in products:
                raise HTTPException(status_code=400, detail=f"Product {item['product_id']} not found")
            product = products[item["product_id"]]
            if not product.is_active:
                raise HTTPException(status_code=400, detail=f"Product {product.name} is not active")
        
        # Create order items with calculated totals
        order_items = []
        for item in update_data["items"]:
            product = products[item["product_id"]]
            total_price = item["quantity"] * item["unit_price"]
            order_item = OrderItemRead(
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                total_price=total_price
            )
            order_items.append(order_item)
        
        # Calculate new totals
        subtotal, tax_amount, shipping_cost, total_amount = calculate_order_totals(order_items)
        update_data["items"] = [item.model_dump() for item in order_items]
        update_data["subtotal"] = subtotal
        update_data["tax_amount"] = tax_amount
        update_data["shipping_cost"] = shipping_cost
        update_data["total_amount"] = total_amount
    
    stored.update(update_data)
    orders[order_id] = OrderRead(**stored)
    return orders[order_id]

@app.delete("/orders/{order_id}", status_code=204)
def delete_order(order_id: UUID):
    if order_id not in orders:
        raise HTTPException(status_code=404, detail="Order not found")
    del orders[order_id]
    return None

# -----------------------------------------------------------------------------
# Customer endpoints
# -----------------------------------------------------------------------------

@app.post("/customers", response_model=CustomerRead, status_code=201)
def create_customer(customer: CustomerCreate):
    # Check if customer ID already exists
    if customer.customer_id in [c.customer_id for c in customers.values()]:
        raise HTTPException(status_code=400, detail="Customer with this ID already exists")
    
    customer_read = CustomerRead(**customer.model_dump())
    customers[customer_read.id] = customer_read
    return customer_read

@app.get("/customers", response_model=List[CustomerRead])
def list_customers(
    customer_id: Optional[str] = Query(None, description="Filter by customer ID"),
    first_name: Optional[str] = Query(None, description="Filter by first name"),
    last_name: Optional[str] = Query(None, description="Filter by last name"),
    email: Optional[str] = Query(None, description="Filter by email"),
    phone: Optional[str] = Query(None, description="Filter by phone number"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
):
    results = list(customers.values())

    if customer_id is not None:
        results = [c for c in results if c.customer_id == customer_id]
    if first_name is not None:
        results = [c for c in results if first_name.lower() in c.first_name.lower()]
    if last_name is not None:
        results = [c for c in results if last_name.lower() in c.last_name.lower()]
    if email is not None:
        results = [c for c in results if c.email.lower() == email.lower()]
    if phone is not None:
        results = [c for c in results if c.phone == phone]
    if is_active is not None:
        results = [c for c in results if c.is_active == is_active]

    return results

@app.get("/customers/{customer_uuid}", response_model=CustomerRead)
def get_customer(customer_uuid: UUID):
    if customer_uuid not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customers[customer_uuid]

@app.patch("/customers/{customer_uuid}", response_model=CustomerRead)
def update_customer(customer_uuid: UUID, update: CustomerUpdate):
    if customer_uuid not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Check if customer ID is being updated and if it already exists
    if update.customer_id is not None:
        existing_customer_id = any(c.customer_id == update.customer_id and c.id != customer_uuid for c in customers.values())
        if existing_customer_id:
            raise HTTPException(status_code=400, detail="Customer with this ID already exists")
    
    stored = customers[customer_uuid].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    customers[customer_uuid] = CustomerRead(**stored)
    return customers[customer_uuid]

@app.delete("/customers/{customer_uuid}", status_code=204)
def delete_customer(customer_uuid: UUID):
    if customer_uuid not in customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    del customers[customer_uuid]
    return None

# -----------------------------------------------------------------------------
# Payment endpoints
# -----------------------------------------------------------------------------

@app.post("/payments", response_model=PaymentRead, status_code=201)
def create_payment(payment: PaymentCreate):
    # Check if transaction ID already exists
    if payment.transaction_id in [p.transaction_id for p in payments.values()]:
        raise HTTPException(status_code=400, detail="Payment with this transaction ID already exists")
    
    # Validate that order exists
    if payment.order_id not in orders:
        raise HTTPException(status_code=400, detail="Order not found")
    
    # Validate that customer exists
    if payment.customer_id not in customers:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    payment_read = PaymentRead(**payment.model_dump())
    payments[payment_read.id] = payment_read
    return payment_read

@app.get("/payments", response_model=List[PaymentRead])
def list_payments(
    transaction_id: Optional[str] = Query(None, description="Filter by transaction ID"),
    order_id: Optional[UUID] = Query(None, description="Filter by order ID"),
    customer_id: Optional[UUID] = Query(None, description="Filter by customer ID"),
    method: Optional[PaymentMethod] = Query(None, description="Filter by payment method"),
    status: Optional[PaymentStatus] = Query(None, description="Filter by payment status"),
    min_amount: Optional[float] = Query(None, description="Filter by minimum amount"),
    max_amount: Optional[float] = Query(None, description="Filter by maximum amount"),
):
    results = list(payments.values())

    if transaction_id is not None:
        results = [p for p in results if p.transaction_id == transaction_id]
    if order_id is not None:
        results = [p for p in results if p.order_id == order_id]
    if customer_id is not None:
        results = [p for p in results if p.customer_id == customer_id]
    if method is not None:
        results = [p for p in results if p.method == method]
    if status is not None:
        results = [p for p in results if p.status == status]
    if min_amount is not None:
        results = [p for p in results if float(p.amount) >= min_amount]
    if max_amount is not None:
        results = [p for p in results if float(p.amount) <= max_amount]

    return results

@app.get("/payments/{payment_id}", response_model=PaymentRead)
def get_payment(payment_id: UUID):
    if payment_id not in payments:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payments[payment_id]

@app.patch("/payments/{payment_id}", response_model=PaymentRead)
def update_payment(payment_id: UUID, update: PaymentUpdate):
    if payment_id not in payments:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    # Check if transaction ID is being updated and if it already exists
    if update.transaction_id is not None:
        existing_transaction_id = any(p.transaction_id == update.transaction_id and p.id != payment_id for p in payments.values())
        if existing_transaction_id:
            raise HTTPException(status_code=400, detail="Payment with this transaction ID already exists")
    
    # Validate order and customer if being updated
    if update.order_id is not None and update.order_id not in orders:
        raise HTTPException(status_code=400, detail="Order not found")
    if update.customer_id is not None and update.customer_id not in customers:
        raise HTTPException(status_code=400, detail="Customer not found")
    
    stored = payments[payment_id].model_dump()
    stored.update(update.model_dump(exclude_unset=True))
    payments[payment_id] = PaymentRead(**stored)
    return payments[payment_id]

@app.delete("/payments/{payment_id}", status_code=204)
def delete_payment(payment_id: UUID):
    if payment_id not in payments:
        raise HTTPException(status_code=404, detail="Payment not found")
    del payments[payment_id]
    return None

# -----------------------------------------------------------------------------
# Root
# -----------------------------------------------------------------------------
@app.get("/")
def root():
    return {"message": "Welcome to the E-Commerce Microservice API. See /docs for OpenAPI UI."}

# -----------------------------------------------------------------------------
# Entrypoint for `python main.py`
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
