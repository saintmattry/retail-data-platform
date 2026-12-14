import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

load_dotenv()

def make_engine(prefix):
    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv(f"{prefix}_DB_USER"),
        password=os.getenv(f"{prefix}_DB_PASSWORD"),
        host=os.getenv(f"{prefix}_DB_HOST"),
        port=int(os.getenv(f"{prefix}_DB_PORT")),
        database=os.getenv(f"{prefix}_DB_NAME"),
    )
    return create_engine(url)

source = make_engine("SOURCE")
with source.connect() as conn:
    print("Source OK. Customers:", conn.execute(text("select count(*) from shop.customers")).scalar())

warehouse = make_engine("WAREHOUSE")
with warehouse.connect() as conn:
    schemas = conn.execute(text("select schema_name from information_schema.schemata")).scalars().all()
    print("Warehouse OK. Schemas:", schemas)