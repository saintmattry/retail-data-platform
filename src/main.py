import time

import pandas as pd
from sqlalchemy import text

import config
from db import get_source_engine, get_warehouse_engine
from logger import get_logger

log = get_logger()
CHUNK_SIZE = 1000


def full_load(table, source, warehouse):
    """Copy one table from the source into staging. Replaces the staging table."""
    started = time.time()
    rows_read = 0
    first_chunk = True
    query = text(f"select * from {config.SOURCE_SCHEMA}.{table}")

    with source.connect() as conn:
        for chunk in pd.read_sql(query, conn, chunksize=CHUNK_SIZE):
            chunk.to_sql(
                table,
                warehouse,
                schema=config.STAGING_SCHEMA,
                if_exists="replace" if first_chunk else "append",
                index=False,
            )
            first_chunk = False
            rows_read += len(chunk)

    with warehouse.connect() as conn:
        rows_loaded = conn.execute(
            text(f"select count(*) from {config.STAGING_SCHEMA}.{table}")
        ).scalar()

    seconds = round(time.time() - started, 1)
    log.info(f"{table}: read={rows_read} loaded={rows_loaded} time={seconds}s")
    return rows_read, rows_loaded


def main():
    log.info("Run started")
    source = get_source_engine()
    warehouse = get_warehouse_engine()
    try:
        for table in config.TABLES:
            try:
                read, loaded = full_load(table, source, warehouse)
                if read != loaded:
                    log.warning(f"{table}: row count mismatch")
            except Exception as error:
                log.error(f"{table}: FAILED - {error}")
                raise
        log.info("Run finished successfully")
    finally:
        source.dispose()
        warehouse.dispose()


if __name__ == "__main__":
    main()