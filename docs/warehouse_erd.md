# Warehouse ERD (star schema)

**Grain of fact_order_items:** one row per product line on an order.

```mermaid
erDiagram
    dim_customer ||--o{ fact_order_items : customer_key
    dim_product  ||--o{ fact_order_items : product_key
    dim_date     ||--o{ fact_order_items : order_date_key
    dim_customer ||--o{ fact_payments    : customer_key
    dim_date     ||--o{ fact_payments    : payment_date_key

    fact_order_items {
        bigint order_item_id PK
        bigint order_id
        bigint customer_key FK
        bigint product_key FK
        int order_date_key FK
        text order_status
        int quantity
        numeric unit_price
        numeric discount_pct
        numeric gross_amount
        numeric discount_amount
        numeric net_revenue
    }
    fact_payments {
        bigint payment_id PK
        bigint order_id
        bigint customer_key FK
        int payment_date_key FK
        text payment_method
        text payment_status
        numeric amount
    }
    dim_customer {
        bigint customer_key PK
        bigint customer_id
        text full_name
        text email
        date signup_date
        boolean is_active
        text city
        text state
        text country
        text region
    }
    dim_product {
        bigint product_key PK
        bigint product_id
        text sku
        text product_name
        text category_name
        numeric unit_price
        numeric cost_price
        boolean is_active
    }
    dim_date {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        text month_name
        text day_of_week
        boolean is_weekend
    }
```