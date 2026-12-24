
class LaundryDomainError(Exception):
    """Kesalahan pada aturan bisnis laundry."""


class CustomerNotFoundError(LaundryDomainError):
    """Pelanggan tidak ditemukan."""


class InvalidOrderError(LaundryDomainError):
    """Pesanan tidak valid."""


class OrderNotFoundError(LaundryDomainError):
    """Pesanan tidak ditemukan."""


class ServiceNotFoundError(LaundryDomainError):
    """Layanan laundry tidak ditemukan."""


class PaymentNotFoundError(LaundryDomainError):
    """Pembayaran tidak ditemukan."""


class DuplicateDataError(LaundryDomainError):
    """Data sudah terdaftar."""


class ResourceConflictError(LaundryDomainError):
    """Data masih digunakan sehingga tidak dapat dihapus."""


class PaymentError(LaundryDomainError):
    """Pembayaran tidak valid."""
