from app.monitoring.database import get_connection
from app.monitoring.usage_schema import UsageRecord


def log_usage(record: UsageRecord):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO usage_records (
                request_id,
                provider,
                model,
                input_tokens,
                output_tokens,
                total_tokens,
                estimated_cost,
                latency_seconds,
                status,
                error_message,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.request_id,
            record.provider,
            record.model,
            record.input_tokens,
            record.output_tokens,
            record.total_tokens,
            record.estimated_cost,
            record.latency_seconds,
            record.status,
            record.error_message,
            record.created_at.isoformat()
        ))

        connection.commit()

    finally:
        connection.close()

    return {
        "status": "success",
        "message": "Usage record saved successfully"
    }
