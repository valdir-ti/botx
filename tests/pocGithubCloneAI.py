import json
import os
import requests

base_url = os.getenv("BOTX_BASE_URL", "http://localhost:8888")


print("\nSending analyze request...")
analyze_url = f'{base_url}/generateReadme'
data = {
    'repo_url': os.getenv('BOTX_TEST_REPO_URL', 'https://gitlab.com/gitlab-org/gitlab.git'),
    'branch_name': os.getenv('BOTX_TEST_BRANCH', 'master'),
}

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
