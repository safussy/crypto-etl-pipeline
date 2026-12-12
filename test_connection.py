
from database import get_connection


def test_connection():
    with get_connection() as conn:
        print("PostgreSQL connection successful!")

        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_user;"
            )

            database, user = cursor.fetchone()

            print("Database:", database)
            print("User:", user)


if __name__ == "__main__":
    test_connection()
