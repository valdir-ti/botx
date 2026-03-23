import os
import logging
import uuid
import gitlab
from flask import Flask, request, jsonify, send_from_directory
from dotenv import load_dotenv
from worker.gemini import analyze_code
from worker.worker import analyze_repo_task, process_gitlab_webhook
from worker.celery_config import celery
from urllib.parse import urlparse
from raven.contrib.flask import Sentry
from celery.result import AsyncResult

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static')

load_dotenv()

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/gitlab-webhook', methods=['POST'])
def gitlab_webhook():
    data = request.json
    logger.info(f"Received webhook data: {data}")
    
    event = data.get('event')
    
    task_id = str(uuid.uuid4())
    
    if event != "merge_request_event":
        logger.info("Not a merge request event.")
        return jsonify({"message": "Not a merge request event"}), 400

    logger.info("Processing merge request event.")
    
    process_gitlab_webhook.delay(data, task_id)
    
    return jsonify({"message": "Webhook received and processing started."}), 200

@app.route('/generateReadme', methods=['POST'])
def analyze_repo():
    data = request.json
    repo_url = data.get('repo_url')
    branch_name = data.get('branch_name')

    if not repo_url:
        return jsonify({"error": "A URL do repositório é obrigatória"}), 400

    task_id = str(uuid.uuid4())
    task = analyze_repo_task.apply_async(args=[repo_url, task_id, branch_name])
    return jsonify({"message": "Análise iniciada.", "task_id": task.id}), 200

@app.route('/analyze/status/<task_id>', methods=['GET'])
def analyze_status(task_id):
    task_result = AsyncResult(task_id, app=celery)

    if task_result.state == 'PENDING':
        response = {"status": "pending", "message": "A análise ainda está em andamento."}
    elif task_result.state == 'SUCCESS':
        response = {"status": "success", "suggestions": task_result.result.get('suggestions')}
    elif task_result.state == 'FAILURE':
        response = {"status": "error", "message": str(task_result.result)}
    else:
        response = {"status": task_result.state, "message": "Status desconhecido."}

    return jsonify(response), 200

@app.route('/healthcheck', methods=['GET'])
def healthcheck():
    return jsonify({"status": "WORKING"}), 200

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=8888)