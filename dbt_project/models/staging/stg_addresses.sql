select
    address_id,
    customer_id,
    lower(trim(address_type)) as address_type,
    trim(address_line) as address_line,
    initcap(trim(city)) as city,
    initcap(trim(state)) as state,
    initcap(trim(country)) as country,
    nullif(trim(postal_code), '') as postal_code,
    is_default,
    created_at,
    updated_at
from {{ source('staging', 'addresses') }}
