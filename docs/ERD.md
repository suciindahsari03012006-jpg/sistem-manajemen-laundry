# Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : membuat
    LAUNDRY_SERVICES o|--o{ ORDERS : digunakan
    ORDERS ||--o{ PAYMENTS : memiliki

    CUSTOMERS {
        int id PK
        string name
        string phone
        string address
    }

    LAUNDRY_SERVICES {
        int id PK
        string name
        float price_per_kg
    }

    ORDERS {
        int id PK
        string order_code
        int customer_id FK
        int service_id FK
        float weight_kg
        string status
        float total_price
        datetime created_at
    }

    PAYMENTS {
        int id PK
        int order_id FK
        float amount
        string method
        string payment_status
        datetime paid_at
    }

    AUDIT_LOGS {
        int id PK
        string ip_address
        string endpoint
        int status_code
        string activity
        datetime created_at
    }
```

## Keterangan

1. **CUSTOMERS** menyimpan data pelanggan.
2. **LAUNDRY_SERVICES** menyimpan jenis layanan dan harga per kilogram.
3. **ORDERS** menyimpan transaksi pesanan pelanggan.
4. **PAYMENTS** menyimpan data pembayaran pesanan.
5. **AUDIT_LOGS** menyimpan riwayat aktivitas sistem.

Relasi pelanggan dengan pesanan adalah one-to-many. Satu pelanggan dapat memiliki banyak pesanan. Satu layanan dapat digunakan pada banyak pesanan, sedangkan layanan pada pesanan boleh belum dipilih. Satu pesanan dapat memiliki beberapa catatan pembayaran.