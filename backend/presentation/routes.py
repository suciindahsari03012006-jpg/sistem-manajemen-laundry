
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from data_access.repository import LaundryRepository
from business_logic.service import LaundryService
from presentation.handlers import LaundryHandler
from schemas.contracts import OrderIn


router = APIRouter()


def get_laundry_handler(
    db: Session = Depends(get_db)
):
    repository = LaundryRepository(db)
    service = LaundryService(repository)
    return LaundryHandler(service)


# =================================
# CUSTOMER
# =================================

@router.get("/api/layered/customers")
def get_customers(
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_customers()


@router.get("/api/layered/customers/{customer_id}")
def get_customer(
    customer_id: int,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.get_customer(customer_id)


# =================================
# ORDERS
# =================================

@router.post("/api/layered/orders", status_code=201)
def create_order(
    data: OrderIn,
    handler: LaundryHandler = Depends(get_laundry_handler)
):
    return handler.create_order(
        customer_id=data.customer_id,
        service_id=data.service_id,
        weight_kg=data.weight_kg
    )
