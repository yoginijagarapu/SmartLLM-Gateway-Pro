import os
import sqlite3
from pathlib import Path


# Use a configurable database path.
DEFAULT_DATABASE_PATH = (
    Path(__file__).resolve().parents[2] / "usage.db"
)

DATABASE_PATH = Path(
    os.getenv("DATABASE_PATH", str(DEFAULT_DATABASE_PATH))
)

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usage_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                total_tokens INTEGER NOT NULL,
                estimated_cost REAL NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        # Add advanced monitoring columns if they do not exist.
        existing_columns = {
            row["name"]
            for row in cursor.execute(
                "PRAGMA table_info(usage_records)"
            ).fetchall()
        }

        if "latency_seconds" not in existing_columns:
            cursor.execute(
                "ALTER TABLE usage_records ADD COLUMN latency_seconds REAL DEFAULT 0"
            )

        if "status" not in existing_columns:
            cursor.execute(
                "ALTER TABLE usage_records ADD COLUMN status TEXT DEFAULT 'success'"
            )

        if "error_message" not in existing_columns:
            cursor.execute(
                "ALTER TABLE usage_records ADD COLUMN error_message TEXT"
            )

        connection.commit()

    finally:
        connection.close()


def get_usage_records(limit: int = 100):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM usage_records
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )

        rows = cursor.fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()


def get_usage_statistics():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_requests,
                COALESCE(SUM(input_tokens), 0) AS total_input_tokens,
                COALESCE(SUM(output_tokens), 0) AS total_output_tokens,
                COALESCE(SUM(total_tokens), 0) AS total_tokens,
                COALESCE(SUM(estimated_cost), 0) AS total_estimated_cost
            FROM usage_records
        """)

        overall_stats = dict(cursor.fetchone())

        cursor.execute("""
            SELECT
                provider,
                COUNT(*) AS total_requests,
                SUM(input_tokens) AS input_tokens,
                SUM(output_tokens) AS output_tokens,
                SUM(total_tokens) AS total_tokens,
                SUM(estimated_cost) AS estimated_cost
            FROM usage_records
            GROUP BY provider
        """)

        provider_stats = [
            dict(row) for row in cursor.fetchall()
        ]

        return {
            "overall": overall_stats,
            "by_provider": provider_stats
        }

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()

    print("Usage database initialized successfully!")
    print(f"Database location: {DATABASE_PATH}")
    

def get_provider_performance():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                provider,
                COUNT(*) AS total_requests,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)
                    AS successful_requests,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END)
                    AS failed_requests,
                ROUND(AVG(latency_seconds), 4)
                    AS average_latency_seconds,
                COALESCE(SUM(estimated_cost), 0)
                    AS total_estimated_cost
            FROM usage_records
            GROUP BY provider
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
    
def get_usage_trends():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                substr(created_at, 1, 10) AS date,
                COUNT(*) AS total_requests,
                SUM(total_tokens) AS total_tokens,
                ROUND(COALESCE(SUM(estimated_cost), 0), 10)
                    AS estimated_cost
            FROM usage_records
            GROUP BY substr(created_at, 1, 10)
            ORDER BY date ASC
        """)

        return [dict(row) for row in cursor.fetchall()]

    finally:
        connection.close()
 
def get_failure_statistics():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) AS total_requests,
                SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END)
                    AS successful_requests,
                SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END)
                    AS failed_requests
            FROM usage_records
        """)

        row = cursor.fetchone()

        return dict(row)

    finally:
        connection.close() 
        

def get_provider_routing_metrics():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                provider,

                COUNT(*) AS total_requests,

                SUM(
                    CASE WHEN status = 'success'
                    THEN 1 ELSE 0 END
                ) AS successful_requests,

                SUM(
                    CASE WHEN status = 'failed'
                    THEN 1 ELSE 0 END
                ) AS failed_requests,

                ROUND(
                    AVG(
                        CASE WHEN status = 'success'
                        THEN latency_seconds END
                    ),
                    4
                ) AS average_latency_seconds,

                ROUND(
                    AVG(
                        CASE WHEN status = 'success'
                        THEN estimated_cost END
                    ),
                    10
                ) AS average_estimated_cost

            FROM usage_records

            GROUP BY provider
        """)

        results = [dict(row) for row in cursor.fetchall()]

        for provider in results:
            total = provider["total_requests"]

            successful = provider["successful_requests"]

            provider["success_rate"] = (
                round((successful / total) * 100, 2)
                if total > 0 else 0
            )

        return results

    finally:
        connection.close()
