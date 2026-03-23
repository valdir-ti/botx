celery -A app.worker.celery_config.celery worker --loglevel=info --logfile=app/worker/logs/celery.log &

python app/app.py

celery -A app.worker.celery_config.celery flower --port=8889 &

