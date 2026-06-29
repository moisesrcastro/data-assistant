from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

class PostgresService:
    def __init__(self, connection_string):
        self.engine = create_engine(
            connection_string,
            pool_pre_ping=True
        )

    def get_schema(self):
        query = """
        SELECT
            table_name,
            column_name,
            data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name;
        """

        with self.engine.connect() as conn:
            result = conn.execute(text(query))
            return result.fetchall()

    def validate_query(self, query):
        try:
            with self.engine.connect() as conn:
                conn.execute(text(f"EXPLAIN {query}"))
            return True
        except Exception:
            return False

    def query(self, sql, params=None):
        try:
            with self.engine.connect() as conn:
                result = conn.execute(
                    text(sql),
                    params or {}
                )

                return [
                    dict(row._mapping)
                    for row in result
                ]

        except SQLAlchemyError as e:
            print(f"Erro: {e}")
            raise

    def close(self):
        self.engine.dispose()