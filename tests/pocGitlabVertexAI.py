import logging 
import requests
import google.generativeai as genai
from gitlab import Gitlab
import os
from vertexai import init
from vertexai.generative_models import GenerativeModel, SafetySetting

logger = logging.getLogger(__name__)

os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = "./credentials/credentials.json"

GITLAB_API_URL = os.getenv("GITLAB_API_URL", "https://gitlab.com/api/v4")
GITLAB_API_TOKEN = os.getenv("GITLAB_ACCESS_TOKEN", "")
logging.basicConfig(level=logging.INFO)

PROJECT_ID_gitlab = int(os.getenv("GITLAB_PROJECT_ID", "0"))
MERGE_REQUEST_IID = int(os.getenv("GITLAB_MERGE_REQUEST_IID", "0"))

PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT", "")
LOCATION = os.getenv("VERTEX_LOCATION", "us-central1")

if PROJECT_ID:
    init(project=PROJECT_ID, location=LOCATION)

def post_comment_to_merge_request_api(project_id, merge_request_iid, comment, token):
    try:
        
        url = f"{GITLAB_API_URL}/projects/{project_id}/merge_requests/{merge_request_iid}/notes"
        
        headers = {
            'Private-Token': token,
            'Content-Type': 'application/json'
        }
        
        data = {
            'body': comment
        }
        
        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code == 201:
            logger.info(f"Comentário postado no merge request {merge_request_iid}")
        else:
            logger.error(f"Falha ao postar comentário: {response.status_code} - {response.text}")
    
    except Exception as e:
        logger.error(f"Erro ao tentar postar comentário: {str(e)}")


def analyze_code(file_path, content, task_id, temperature=0.1, max_tokens=1250, top_p=0.9, frequency_penalty=0.1, presence_penalty=0.1):
    try:
        prompt = get_analysis_promptFileDifference(file_path, content, "MR teste", "MR teste")
        
        model = GenerativeModel("gemini-1.5-flash-002")
        
        generation_config = {
            "max_output_tokens": max_tokens, 
            "temperature": temperature,
            "top_p": top_p,
            "frequency_penalty": frequency_penalty,
            "presence_penalty": presence_penalty,
            "top_k": 40,
            "stop_sequences": [],   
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

        logger.info(f"Gerando sugestões para {file_path}...")
        responses = model.generate_content(
            [prompt], 
            generation_config=generation_config,
            safety_settings=safety_settings,
            stream=True,
        )

        suggestions = ""
        for response in responses:
            suggestions += response.text 

        logger.info(f"Sugestões de melhoria para {file_path}: {suggestions}")
        return suggestions

    except Exception as e:
        logger.error(f"Erro ao analisar o código para {file_path}: {str(e)}")
        return None

def get_analysis_promptFileDifference(file_path, content, title, description): 
    return f"""Seu nome é BotX e sua função é analisar o merge request enviado pelo desenvolvedor, sugerir melhorias de código, segurança, legibilidade, performance e compatibilidade, sem desviar dos requisitos básicos que é garantir um código limpo.
    
    Você deverá analisar a compatibilidade do código com o ESLint e garantir que nenhuma especificação foi quebrada.
    Regras de ESLint que ele deverá respeitar:
    
    "rules": {{
    "quotes": [2, "double"],
    "react/function-component-definition": [
      2,
      {{
        "namedComponents": "arrow-function",
        "unnamedComponents": "arrow-function"
      }}
    ],
    "react-hooks/rules-of-hooks": "error",
    "react-hooks/exhaustive-deps": "warn",
    "react/prop-types": "off",
    "react/react-in-jsx-scope": "off",
    "@typescript-eslint/explicit-module-boundary-types": "off",
    "prettier/prettier": "error"
    }}
    
    Regras de refatoração que deverão ser seguidas:
    1) Todo type deverá começar com T<nome do tipo> / Exemplo: DataProps -> TDataProps
    2) Toda interface deverá ser I<nome da classe> / Exemplo: DataStorage -> IDataStorage
    3) Evite tratamento de regra de negócio dentro do model, para isso existe a camada de serviços
    4) Nunca deixe um console.log no código, use sempre a função Log() do utils, que verifica se a flag de debug está habilitada e se está em um ambiente de desenvolvimento ou QA
    5) A pasta de configurações deverá ter o arquivo nomeado como index.ts para evitar reescrever o nome no import / Exemplo: import {{ Config }} from "@/config"
    6) Use sempre o @ para especificar o diretório raiz, evitando problemas com caminhos relativos (não use ../)
    7) Crie um index.ts nos diretórios que importa como default e exporta como objeto, assim os imports serão padronizados e compactos
    8) O modelo é orientado a objetos (exceto a pasta utils), crie classes e abstraia sempre que possível, usando polimorfismo quando necessário
    9) Nomeie classes de acordo com sua função / Exemplo: click.ts -> ClickProvider, horizon.ts -> HorizonService
    10) Não deixe nenhum código que não seja export, import ou constantes no index.ts
    11) Classes -> exporte como default; funções utils -> exporte como const
    12) Evite usar var e let; prefira const. Se a variável precisar ser mutável, trabalhe com estados para evitar efeitos colaterais indesejados (Imutabilidade)

    Com isso, analise o código abaixo e forneça sugestões de melhorias:
    File: {file_path}

    Título: {title}
    Descrição: {description}

    Diferenças no código (diff):
    {content}

    E resposta deve ser no seguinte formato:
    Olá `@username`

    [SUMMARY]: <Sumário do código>
    [REVIEW]: <Sugestões de melhorias>
"""


def get_analysis_prompt(file_path, content):
    return f"Analyze the following code and provide suggestions for improvement:\n\nFile: {file_path}\n\n{content}"


def get_merge_request_changes(PROJECT_ID_gitlab, merge_request_iid):
    """
    Faz uma chamada para a API do GitLab para buscar os arquivos alterados no Merge Request.
    """
    url = f"{GITLAB_API_URL}/projects/{PROJECT_ID_gitlab}/merge_requests/{merge_request_iid}/changes"
    headers = {
        'Private-Token': GITLAB_API_TOKEN
    }

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status() 
        changes = response.json().get('changes', [])
        logger.info(f"Changes found: {changes}")
        return changes
    except requests.exceptions.RequestException as e:
        logger.error(f"Erro ao buscar alterações do GitLab: {e}")
        return None


def test_get_merge_request_changes():
    """
    Testa a função get_merge_request_changes.
    """

    mock_environment = {
    "job_token": "",
    "project_id": PROJECT_ID_gitlab or 1,
    "author": "jean.sebold",
    "merge_request_id": 3,
    "title": "mocked-merge-request-title",
    "description": "mocked-merge-request-description",
    "file_path": "mocked/file/path",
    "diff": "@@ -7,6 +7,7 @@ const isomorphicList = document.querySelectorAll(\".dev-area\")\n \n isomorphicList.forEach((isomorphicElement) => {\n   try {\n+    console.log(\"teste teste\")\n     const props = JSON.parse(isomorphicElement.dataset.props)\n     ReactDOM.hydrate(<Component {...props} />, isomorphicElement)\n   } catch (err) {\n"
        }
    changes = mock_environment
    print(f"- {changes}")
    if changes is not None:
        print("Alterações no MR:")
        for change in changes:
            print(f"- {change['file_path']}") 
            if isinstance(change, dict):
                file_path = change.get('file_path')
                new_content = change.get('diff', '')

                if new_content:
                    file_suggestions = analyze_code(file_path, new_content, 22)
                    if file_suggestions:
                        print(f"- {file_suggestions}")
                        post_comment_to_merge_request_api(PROJECT_ID_gitlab, MERGE_REQUEST_IID, file_suggestions, GITLAB_API_TOKEN)
            else:
                logger.warning(f"Expected a dict but got {type(change)}: {file_change}")
    else:
        print("Não foi possível buscar as alterações do MR.")

if __name__ == '__main__':
    genai.configure(api_key=os.getenv("GOOGLE_API_KEY", ""))
    test_get_merge_request_changes()