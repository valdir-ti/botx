import requests
import json

base_url = 'http://localhost:8888'

# Debug request
# Mock de variáveis de ambiente
mock_environment = {
    "job_token": "",
    "project_id": 32915,
    "author": "jean.sebold",
    "merge_request_id": 3,
    "title": "mocked-merge-request-title",
    "description": "mocked-merge-request-description",
    "file_path": "mocked/file/path",
    "changes": "@@ -7,6 +7,7 @@ const isomorphicList = document.querySelectorAll(\".dev-area\")\n \n isomorphicList.forEach((isomorphicElement) => {\n   try {\n+    console.log(\"teste teste\")\n     const props = JSON.parse(isomorphicElement.dataset.props)\n     ReactDOM.hydrate(<Component {...props} />, isomorphicElement)\n   } catch (err) {\n"
        }

# Função para simular o comando `git diff`
def get_git_diff():
    return mock_environment["changes"]

# Exemplo de uso
def mock_ci_params():
    return {
        "event": "merge_request_opened",
        "job_token": mock_environment["job_token"],
        "project_id": mock_environment["project_id"],
        "author": mock_environment["author"],
        "merge_request_id": mock_environment["merge_request_id"],
        "title": mock_environment["title"],
        "description": mock_environment["description"],
        "file_path": mock_environment["file_path"],
        "changes": get_git_diff()
    }

# Analyze request
print("\nSending analyze request...")
analyze_url = f'{base_url}/gitlab-webhook'
data =  mock_ci_params()

try:
    response = requests.post(analyze_url, json=data)
    response.raise_for_status()
    print(f"Analyze Status Code: {response.status_code}")
    print("Analyze Response:")
    print(json.dumps(response.json(), indent=2))
except requests.exceptions.RequestException as e:
    print(f"Error occurred: {str(e)}")
    if hasattr(e, 'response'):
        print(f"Status code: {e.response.status_code}")
        print(f"Response content: {e.response.text}")

    print("\nChecking Docker logs...")
