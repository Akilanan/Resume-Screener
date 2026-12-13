import json
import logging

import pika

from app.core.config import settings

logger = logging.getLogger(__name__)


def publish_resume_job(message: dict) -> None:
    """Publish a persistent resume-processing job using the worker's queue topology."""
    connection = None
    try:
        connection = pika.BlockingConnection(
            pika.ConnectionParameters(
                host=settings.RABBITMQ_HOST,
                credentials=pika.PlainCredentials(
                    settings.RABBITMQ_USER,
                    settings.RABBITMQ_PASSWORD,
                ),
                connection_attempts=3,
                retry_delay=2,
                heartbeat=60,
            )
        )
        channel = connection.channel()

        # Declare the dead-letter topology consistently with worker/worker.py.
        channel.exchange_declare(
            exchange="resume_dlx",
            exchange_type="direct",
            durable=True,
        )
        channel.queue_declare(
            queue="resume_dlq",
            durable=True,
            arguments={"x-message-ttl": 86400000},
        )
        channel.queue_bind(
            queue="resume_dlq",
            exchange="resume_dlx",
            routing_key="failed",
        )
        channel.queue_declare(
            queue="resume_queue",
            durable=True,
            arguments={
                "x-dead-letter-exchange": "resume_dlx",
                "x-dead-letter-routing-key": "failed",
            },
        )

        channel.basic_publish(
            exchange="",
            routing_key="resume_queue",
            body=json.dumps(message),
            properties=pika.BasicProperties(delivery_mode=2),
        )
        logger.info("Published resume job: %s", message.get("resume_id", "unknown"))
    except Exception:
        logger.exception("Failed to publish resume job")
        raise
    finally:
        if connection is not None and connection.is_open:
            connection.close()
