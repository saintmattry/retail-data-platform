import sys
import time

import pandas as pd
from sqlalchemy import text

import config
from db import get_source_engine, get_warehouse_engine
from logger import get_logger
from retry import with_retries

log = get_logger()

CHUNK_SIZE = 1000
STAGING = config.STAGING_SCHEMA
SOURCE_SCHEMA = config.SOURCE_SCHEMA

FULL_TABLES = ["categories", "products"]
INCREMENTAL_TABLES = {
    "customers": "customer_id",
    "addresses": "address_id",
    "orders": "order_id",
    "order_items": "order_item_id",
    "payments": "payment_id",
}


def check_connection(engine, name):
    with engine.connect() as conn:
        conn.execute(text("select 1"))
    log.info(f"{name} connection OK")


def setup_watermark_table(warehouse):
    with warehouse.begin() as conn:
        conn.execute(text(
            f"create table if not exists {STAGING}.etl_watermark ("
            "table_name text primary key, last_updated_at timestamptz)"
        ))


def get_watermark(warehouse, table):
    with warehouse.connect() as conn:
        return conn.execute(
            text(f"select last_updated_at from {STAGING}.etl_watermark where table_name = :t"),
            {"t": table},
        ).scalar()


def save_watermark(warehouse, table, value):
    with warehouse.begin() as conn:
        conn.execute(
            text(
                f"insert into {STAGING}.etl_watermark (table_name, last_updated_at) "
                "values (:t, :v) on conflict (table_name) "
                "do update set last_updated_at = excluded.last_updated_at"
            ),
            {"t": table, "v": value},
        )


def count_rows(warehouse, table):
    with warehouse.connect() as conn:
        return conn.execute(text(f"select count(*) from {STAGING}.{table}")).scalar()


def full_load(table, source, warehouse):
    """Replace the staging table with a fresh copy of the source table."""
    rows_read = 0
    first_chunk = True
    query = text(f"select * from {SOURCE_SCHEMA}.{table}")
    with source.connect() as conn:
        for chunk in pd.read_sql(query, conn, chunksize=CHUNK_SIZE):
            chunk.to_sql(
                table,
                warehouse,
                schema=STAGING,
                if_exists="replace" if first_chunk else "append",
                index=False,
            )
            first_chunk = False
            rows_read += len(chunk)
    return rows_read


def incremental_load(table, pk, source, warehouse):
    """Copy only new or changed rows (updated_at >= watermark)."""
    watermark = get_watermark(warehouse, table)

    if watermark is None:
        log.info(f"{table}: no watermark yet, doing the initial full load")
        rows_read = full_load(table, source, warehouse)
        with warehouse.connect() as conn:
            newest = conn.execute(
                text(f"select max(updated_at) from {STAGING}.{table}")
            ).scalar()
        if newest is not None:
            save_watermark(warehouse, table, newest)
        return "initial-full", rows_read

    rows_read = 0
    newest = watermark
    query = text(
        f"select * from {SOURCE_SCHEMA}.{table} "
        "where updated_at >= :wm order by updated_at"
    )
    with source.connect() as conn:
        for chunk in pd.read_sql(query, conn, params={"wm": watermark}, chunksize=CHUNK_SIZE):
            ids = [int(i) for i in chunk[pk]]
            # delete-then-insert in one transaction, so re-runs never duplicate rows
            with warehouse.begin() as wconn:
                wconn.execute(
                    text(f"delete from {STAGING}.{table} where {pk} = any(:ids)"),
                    {"ids": ids},
                )
                chunk.to_sql(table, wconn, schema=STAGING, if_exists="append", index=False)
            rows_read += len(chunk)
            chunk_newest = chunk["updated_at"].max().to_pydatetime()
            if chunk_newest > newest:
                newest = chunk_newest

    # the watermark moves only after every chunk succeeded
    save_watermark(warehouse, table, newest)
    return "incremental", rows_read


def main():
    run_started = time.time()
    total_read = 0
    exit_code = 0
    log.info("Run started")

    source = get_source_engine()
    warehouse = get_warehouse_engine()
    try:
        with_retries(check_connection, source, "source", label="source connection")
        with_retries(check_connection, warehouse, "warehouse", label="warehouse connection")
        setup_watermark_table(warehouse)

        for table in FULL_TABLES:
            started = time.time()
            try:
                rows_read = with_retries(full_load, table, source, warehouse, label=table)
            except Exception:
                log.error(f"{table}: FAILED")
                raise
            total_read += rows_read
            total = count_rows(warehouse, table)
            log.info(f"{table}: mode=full read={rows_read} staging_total={total} "
                     f"time={round(time.time() - started, 1)}s")

        for table, pk in INCREMENTAL_TABLES.items():
            started = time.time()
            try:
                mode, rows_read = with_retries(
                    incremental_load, table, pk, source, warehouse, label=table
                )
            except Exception:
                log.error(f"{table}: FAILED")
                raise
            total_read += rows_read
            total = count_rows(warehouse, table)
            log.info(f"{table}: mode={mode} read={rows_read} staging_total={total} "
                     f"time={round(time.time() - started, 1)}s")

        log.info(f"Run finished successfully: rows_read={total_read} "
                 f"time={round(time.time() - run_started, 1)}s")
    except Exception as error:
        reason = str(error).splitlines()[0] if str(error) else type(error).__name__
        log.error(f"Run FAILED after {round(time.time() - run_started, 1)}s: {reason}")
        exit_code = 1
    finally:
        source.dispose()
        warehouse.dispose()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()