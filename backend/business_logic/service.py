
from uuid import uuid4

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


class LaundryService:
    def __init__(self, repository):
        self.repository = repository

    # =========================
    # CUSTOMER
    # =========================

    def get_customers(self):
        return self.repository.customers()

    def get_customer(self, customer_id):
        customer = self.repository.customer(customer_id)

        if customer is None:
            raise CustomerNotFoundError("Pelanggan tidak ditemukan")

        return customer

    def create_customer(self, data):
        existing = self.repository.customer_by_phone(data.phone)

        if existing:
            raise DuplicateDataError("Nomor telepon sudah terdaftar")

        return self.repository.add_customer(data.model_dump())

    def update_customer(self, customer_id, data):
        self.get_customer(customer_id)

        existing = self.repository.customer_by_phone(data.phone)

        if existing and existing.id != customer_id:
            raise DuplicateDataError("Nomor telepon sudah terdaftar")

        return self.repository.update_customer(
            customer_id,
            data.model_dump()
        )

    def delete_customer(self, customer_id):
        self.get_customer(customer_id)

        orders = self.repository.orders_by_customer(customer_id)

        if orders:
            raise ResourceConflictError(
                "Pelanggan tidak dapat dihapus karena masih memiliki pesanan"
            )

        return self.repository.delete_customer(customer_id)

    # =========================
    # LAUNDRY SERVICE
    # =========================

    def get_services(self):
        return self.repository.services()

    def get_service(self, service_id):
        service = self.repository.service(service_id)

        if service is None:
            raise ServiceNotFoundError(
                "Layanan laundry tidak ditemukan"
            )

        return service

    def create_service(self, data):
        existing = self.repository.service_by_name(data.name)

        if existing:
            raise DuplicateDataError("Nama layanan sudah terdaftar")

        return self.repository.add_service(data.model_dump())

    def update_service(self, service_id, data):
        self.get_service(service_id)

        existing = self.repository.service_by_name(data.name)

        if existing and existing.id != service_id:
            raise DuplicateDataError("Nama layanan sudah terdaftar")

        return self.repository.update_service(
            service_id,
            data.model_dump()
        )

    def delete_service(self, service_id):
        self.get_service(service_id)

        orders = self.repository.orders_by_service(service_id)

        if orders:
            raise ResourceConflictError(
                "Layanan tidak dapat dihapus karena masih digunakan pesanan"
            )

        return self.repository.delete_service(service_id)

    # =========================
    # ORDERS
    # =========================

    def get_orders(self):
        return self.repository.orders()

    def get_order(self, order_id):
        order = self.repository.order(order_id)

        if order is None:
            raise OrderNotFoundError("Pesanan tidak ditemukan")

        return order

    def create_order(self, data):
        if self.repository.customer(data.customer_id) is None:
            raise CustomerNotFoundError("Pelanggan tidak ditemukan")

        service = self.repository.service(data.service_id)

        if service is None:
            raise ServiceNotFoundError("Layanan laundry tidak ditemukan")

        if data.weight_kg <= 0 or data.weight_kg > 100:
            raise InvalidOrderError(
                "Berat cucian harus lebih dari 0 dan maksimal 100 kg"
            )

        order_data = data.model_dump()
        order_data["order_code"] = str(uuid4())

        order_data["total_price"] = round(
            data.weight_kg * service.price_per_kg,
            2
        )

        return self.repository.add_order(order_data)

    def update_order(self, order_id, data):
        self.get_order(order_id)

        if self.repository.customer(data.customer_id) is None:
            raise CustomerNotFoundError("Pelanggan tidak ditemukan")

        service = self.repository.service(data.service_id)

        if service is None:
            raise ServiceNotFoundError("Layanan laundry tidak ditemukan")

        if data.weight_kg <= 0 or data.weight_kg > 100:
            raise InvalidOrderError(
                "Berat cucian harus lebih dari 0 dan maksimal 100 kg"
            )

        new_total = round(
            data.weight_kg * service.price_per_kg,
            2
        )

        payments = self.repository.payments_by_order(order_id)

        total_paid = sum(payment.amount for payment in payments)

        if payments and total_paid < new_total:
            raise ResourceConflictError(
                "Total pesanan baru melebihi jumlah pembayaran yang sudah tercatat"
            )

        order_data = data.model_dump()
        order_data["total_price"] = new_total

        return self.repository.update_order(order_id, order_data)

    def update_order_status(self, order_id, data):
        self.get_order(order_id)

        return self.repository.update_order(
            order_id,
            {"status": data.status}
        )

    def delete_order(self, order_id):
        self.get_order(order_id)

        return self.repository.delete_order(order_id)

    # =========================
    # PAYMENTS
    # =========================

    def get_payments(self):
        return self.repository.payments()

    def get_payment(self, payment_id):
        payment = self.repository.payment(payment_id)

        if payment is None:
            raise PaymentNotFoundError(
                "Pembayaran tidak ditemukan"
            )

        return payment

    def create_payment(self, order_id, data):
        order = self.get_order(order_id)

        if data.amount < order.total_price:
            raise PaymentError(
                "Jumlah pembayaran kurang dari total pesanan"
            )

        payment_data = data.model_dump()
        payment_data["order_id"] = order_id

        return self.repository.add_payment(payment_data)

    def update_payment(self, payment_id, data):
        payment = self.get_payment(payment_id)

        update_data = data.model_dump(exclude_unset=True)

        amount = update_data.get("amount", payment.amount)

        if amount < payment.order.total_price:
            raise PaymentError(
                "Jumlah pembayaran kurang dari total pesanan"
            )

        return self.repository.update_payment(
            payment_id,
            update_data
        )

    def delete_payment(self, payment_id):
        self.get_payment(payment_id)

        return self.repository.delete_payment(payment_id)
