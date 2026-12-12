
import logging
from pathlib import Path
from database import get_connection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).with_name(
    "schema_postgres.sql"
)


def initialize_database():
    try:
        schema = SCHEMA_PATH.read_text(
            encoding="utf-8"
        )

        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(schema)

        logger.info(
            "PostgreSQL database initialized successfully."
        )

    except Exception:
        logger.exception(
            "PostgreSQL initialization failed."
        )
        raise


if __name__ == "__main__":
    initialize_database()
