
from fastapi import HTTPException

from business_logic.service import LaundryService
from business_logic.exceptions import (
    CustomerNotFoundError,
    InvalidOrderError
)


class LaundryHandler:
    """
    Menangani permintaan dari Presentation
    dan meneruskannya ke Business Logic.
    """

    def __init__(self, service: LaundryService):
        self.service = service

    # =================================
    # CUSTOMER
    # =================================

    def get_customers(self):
        try:
            return self.service.get_customers()
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail="Gagal mengambil data pelanggan"
            ) from exc

    def get_customer(self, customer_id):
        try:
            return self.service.get_customer(customer_id)

        except CustomerNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

    # =================================
    # ORDERS
    # =================================

    def create_order(
        self,
        customer_id,
        service_id,
        weight_kg
    ):
        try:
            order = self.service.create_order(
                customer_id=customer_id,
                service_id=service_id,
                weight_kg=weight_kg
            )

            return {
                "id": order.id,
                "order_code": order.order_code,
                "customer_id": order.customer_id,
                "service_id": order.service_id,
                "weight_kg": order.weight_kg,
                "status": order.status,
                "total_price": order.total_price
            }

        except CustomerNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except InvalidOrderError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc)
            ) from exc

        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail="Terjadi kesalahan pada server"
            ) from exc