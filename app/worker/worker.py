import os
import logging
import re
from urllib.parse import urlparse, quote
from .gitlab import post_comment_to_merge_request_api, get_merge_request_changes
from .gemini import analyze_code, send_files_to_geminiReadme
from .celery_config import celery
from git import Repo

logger = logging.getLogger(__name__)


@celery.task(name='app.worker.worker.clone_repo')
def clone_repo(repo_url, dest_dir, branch_name):
    """
    Faz o clone do repositório Git privado usando o GitPython
    """
    try:
        parsed_url = urlparse(repo_url)
        access_token = os.getenv('GITLAB_ACCESS_TOKEN')
        password = ""
        encoded_password = quote(password)
        authenticated_url = f"https://botx-home:{encoded_password}@{parsed_url.netloc}{parsed_url.path}"
        if os.path.isdir(os.path.join(dest_dir, ".git")):
            logger.info(f"Atualizando repositório existente em {dest_dir}")
            repo = Repo(dest_dir)
            repo.remotes.origin.pull()
        else:
            logger.info(f"Clonando repositório para {dest_dir}")
            Repo.clone_from(authenticated_url, dest_dir, branch=branch_name)

        logger.info("Repositório clonado ou atualizado com sucesso")
        return True
    except Exception as e:
        logger.error(f"Erro ao clonar/atualizar o repositório: {str(e)}")
        raise e
        return False

@celery.task(name='app.worker.worker.analyze_repo_task')
def analyze_repo_task(repo_url, task_id, branch_name):
    """
    Task que faz a análise com base no clone do repositório recebido.
    """
    try:
        dest_dir = "/tmp/cloned_repo"
        logger.info(f"Iniciando clonagem do repositório: {repo_url}")
        clone_repo(repo_url, dest_dir, branch_name)

        if dest_dir:
            logger.info("Repositório clonado com sucesso. Iniciando análise.")
            success, suggestions = send_files_to_geminiReadme(dest_dir, task_id)

            if success:
                logger.info("Análise completa.")
                return {"suggestions": suggestions}
            else:
                logger.error("Erro na análise dos arquivos.")
                return {"error": "Erro na análise dos arquivos."}
        else:
            logger.error("Falha ao clonar o repositório.")
            return {"error": "Falha ao clonar o repositório."}
    except Exception as e:
        logger.error(f"Falha ao clonar o repositório: {str(e)}")
        raise e

@celery.task(name='app.worker.worker.process_gitlab_webhook')
def process_gitlab_webhook(data, task_id):
    """
        Task que recebe os eventos do gitlab enviados pela URL do webhhook.
    """
    try:
        token = os.getenv('GITLAB_ACCESS_TOKEN')
        project_id = data['project_id']
        author = re.search(r'<.*?>', data['author']).group(0) 
        merge_request_iid = data['merge_request_iid']
        title = data['title']
        description = data['description']
        changes = get_merge_request_changes(project_id, merge_request_iid, token)
        file_path = data['files']
        file_types = data['file_types']
        logger.info("enviandoo...")
        if not changes:
            logger.error("Nenhuma alteração encontrada no Merge Request.")
            return {"message": "Nenhuma alteração encontrada no Merge Request"}
        suggestions = {}
        new_content = changes
        if new_content:
            logger.info("code to sending to analyze.")
            file_suggestions = analyze_code(file_path, new_content, task_id, title, description, author, file_types )
            if file_suggestions:
                logger.info("post suggestions...")
                post_comment_to_merge_request_api(project_id, merge_request_iid, file_suggestions, token)
                return {"message": "Análise completa e sugestões enviadas para postagem."}
        else:
            return {"message": "Nenhuma sugestão gerada para as alterações."}
    except Exception as e:
        logger.error(f"Falha ao clonar o repositório: {str(e)}")
        raise e