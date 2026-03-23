.SILENT:
.DEFAULT_GOAL := help
COLOR_RESET   = \033[0m
COLOR_COMMAND = \033[36m
COLOR_YELLOW  = \033[33m
COLOR_RED     = \033[31m
SHELL         = bash

## Exemplo:
## make terraform-plan TF_VAR_env=qa

export ENABLE_DEBUG=false
export DEBUG_OUTPUT=false

## Project ID do GitLab ou nome unico do projeto
export TF_VAR_project_name=31477

## Time no Tsuru
export TF_VAR_team_owner=home

# Testa se o TF_VAR_env está definido
test-env-seted:
	if [ -z "${TF_VAR_env}" ] ; then 	\
		printf "${COLOR_RED}Favor definir TF_VAR_env\n${COLOR_RESET}" && false ; \
	fi

## init com env TF_VAR_env=qa
tf-init: test-env-seted
	./scripts/terraform-init-backend.sh ${TF_VAR_env} ${TF_VAR_team_owner} ${TF_VAR_project_name}

## Não precisamos ficar executando isso aqui toda hora, basta uma vez também...
## setup scripts terraform - basta executar uma vez!
update-scripts:
	@echo "Copie terraform-exec.sh e terraform-init-backend.sh do seu repositório interno ou mantenha os scripts versionados neste projeto."
	chmod +x scripts/terraform-*.sh

## Run generic tf command terraform-plan - terraform-apply precisa passar TF_VAR_env=(dev|qa|prod) - Ex.: make terraform-plan TF_VAR_env=gcp-dev
terraform-%: tf-init
	./scripts/terraform-exec.sh $*

## Terraform format
tf-fmt:
	terraform fmt -recursive

## Terraform format + check
tf-check:
	terraform fmt -recursive -check

## Tsuru Plugin Terraform Import
##
## Exemplo:
## make tf-import TF_VAR_env=gcp-dev
tf-import:
	tsuru terraform-import tsuru -var-path=${TF_VAR_env} -plan-file=plan_${TF_VAR_env}_${TF_VAR_project_name}.tfplan -debug=${ENABLE_DEBUG} -remove-state=false
	#tsuru terraform-import acl -var-path=${TF_VAR_env} -plan-file=plan_${TF_VAR_env}_${TF_VAR_project_name}.tfplan -debug=${ENABLE_DEBUG} -remove-state=false
	#tsuru terraform-import rpaas -var-path=${TF_VAR_env} -plan-file=plan_${TF_VAR_env}_${TF_VAR_project_name}.tfplan -debug=${ENABLE_DEBUG} -remove-state=false

## Sincroniza variáveis da app no Tsuru com o Google Secret Manager (plugin tsuru)
##
## Exemplo:
## make gcp-secret-manager-sync TF_VAR_app_name=nome-app TF_VAR_gcp_project_id=gcp-project-id
gcp-secret-manager-sync:
	tsuru gcp-secret-manager sync -target=gcp -app=${TF_VAR_app_name} -project-id=${TF_VAR_gcp_project_id} -private=true -auto-approve=false

## remove .terraform .terraform.lock.hcl *.tfplan errored.tfstate
tf-clean:
	# Cuidado para não remover o .terraform-version
	rm -rf .terraform .terraform.lock.hcl *.tfplan errored.tfstate

define REFERENCIAS

Referências:
 https://registry.terraform.io/providers/tsuru/tsuru/latest/docs
endef
export REFERENCIAS

## prints this help
help:
	printf "${COLOR_YELLOW}--------------------\nTerraform ${TF_VAR_project_name}\n--------------------\n${COLOR_RESET}"
	awk '/^[a-zA-Z\-_0-9\.%]+:/ { \
		helpMessage = match(lastLine, /^## (.*)/); \
		if (helpMessage) { \
			helpCommand = substr($$1, 0, index($$1, ":")); \
			helpMessage = substr(lastLine, RSTART + 3, RLENGTH); \
			printf "${COLOR_COMMAND}$$ make %s${COLOR_RESET} %s\n", helpCommand, helpMessage; \
		} \
	} \
	{ lastLine = $$0 }' $(MAKEFILE_LIST)
	echo "$$REFERENCIAS"
	printf "\n"
