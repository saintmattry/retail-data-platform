select
    order_id,
    customer_id,
    shipping_address_id,
    order_date,
    lower(trim(status)) as order_status,
    total_amount,
    created_at,
    updated_at
from {{ source('staging', 'orders') }}