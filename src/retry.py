import time

from sqlalchemy.exc import DisconnectionError, OperationalError

from logger import get_logger

log = get_logger()

# Connection problems are worth retrying. Other errors (like a typo in SQL) are not.
RETRY_ERRORS = (OperationalError, DisconnectionError)


def with_retries(func, *args, attempts=3, wait_seconds=5, label="task", **kwargs):
    for attempt in range(1, attempts + 1):
        try:
            return func(*args, **kwargs)
        except RETRY_ERRORS as error:
            reason = str(error).splitlines()[0]
            if attempt == attempts:
                log.error(f"{label}: failed after {attempts} attempts - {reason}")
                raise
            log.warning(
                f"{label}: attempt {attempt}/{attempts} failed - {reason}. "
                f"Retrying in {wait_seconds}s"
            )
            time.sleep(wait_seconds)