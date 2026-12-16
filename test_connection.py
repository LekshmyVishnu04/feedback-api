
from sqlalchemy import create_engine, text

DATABASE_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/feedback"

try:
    engine = create_engine(DATABASE_URL)

    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database()")
        )

        print("Connection successful!")
        print("Database:", result.scalar())

except Exception as e:
    print("Connection failed!")
    print("Error:", e)
