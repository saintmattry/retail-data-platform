from sqlalchemy import create_engine
from sqlalchemy.engine import URL

import config


def _make_engine(settings):
    url = URL.create(
        "postgresql+psycopg2",
        username=settings["user"],
        password=settings["password"],
        host=settings["host"],
        port=settings["port"],
        database=settings["database"],
    )
    return create_engine(url)


def get_source_engine():
    return _make_engine(config.SOURCE)


def get_warehouse_engine():
    return _make_engine(config.WAREHOUSE)