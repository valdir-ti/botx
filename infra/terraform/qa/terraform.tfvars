## GENERAL

pool = "gcp-backstage2-dev"

// Tags para a app e para os servicos
tags = [
  "gcp",
  "terraform",
  "product=botx",
]

// Times que terao acesso a app e os servicos
teams = [
  "devops",
  "home"
]

restart_on_update = true

## Google Secret Manager

// Project ID do Google Cloud
gcp_project_id = "your-gcp-project-id-dev"

// Busca variaveis gcp secret manager
enable_gcp_private_envs = false
enable_gcp_public_envs  = false

# Provider Tsuru Option (OPTIONAL)
full_management_of_user_environment_variables = false