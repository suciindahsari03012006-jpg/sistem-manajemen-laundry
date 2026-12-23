
from uuid import uuid4

from data_access.repository import LaundryRepository
from business_logic.exceptions import (
    CustomerNotFoundError,
    InvalidOrderError
)


class LaundryService:
    """
    Mengatur aturan bisnis pada sistem laundry.
    """

    def __init__(self, repository: LaundryRepository):
        self.repository = repository

    def get_customers(self):
        return self.repository.customers()

    def get_customer(self, customer_id):
        customer = self.repository.customer(customer_id)

        if customer is None:
            raise CustomerNotFoundError(
                "Pelanggan tidak ditemukan"
            )

        return customer

    def create_order(
        self,
        customer_id,
        service_id,
        weight_kg
    ):
        # Aturan bisnis 1: pelanggan harus terdaftar.
        customer = self.repository.customer(customer_id)

        if customer is None:
            raise CustomerNotFoundError(
                "Pelanggan tidak ditemukan"
            )

        # Aturan bisnis 2: berat cucian harus valid.
        if weight_kg <= 0 or weight_kg > 100:
            raise InvalidOrderError(
                "Berat cucian harus lebih dari 0 dan maksimal 100 kg"
            )

        # Aturan bisnis 3: layanan harus tersedia.
        service = self.repository.service(service_id)

        if service is None:
            raise InvalidOrderError(
                "Layanan laundry tidak ditemukan"
            )

        # Menghitung total harga pesanan.
        total_price = round(
            weight_kg * service.price_per_kg,
            2
        )

        # Membuat pesanan baru.
        return self.repository.add_order(
            order_code=str(uuid4()),
            customer_id=customer_id,
            service_id=service_id,
            weight_kg=weight_kg,
            status="diterima",
            total_price=total_price
        )
