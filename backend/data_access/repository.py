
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

    def customer_by_phone(self, phone):
        return (
            self.db.query(Customer)
            .filter(Customer.phone == phone)
            .first()
        )

    def orders_by_customer(self, customer_id):
        return (
            self.db.query(Order)
            .filter(Order.customer_id == customer_id)
            .all()
        )

    def add_customer(self, data):
        obj = Customer(**data)
        return self._save(obj)

    def update_customer(self, customer_id, data):
        obj = self.customer(customer_id)

        if obj is None:
            return None

        update_data = (
            data if isinstance(data, dict)
            else data.model_dump(exclude_unset=True)
        )

        for key, value in update_data.items():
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

    def service_by_name(self, name):
        return (
            self.db.query(LaundryServiceModel)
            .filter(LaundryServiceModel.name == name)
            .first()
        )

    def orders_by_service(self, service_id):
        return (
            self.db.query(Order)
            .filter(Order.service_id == service_id)
            .all()
        )

    def add_service(self, data):
        obj = LaundryServiceModel(**data)
        return self._save(obj)

    def update_service(self, service_id, data):
        obj = self.service(service_id)

        if obj is None:
            return None

        update_data = (
            data if isinstance(data, dict)
            else data.model_dump(exclude_unset=True)
        )

        for key, value in update_data.items():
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

    def add_order(self, data):
        obj = Order(**data)
        return self._save(obj)

    def update_order(self, order_id, data):
        obj = self.order(order_id)

        if obj is None:
            return None

        update_data = (
            data if isinstance(data, dict)
            else data.model_dump(exclude_unset=True)
        )

        for key, value in update_data.items():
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
        return (
            self.db.query(Payment)
            .options(joinedload(Payment.order))
            .filter(Payment.id == payment_id)
            .first()
        )

    def payments_by_order(self, order_id):
        return (
            self.db.query(Payment)
            .filter(Payment.order_id == order_id)
            .order_by(Payment.id.desc())
            .all()
        )

    def add_payment(self, data):
        obj = Payment(**data)
        return self._save(obj)

    def update_payment(self, payment_id, data):
        obj = self.payment(payment_id)

        if obj is None:
            return None

        update_data = (
            data if isinstance(data, dict)
            else data.model_dump(
                exclude_unset=True,
                exclude_none=True
            )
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
        try:
            self.db.add(obj)
            self.db.commit()
            self.db.refresh(obj)
            return obj
        except Exception:
            self.db.rollback()
            raise

    def _commit(self):
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
