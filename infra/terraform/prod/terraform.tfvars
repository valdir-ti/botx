## GENERAL

pool = "gcp-backstage-prod"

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