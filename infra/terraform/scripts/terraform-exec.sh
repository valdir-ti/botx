#!/bin/bash
set -e
shopt -s nullglob

if [ "${DEBUG_OUTPUT}" = "true" ]; then
  set -x
fi

TF_COMMAND=$1

## Verifica se foram definidos todos valores
if [ -z $TF_COMMAND ]; then
  echo 'Comando nao enviado ao terraform'
  exit 1
elif [ -z $TF_VAR_env ]; then
  echo "Ambiente nao encontrado"
  exit 1
elif [ -z $TF_VAR_team_owner ]; then
  echo "Time no Tsuru dono do projeto nao encontrado"
  exit 1
elif [ -z $TF_VAR_project_name ]; then
  echo "Nome projeto nao encontrado"
  exit 1
fi

if [ -z $TF_VARS_PATH ]; then
  export TF_VARS_PATH=$(pwd)/${TF_VAR_env}
fi

echo "TERRAFORM_COMMAND: ${TF_COMMAND}"
echo "TERRAFORM_TF_VARS_PATH: ${TF_VARS_PATH}"
echo
echo "PROJECT_ENV: ${TF_VAR_env}"
echo "PROJECT_TSURU_TEAM_OWNER: ${TF_VAR_team_owner}"
echo "PROJECT_NAME: ${TF_VAR_project_name}"
echo

## GET TF VARS FILES
TF_VARS=""
TF_VARS_FILES=($(ls ${TF_VARS_PATH}/*.{tfvars,tfvars.json}))

for var_file in "${TF_VARS_FILES[@]}"; do
  TF_VARS+="-var-file=${var_file} "
done

## Pega o diretorio acima
SOURCE="${BASH_SOURCE[0]}"
while [ -h "$SOURCE" ]; do SOURCE="$(readlink "$SOURCE")"; done
DIR="$(pwd)"

## Altera para o diretorio do terraform
cd "${DIR}"

if [ -z $TF_PLAN_FILE ]; then
  export TF_PLAN_FILE=plan_${TF_VAR_env}_${TF_VAR_project_name}.tfplan
fi

export TF_CLI_ARGS_plan="-out ${TF_PLAN_FILE} ${TF_VARS} -detailed-exitcode"
export TF_CLI_ARGS_apply="${TF_PLAN_FILE}"
export TF_CLI_ARGS_destroy=${TF_PLAN_FILE}
export TF_CLI_ARGS_fmt="-recursive"
set +e
terraform ${TF_COMMAND}

### Para Diff detalhado pode descomentar o trecho abaixo

# err=$?

# echo "----------"
# CHANGES=$(terraform show -json $TF_PLAN_FILE | jq '.resource_changes[].change')
# if command -v colordiff &> /dev/null; then
#   colordiff -u <(echo "$CHANGES" | jq '.before' | sed 's/\\n/\n/g') <(echo "$CHANGES" | jq '.after' | sed 's/\\n/\n/g')
# elif command -v diff &> /dev/null; then
#   diff -u --color=always <(echo "$CHANGES" | jq '.before' | sed 's/\\n/\n/g') <(echo "$CHANGES" | jq '.after' | sed 's/\\n/\n/g')
# else
#   echo "diff/colordiff not found"
# fi
# echo "----------"

# echo "terraform ${TF_COMMAND} - \$? = $err"
# if [ $err -eq 2 ] || [ $err -eq 0 ]; then
#   exit 0
# else
#   exit $err
# fi
