
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from data_access.repository import LaundryRepository
from business_logic.service import LaundryService
from presentation.handlers import LaundryHandler

from schemas.contracts import (
    CustomerIn,
    CustomerOut,
    ServiceIn,
    ServiceOut,
    OrderIn,
    OrderStatusIn,
    PaymentIn,
    PaymentUpdate,
    PaymentOut
)


router = APIRouter()


# =========================================
# DEPENDENCY INJECTION
# =========================================

def get_laundry_handler(db: Session = Depends(get_db)):
    repository = LaundryRepository(db)
    service = LaundryService(repository)
    return LaundryHandler(service)


# =========================================
# CUSTOMER
# =========================================

@router.post(
    "/api/customers",
    response_model=CustomerOut,
    status_code=201
)
def create_customer(
    data: CustomerIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.create_customer(data)


@router.get(
    "/api/customers",
    response_model=list[CustomerOut]
)
def list_customers(
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_customers()


@router.get(
    "/api/customers/{customer_id}",
    response_model=CustomerOut
)
def get_customer(
    customer_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_customer(customer_id)


@router.put(
    "/api/customers/{customer_id}",
    response_model=CustomerOut
)
def update_customer(
    customer_id: int,
    data: CustomerIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.update_customer(customer_id, data)


@router.delete("/api/customers/{customer_id}")
def delete_customer(
    customer_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    handler.delete_customer(customer_id)
    return {"message": "Pelanggan berhasil dihapus"}


# =========================================
# LAUNDRY SERVICES
# =========================================

@router.post(
    "/api/services",
    response_model=ServiceOut,
    status_code=201
)
def create_service(
    data: ServiceIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.create_service(data)


@router.get(
    "/api/services",
    response_model=list[ServiceOut]
)
def list_services(
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_services()


@router.get(
    "/api/services/{service_id}",
    response_model=ServiceOut
)
def get_service(
    service_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_service(service_id)


@router.put(
    "/api/services/{service_id}",
    response_model=ServiceOut
)
def update_service(
    service_id: int,
    data: ServiceIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.update_service(service_id, data)


@router.delete("/api/services/{service_id}")
def delete_service(
    service_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    handler.delete_service(service_id)
    return {"message": "Layanan berhasil dihapus"}


# =========================================
# ORDERS
# =========================================

@router.post("/api/orders", status_code=201)
def create_order(
    data: OrderIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    order = handler.create_order(data)

    return {
        "id": order.id,
        "order_code": order.order_code,
        "customer_id": order.customer_id,
        "customer_name": (
            order.customer.name if order.customer else None
        ),
        "service_id": order.service_id,
        "service_name": (
            order.service.name if order.service else None
        ),
        "weight_kg": order.weight_kg,
        "status": order.status,
        "total_price": order.total_price
    }


@router.get("/api/orders")
def list_orders(
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    orders = handler.get_orders()

    return [
        {
            "id": order.id,
            "order_code": order.order_code,
            "customer_id": order.customer_id,
            "customer_name": (
                order.customer.name if order.customer else None
            ),
            "service_id": order.service_id,
            "service_name": (
                order.service.name if order.service else None
            ),
            "weight_kg": order.weight_kg,
            "status": order.status,
            "total_price": order.total_price,
            "created_at": order.created_at
        }
        for order in orders
    ]


@router.get("/api/orders/{order_id}")
def get_order(
    order_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    order = handler.get_order(order_id)

    return {
        "id": order.id,
        "order_code": order.order_code,
        "customer_id": order.customer_id,
        "customer_name": (
            order.customer.name if order.customer else None
        ),
        "service_id": order.service_id,
        "service_name": (
            order.service.name if order.service else None
        ),
        "weight_kg": order.weight_kg,
        "status": order.status,
        "total_price": order.total_price,
        "created_at": order.created_at
    }


@router.put("/api/orders/{order_id}")
def update_order(
    order_id: int,
    data: OrderIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    order = handler.update_order(order_id, data)
    service = handler.get_service(order.service_id)

    return {
        "message": "Pesanan berhasil diperbarui",
        "id": order.id,
        "customer_id": order.customer_id,
        "service_id": order.service_id,
        "service_name": service.name,
        "weight_kg": order.weight_kg,
        "total_price": order.total_price,
        "status": order.status
    }


@router.put("/api/orders/{order_id}/status")
@router.patch("/api/orders/{order_id}/status")
def update_order_status(
    order_id: int,
    data: OrderStatusIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    order = handler.update_order_status(order_id, data)

    return {
        "message": "Status pesanan diperbarui",
        "status": order.status
    }


@router.delete("/api/orders/{order_id}")
def delete_order(
    order_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    handler.delete_order(order_id)
    return {"message": "Pesanan berhasil dihapus"}


# =========================================
# PAYMENTS
# =========================================

@router.post(
    "/api/orders/{order_id}/payments",
    response_model=PaymentOut,
    status_code=201
)
def create_payment(
    order_id: int,
    data: PaymentIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.create_payment(order_id, data)


@router.get(
    "/api/payments",
    response_model=list[PaymentOut]
)
def list_payments(
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_payments()


@router.get(
    "/api/payments/{payment_id}",
    response_model=PaymentOut
)
def get_payment(
    payment_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_payment(payment_id)


@router.put(
    "/api/payments/{payment_id}",
    response_model=PaymentOut
)
def update_payment(
    payment_id: int,
    data: PaymentUpdate,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.update_payment(payment_id, data)


@router.delete("/api/payments/{payment_id}")
def delete_payment(
    payment_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    handler.delete_payment(payment_id)
    return {"message": "Pembayaran berhasil dihapus"}
