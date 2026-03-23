#!/usr/bin/env bash
set -e
export ENVIRONMENT="${ENVIRONMENT:-local}"
mkdir -p app/worker/logs
cd app
celery -A worker.celery_config.celery worker --loglevel=info --logfile=worker/logs/celery.log &
python app.py &
celery -A worker.celery_config.celery flower --port=8889 &
wait
