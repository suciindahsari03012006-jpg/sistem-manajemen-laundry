
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


# =========================================
# CUSTOMER
# =========================================

class CustomerIn(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    phone: str = Field(min_length=8, max_length=30)
    address: str = Field(default="", max_length=255)


class CustomerOut(CustomerIn):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =========================================
# LAUNDRY SERVICE
# =========================================

class ServiceIn(BaseModel):
    name: str = Field(min_length=3, max_length=80)
    price_per_kg: float = Field(gt=0)


class ServiceOut(ServiceIn):
    id: int

    model_config = ConfigDict(from_attributes=True)


# =========================================
# ORDER
# =========================================

class OrderIn(BaseModel):
    customer_id: int
    weight_kg: float = Field(gt=0, le=100)
    service_id: int


class OrderStatusIn(BaseModel):
    status: Literal[
        "diterima",
        "dicuci",
        "dikeringkan",
        "disetrika",
        "selesai",
        "diambil"
    ]


# =========================================
# PAYMENT
# =========================================

class PaymentIn(BaseModel):
    amount: float = Field(gt=0)
    method: Literal["tunai", "transfer", "ewallet"]


class PaymentUpdate(BaseModel):
    amount: float | None = Field(default=None, gt=0)
    method: Literal["tunai", "transfer", "ewallet"] | None = None


class PaymentOut(BaseModel):
    id: int
    order_id: int
    amount: float
    method: str
    payment_status: str

    model_config = ConfigDict(from_attributes=True)


# =========================================
# AI EVALUATOR
# =========================================

class GradingSummary(BaseModel):
    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(ge=0, le=1)
    notes: str
