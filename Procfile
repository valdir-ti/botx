web: gunicorn -b 0.0.0.0:8888 --log-level info --chdir app app:app
worker-celery: celery -A worker.celery_config.celery worker --loglevel=DEBUG --pool=gevent --concurrency=500 --chdir app
flower: celery -A worker.celery_config.celery flower --port=8888 --pool=gevent --concurrency=500 --chdir app
