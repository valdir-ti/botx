import os
import requests
import logging
import json

logger = logging.getLogger(__name__)


def _default_gitlab_api_url():
    base = os.getenv("GITLAB_URL", "https://gitlab.com").rstrip("/")
    return f"{base}/api/v4"


GITLAB_API_URL = os.getenv("GITLAB_API_URL") or _default_gitlab_api_url()


def post_comment_to_merge_request_api(project_id, merge_request_iid, comment, token):
    try:
        url = f"{GITLAB_API_URL}/projects/{project_id}/merge_requests/{merge_request_iid}/notes"

        headers = {
            "Private-Token": token,
            "Content-Type": "application/json",
        }
        data = {
            "body": comment,
        }
        logger.info(f"Conteúdo do comentário {data}")
        response = requests.post(url, headers=headers, json=data)

        if response.status_code == 201:
            logger.info(f"Comentário postado no merge request {merge_request_iid}")
        else:
            logger.error(f"Falha ao postar comentário: {response.status_code} - {response.text}")

    except Exception as e:
        logger.error(f"Erro ao tentar postar comentário: {str(e)}")


def get_merge_request_changes(project_id, merge_request_iid, token):
    try:
        url = f"{GITLAB_API_URL}/projects/{project_id}/merge_requests/{merge_request_iid}/changes"

        headers = {
            "Private-Token": token,
            "Content-Type": "application/json",
        }

        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            changes = response.json().get("changes", [])
            combined_diff = "".join(change.get("diff", "") for change in changes)
            logger.info(f"Alterações combinadas para o merge request {merge_request_iid}")
            return combined_diff
        else:
            logger.error(f"Falha ao obter alterações: {response.status_code} - {response.text}")
            return None

    except Exception as e:
        logger.error(f"Erro ao tentar obter alterações: {str(e)}")
        return None
