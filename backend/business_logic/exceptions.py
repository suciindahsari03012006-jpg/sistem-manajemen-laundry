
class LaundryDomainError(Exception):
    """Kesalahan aturan bisnis laundry."""


class CustomerNotFoundError(LaundryDomainError):
    """Pelanggan tidak ditemukan."""


class InvalidOrderError(LaundryDomainError):
    """Pesanan tidak valid."""
