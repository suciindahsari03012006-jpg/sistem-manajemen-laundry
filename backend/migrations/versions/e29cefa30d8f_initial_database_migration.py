
"""initial database migration

Revision ID: e29cefa30d8f
Revises:
Create Date: 2026-12-23
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "e29cefa30d8f"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Membuat seluruh tabel database laundry."""

    # Tabel customers
    op.create_table(
        "customers",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("phone", sa.String(30), nullable=False),
        sa.Column("address", sa.String(255), nullable=False),
        sa.UniqueConstraint("phone", name="uq_customers_phone"),
        mysql_engine="InnoDB",
    )

    # Tabel laundry_services
    op.create_table(
        "laundry_services",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(80), nullable=False),
        sa.Column("price_per_kg", sa.Float(), nullable=False),
        sa.UniqueConstraint("name", name="uq_laundry_services_name"),
        mysql_engine="InnoDB",
    )

    # Tabel orders
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("order_code", sa.String(36), nullable=False),
        sa.Column("customer_id", sa.Integer(), nullable=False),
        sa.Column("service_id", sa.Integer(), nullable=True),
        sa.Column("weight_kg", sa.Float(), nullable=False),
        sa.Column("status", sa.String(30), nullable=False),
        sa.Column("total_price", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("order_code", name="uq_orders_order_code"),
        sa.ForeignKeyConstraint(
            ["customer_id"],
            ["customers.id"],
            name="fk_orders_customer",
        ),
        sa.ForeignKeyConstraint(
            ["service_id"],
            ["laundry_services.id"],
            name="fk_orders_service",
            onupdate="CASCADE",
        ),
        mysql_engine="InnoDB",
    )

    # Tabel payments
    op.create_table(
        "payments",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("amount", sa.Float(), nullable=False),
        sa.Column("method", sa.String(30), nullable=False),
        sa.Column("payment_status", sa.String(30), nullable=False),
        sa.Column("paid_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["order_id"],
            ["orders.id"],
            name="fk_payments_order",
        ),
        mysql_engine="InnoDB",
    )

    # Tabel audit_logs
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("ip_address", sa.String(45), nullable=False),
        sa.Column("endpoint", sa.String(255), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=False),
        sa.Column("activity", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        mysql_engine="InnoDB",
    )


def downgrade() -> None:
    """Menghapus tabel berdasarkan urutan relasinya."""

    op.drop_table("audit_logs")
    op.drop_table("payments")
    op.drop_table("orders")
    op.drop_table("laundry_services")
    op.drop_table("customers")
