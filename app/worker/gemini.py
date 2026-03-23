import os
import logging
import json
import time
import re
import google.generativeai as genai
from .prompt import get_analysis_promptToReadme, get_analysis_promptFileDifference
from vertexai import init

from vertexai.generative_models import GenerativeModel, SafetySetting

json_pattern = re.compile(r"{.*?}")

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

genai.configure(api_key=os.getenv("GOOGLE_API_KEY", ""))

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "")
LOCATION = os.getenv("VERTEX_LOCATION", "us-central1")

_credentials_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "credentials", "credentials.json"
)
if os.path.isfile(_credentials_path):
    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = _credentials_path

if PROJECT_ID:
    init(project=PROJECT_ID, location=LOCATION)
else:
    logger.warning(
        "GOOGLE_CLOUD_PROJECT não definido; defina Vertex (GOOGLE_CLOUD_PROJECT / VERTEX_LOCATION) "
        "ou use apenas GOOGLE_API_KEY para fluxos que não dependem do Vertex."
    )

MAX_RETRIES = 3
RETRY_DELAY = 5  # em segundos

def analyze_code(file_path, content, task_id, title, description, author, file_types):
    attempt = 0
    while attempt < MAX_RETRIES:
        try:
            prompt = get_analysis_promptFileDifference(file_path, content, title, description, author, file_types)
            
            model = GenerativeModel("gemini-1.5-flash-002")
            
            generation_config = {
                "max_output_tokens": 8192,
                "temperature": 0.1,
                "top_p": 0.9,
                "frequency_penalty": 0.1,
                "presence_penalty": 0.1
            }

            safety_settings = [
                SafetySetting(
                    category=SafetySetting.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=SafetySetting.HarmBlockThreshold.OFF
                ),
                SafetySetting(
                    category=SafetySetting.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=SafetySetting.HarmBlockThreshold.OFF
                ),
                SafetySetting(
                    category=SafetySetting.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    threshold=SafetySetting.HarmBlockThreshold.OFF
                ),
                SafetySetting(
                    category=SafetySetting.HarmCategory.HARM_CATEGORY_HARASSMENT,
                    threshold=SafetySetting.HarmBlockThreshold.OFF
                ),
            ]

            responses = model.generate_content(
                [prompt],
                generation_config=generation_config,
                safety_settings=safety_settings,
                stream=False,
            )
            logger.info("received responses...")
            response_text = ""
            for part in responses.candidates[0].content.parts:
                response_text += part.text
            return response_text
        
        except Exception as e:
            if "429" in str(e):
                logger.warning(f"Erro 429 detectado para {file_path}. Tentativa {attempt + 1} de {MAX_RETRIES}. Retentando em {RETRY_DELAY} segundos.")
                time.sleep(RETRY_DELAY)
                attempt += 1
                RETRY_DELAY *= 2  # Aumenta o tempo de espera exponencialmente
            else:
                logger.error(f"Erro ao analisar o código para {file_path}: {str(e)}")
                return None
    
    logger.error(f"Falha ao analisar o código para {file_path} após {MAX_RETRIES} tentativas.")
    return None

def send_files_to_geminiReadme(directory, task_id):
    """
    Função para enviar todos os arquivos de uma vez para o Gemini.
    """
    model = genai.GenerativeModel('gemini-pro')
    suggestions = {}

    success = True

    table_name = f"suggestions_{task_id.replace('-', '_')}"

    all_files_content = ""
    file_paths = []

    for root, dirs, files in os.walk(directory):
        if '.git' in root:
            continue

        for file in files:
            file_path = os.path.join(root, file)
            file_paths.append(file)
            logger.info(f"Adicionando conteúdo do arquivo: {file_path}")

            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                all_files_content += f"\n### Arquivo: {file}\n{content}\n"
            except Exception as e:
                logger.error(f"Erro ao ler o arquivo {file}: {str(e)}")
                success = False

    if success:
        try:
            prompt = get_analysis_promptToReadme(all_files_content)
            response = model.generate_content(prompt) 

          
            suggestions = response.text
            logger.info("Análise dos arquivos realizada com sucesso!")

            json_file_path = os.path.join(directory, f'suggestions_{task_id}.json')
            with open(json_file_path, 'w') as json_file:
                json.dump(suggestions, json_file, indent=4)
            logger.info(f"Sugestões salvas no arquivo JSON: {json_file_path}")

        except Exception as e:
            logger.error(f"Erro ao processar análise dos arquivos: {str(e)}")
            success = False
    else:
        logger.warning("Alguns arquivos não puderam ser processados.")

    return success, suggestions

