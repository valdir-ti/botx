PYTHON_VERSION=3.9.2

setup:
	python -m pip install -r requirements.txt

start-api:
	cd app && ENVIRONMENT=local python app.py

start-celery:
	cd app && ENVIRONMENT=local celery -A worker.celery_config.celery worker --loglevel=info

start-flower:
	cd app && ENVIRONMENT=local celery -A worker.celery_config.celery flower --port=8889

start:
	python app/app.py

start-all:
	./start.sh

deploy-docker:
	docker build -f docker/Dockerfile -t botx:local .
