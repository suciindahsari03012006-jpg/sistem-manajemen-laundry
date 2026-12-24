
from fastapi import HTTPException

from business_logic.service import LaundryService

from business_logic.exceptions import (
    CustomerNotFoundError,
    InvalidOrderError,
    OrderNotFoundError,
    ServiceNotFoundError,
    PaymentNotFoundError,
    DuplicateDataError,
    ResourceConflictError,
    PaymentError,
)


class LaundryHandler:
    """
    Menangani request API dan meneruskannya
    ke Business Logic.
    """

    def __init__(self, service: LaundryService):
        self.service = service

    # =================================
    # ERROR HANDLING
    # =================================

    def _run(self, operation):
        try:
            return operation()

        except CustomerNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except OrderNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except ServiceNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except PaymentNotFoundError as exc:
            raise HTTPException(
                status_code=404,
                detail=str(exc)
            ) from exc

        except InvalidOrderError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc)
            ) from exc

        except PaymentError as exc:
            raise HTTPException(
                status_code=400,
                detail=str(exc)
            ) from exc

        except DuplicateDataError as exc:
            raise HTTPException(
                status_code=409,
                detail=str(exc)
            ) from exc

        except ResourceConflictError as exc:
            raise HTTPException(
                status_code=409,
                detail=str(exc)
            ) from exc

        except HTTPException:
            raise

        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail="Terjadi kesalahan internal pada server"
            ) from exc

    # =================================
    # CUSTOMER
    # =================================

    def get_customers(self):
        return self._run(self.service.get_customers)

    def get_customer(self, customer_id):
        return self._run(
            lambda: self.service.get_customer(customer_id)
        )

    def create_customer(self, data):
        return self._run(
            lambda: self.service.create_customer(data)
        )

    def update_customer(self, customer_id, data):
        return self._run(
            lambda: self.service.update_customer(
                customer_id, data
            )
        )

    def delete_customer(self, customer_id):
        return self._run(
            lambda: self.service.delete_customer(customer_id)
        )

    # =================================
    # LAUNDRY SERVICES
    # =================================

    def get_services(self):
        return self._run(self.service.get_services)

    def get_service(self, service_id):
        return self._run(
            lambda: self.service.get_service(service_id)
        )

    def create_service(self, data):
        return self._run(
            lambda: self.service.create_service(data)
        )

    def update_service(self, service_id, data):
        return self._run(
            lambda: self.service.update_service(
                service_id, data
            )
        )

    def delete_service(self, service_id):
        return self._run(
            lambda: self.service.delete_service(service_id)
        )

    # =================================
    # ORDERS
    # =================================

    def get_orders(self):
        return self._run(self.service.get_orders)

    def get_order(self, order_id):
        return self._run(
            lambda: self.service.get_order(order_id)
        )

    def create_order(self, data):
        return self._run(
            lambda: self.service.create_order(data)
        )

    def update_order(self, order_id, data):
        return self._run(
            lambda: self.service.update_order(
                order_id, data
            )
        )

    def update_order_status(self, order_id, data):
        return self._run(
            lambda: self.service.update_order_status(
                order_id, data
            )
        )

    def delete_order(self, order_id):
        return self._run(
            lambda: self.service.delete_order(order_id)
        )

    # =================================
    # PAYMENTS
    # =================================

    def get_payments(self):
        return self._run(self.service.get_payments)

    def get_payment(self, payment_id):
        return self._run(
            lambda: self.service.get_payment(payment_id)
        )

    def create_payment(self, order_id, data):
        return self._run(
            lambda: self.service.create_payment(
                order_id, data
            )
        )

    def update_payment(self, payment_id, data):
        return self._run(
            lambda: self.service.update_payment(
                payment_id, data
            )
        )

    def delete_payment(self, payment_id):
        return self._run(
            lambda: self.service.delete_payment(payment_id)
        )
