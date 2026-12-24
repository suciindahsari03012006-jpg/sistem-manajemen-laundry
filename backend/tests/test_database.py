import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError

from database import DATABASE_URL, Base
from models.entities import Customer, LaundryServiceModel, Order, Payment


# Koneksi khusus database pengujian
test_url = make_url(DATABASE_URL).set(
    database="laundry_test_db"
)

assert test_url.database == "laundry_test_db", (
    "Pengujian hanya boleh menggunakan laundry_test_db"
)

test_engine = create_engine(
    test_url,
    pool_pre_ping=True
)

# Aktifkan pemeriksaan foreign key untuk SQLite
if test_engine.dialect.name == "sqlite":
    @event.listens_for(test_engine, "connect")
    def enable_sqlite_foreign_keys(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

# Buat tabel otomatis khusus database pengujian
Base.metadata.create_all(bind=test_engine)

TestingSession = sessionmaker(
    bind=test_engine,
    autoflush=False,
    autocommit=False
)


@pytest.fixture
def db():
    session = TestingSession()

    try:
        yield session
    finally:
        session.rollback()
        session.close()


# 1. CREATE, READ, UPDATE, DELETE CUSTOMER
def test_customer_crud(db):
    customer = Customer(
        name="Pengujian Database",
        phone="081299991111",
        address="Alamat Pengujian"
    )

    try:
        # CREATE
        db.add(customer)
        db.commit()
        db.refresh(customer)

        customer_id = customer.id

        # READ
        saved = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        assert saved is not None
        assert saved.name == "Pengujian Database"

        # UPDATE
        saved.name = "Nama Setelah Diubah"
        db.commit()

        updated = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        assert updated.name == "Nama Setelah Diubah"

        # DELETE
        db.delete(updated)
        db.commit()

        deleted = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        assert deleted is None

    finally:
        db.rollback()
        existing = db.query(Customer).filter(
            Customer.phone == "081299991111"
        ).first()

        if existing:
            db.delete(existing)
            db.commit()


# 2. FOREIGN KEY CUSTOMER TIDAK VALID
def test_order_invalid_customer_foreign_key(db):
    order = Order(
        order_code="TEST-FK-CUSTOMER",
        customer_id=999999999,
        service_id=None,
        weight_kg=2,
        status="diterima",
        total_price=15000
    )

    db.add(order)

    with pytest.raises(IntegrityError):
        db.commit()

    db.rollback()


# 3. FOREIGN KEY SERVICE TIDAK VALID
def test_order_invalid_service_foreign_key(db):
    customer = Customer(
        name="Pengujian FK",
        phone="081299991112",
        address="Alamat Pengujian"
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    try:
        order = Order(
            order_code="TEST-FK-SERVICE",
            customer_id=customer.id,
            service_id=999999999,
            weight_kg=2,
            status="diterima",
            total_price=15000
        )

        db.add(order)

        with pytest.raises(IntegrityError):
            db.commit()

        db.rollback()

    finally:
        db.delete(customer)
        db.commit()


# 4. DATA TIDAK DITEMUKAN
def test_customer_not_found(db):
    result = db.query(Customer).filter(
        Customer.id == 999999999
    ).first()

    assert result is None


# 5. CRUD ORDER DAN PAYMENT
def test_order_and_payment_crud(db):
    customer = Customer(
        name="Pengujian Order",
        phone="081299991113",
        address="Alamat Pengujian"
    )

    service = LaundryServiceModel(
        name="Layanan Pengujian",
        price_per_kg=7500
    )

    db.add_all([customer, service])
    db.commit()
    db.refresh(customer)
    db.refresh(service)

    order = None

    try:
        # CREATE ORDER
        order = Order(
            order_code="TEST-ORDER-CRUD",
            customer_id=customer.id,
            service_id=service.id,
            weight_kg=2,
            status="diterima",
            total_price=15000
        )

        db.add(order)
        db.commit()
        db.refresh(order)

        # READ ORDER
        saved_order = db.query(Order).filter(
            Order.id == order.id
        ).first()

        assert saved_order is not None

        # UPDATE ORDER
        saved_order.status = "diproses"
        db.commit()

        assert saved_order.status == "diproses"

        # CREATE PAYMENT
        payment = Payment(
            order_id=order.id,
            amount=15000,
            method="tunai",
            payment_status="lunas"
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        # READ PAYMENT
        saved_payment = db.query(Payment).filter(
            Payment.id == payment.id
        ).first()

        assert saved_payment is not None
        assert saved_payment.amount == 15000

        # DELETE PAYMENT
        db.delete(saved_payment)
        db.commit()

        # DELETE ORDER
        db.delete(saved_order)
        db.commit()

        assert db.query(Order).filter(
            Order.id == order.id
        ).first() is None

    finally:
        db.rollback()

        existing_order = db.query(Order).filter(
            Order.order_code == "TEST-ORDER-CRUD"
        ).first()

        if existing_order:
            db.delete(existing_order)

        existing_customer = db.query(Customer).filter(
            Customer.phone == "081299991113"
        ).first()

        if existing_customer:
            db.delete(existing_customer)

        existing_service = db.query(LaundryServiceModel).filter(
            LaundryServiceModel.name == "Layanan Pengujian"
        ).first()

        if existing_service:
            db.delete(existing_service)

        db.commit()
