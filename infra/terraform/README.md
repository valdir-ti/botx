# Terraform (Tsuru / GCP) — modelo de referência

Base para provisionar a aplicação no Tsuru no Google Cloud. **Ajuste** os módulos em `main.tf` e `rpaas.tf` para o repositório interno da sua organização (`gitlab.example.com` é apenas placeholder).

## Requisitos

* [Tsuru Client](https://tsuru.io/)
* [Terraform](https://www.terraform.io/) ou [tfenv](https://github.com/tfutils/tfenv)

## Variáveis de CI (exemplo)

* `TF_DIR` — diretório do `main.tf` (ex.: `infra/terraform`)
* `TF_LOG` — `INFO` ou `ERROR`
* `TF_VAR_project_name` — identificador do projeto
* `TF_VAR_team_owner` — time no Tsuru
* `TSURU_TARGET` / `TSURU_TOKEN` — conforme sua instalação

## Backend HTTP

O script `scripts/terraform-init-backend.sh` usa `TERRAFORM_BACKEND_SERVER` (padrão: `http://127.0.0.1:8080/terraform/state`). Defina a URL real do backend de estado antes do `terraform init`.

## Perguntas frequentes

* **Secret Manager / import:** use os plugins Tsuru da sua organização ou documentação oficial do [Tsuru](https://docs.tsuru.io/).
* **Versão do Terraform:** use `.terraform-version` na raiz do Terraform com [tfenv](https://github.com/tfutils/tfenv).
