# worker/__init__.py — export mínimo; tasks são carregadas em celery_config.
from .celery_config import celery

__all__ = ["celery"]
