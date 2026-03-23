import os
from celery import Celery
import logging

logging_format = "%(asctime)s: %(message)s"
logging.basicConfig(format=logging_format, level=logging.INFO, datefmt="%H:%M:%S")
logger = logging.getLogger(__name__)

_environment = os.getenv("ENVIRONMENT", "production").lower()

if _environment == "local":
    broker_url = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
    result_backend = os.getenv("CELERY_RESULT_BACKEND", broker_url)
    celery = Celery(
        "tasks",
        broker=broker_url,
        backend=result_backend,
    )
    celery.conf.update(
        {
            "broker_connection_retry_on_startup": True,
            "task_routes": {
                "worker.*": {"queue": "default"},
            },
        }
    )
    logger.info("Celery configurado para ambiente local (Redis direto).")

else:
    from redis.sentinel import Sentinel

    port = os.getenv("DBAAS_SENTINEL_PORT", "26379")
    if not port:
        raise ConnectionError("Connection failed. No port found")

    hosts = os.getenv("DBAAS_SENTINEL_HOSTS", "")
    if not hosts:
        raise ConnectionError(
            "DBAAS_SENTINEL_HOSTS não definido. Configure os hosts do Redis Sentinel "
            "ou use ENVIRONMENT=local com Redis em localhost."
        )

    password = os.getenv("DBAAS_SENTINEL_PASSWORD", "")

    service_name = os.getenv("DBAAS_SENTINEL_SERVICE_NAME", "")
    if not service_name:
        raise ConnectionError(
            "DBAAS_SENTINEL_SERVICE_NAME não definido (nome do master no Sentinel)."
        )

    Sentinel(
        [
            (host, int(port))
            for host in hosts.split(",")
        ]
    )

    broker_transport_options = {
        "master_name": service_name,
        "priority_steps": list(range(10)),
        "queue_order_strategy": "priority",
    }

    broker_url = "".join(
        f"sentinel://:{password}@{host}:{port}/0;" for host in hosts.split(",")
    )
    result_backend = "".join(
        f"sentinel://:{password}@{host}:{port}/0;" for host in hosts.split(",")
    )
    result_backend_transport_options = broker_transport_options

    celery = Celery(
        "tasks",
        broker=broker_url,
        backend=result_backend,
    )

    celery.conf.update(
        {
            "broker_transport_options": broker_transport_options,
            "result_backend_transport_options": result_backend_transport_options,
            "broker_connection_retry_on_startup": True,
            "task_routes": {
                "worker.*": {"queue": "default"},
            },
        }
    )

# Registra as tasks definidas em worker.py (celery já existe antes deste import).
from . import worker as _worker_tasks  # noqa: F401
