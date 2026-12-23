class LaundryDomainError(Exception):
    """Kesalahan aturan bisnis laundry."""

class CustomerNotFoundError(LaundryDomainError):
    pass

class InvalidOrderError(LaundryDomainError):
    pass
