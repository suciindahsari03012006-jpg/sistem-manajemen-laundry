
from sqlalchemy.orm import Session, joinedload

from models.entities import (
    Customer,
    LaundryServiceModel,
    Order,
    Payment
)


class LaundryRepository:
    """
    Data Access Layer:
    Mengelola komunikasi antara sistem dan database.
    """

    def __init__(self, db: Session):
        self.db = db

    # =================================
    # CUSTOMER
    # =================================

    def customers(self):
        return (
            self.db.query(Customer)
            .order_by(Customer.id.desc())
            .all()
        )

    def customer(self, customer_id):
        return self.db.get(Customer, customer_id)

    def add_customer(self, data):
        obj = Customer(**data.model_dump())
        return self._save(obj)

    def update_customer(self, customer_id, data):
        obj = self.customer(customer_id)

        if obj is None:
            return None

        for key, value in data.model_dump().items():
            setattr(obj, key, value)

        return self._save(obj)

    def delete_customer(self, customer_id):
        obj = self.customer(customer_id)

        if obj is None:
            return False

        self.db.delete(obj)
        self._commit()
        return True

    # =================================
    # LAUNDRY SERVICES
    # =================================

    def services(self):
        return (
            self.db.query(LaundryServiceModel)
            .order_by(LaundryServiceModel.id.desc())
            .all()
        )

    def service(self, service_id):
        return self.db.get(LaundryServiceModel, service_id)

    def add_service(self, data):
        obj = LaundryServiceModel(**data.model_dump())
        return self._save(obj)

    def update_service(self, service_id, data):
        obj = self.service(service_id)

        if obj is None:
            return None

        for key, value in data.model_dump().items():
            setattr(obj, key, value)

        return self._save(obj)

    def delete_service(self, service_id):
        obj = self.service(service_id)

        if obj is None:
            return False

        self.db.delete(obj)
        self._commit()
        return True

    # =================================
    # ORDERS
    # =================================

    def orders(self):
        return (
            self.db.query(Order)
            .options(
                joinedload(Order.customer),
                joinedload(Order.service)
            )
            .order_by(Order.id.desc())
            .all()
        )

    def order(self, order_id):
        return (
            self.db.query(Order)
            .options(
                joinedload(Order.customer),
                joinedload(Order.service)
            )
            .filter(Order.id == order_id)
            .first()
        )

    def add_order(self, **values):
        obj = Order(**values)
        return self._save(obj)

    def update_order(self, order_id, data):
        obj = self.order(order_id)

        if obj is None:
            return None

        for key, value in data.model_dump(
            exclude_unset=True
        ).items():
            setattr(obj, key, value)

        return self._save(obj)

    def delete_order(self, order_id):
        obj = self.order(order_id)

        if obj is None:
            return False

        self.db.query(Payment).filter(
            Payment.order_id == order_id
        ).delete()

        self.db.delete(obj)
        self._commit()
        return True

    # =================================
    # PAYMENTS
    # =================================

    def payments(self):
        return (
            self.db.query(Payment)
            .order_by(Payment.id.desc())
            .all()
        )

    def payment(self, payment_id):
        return self.db.get(Payment, payment_id)

    def payments_by_order(self, order_id):
        return (
            self.db.query(Payment)
            .filter(Payment.order_id == order_id)
            .order_by(Payment.id.desc())
            .all()
        )

    def add_payment(self, order_id, data):
        obj = Payment(
            order_id=order_id,
            amount=data.amount,
            method=data.method,
            payment_status="lunas"
        )
        return self._save(obj)

    def update_payment(self, payment_id, data):
        obj = self.payment(payment_id)

        if obj is None:
            return None

        update_data = data.model_dump(
            exclude_unset=True,
            exclude_none=True
        )

        for key, value in update_data.items():
            setattr(obj, key, value)

        return self._save(obj)

    def delete_payment(self, payment_id):
        obj = self.payment(payment_id)

        if obj is None:
            return False

        self.db.delete(obj)
        self._commit()
        return True

    # =================================
    # DATABASE TRANSACTION
    # =================================

    def _save(self, obj):
        self.db.add(obj)
        self._commit()
        self.db.refresh(obj)
        return obj

    def _commit(self):
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
