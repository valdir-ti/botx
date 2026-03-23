#!/bin/bash
set -e

if [ "${DEBUG_OUTPUT}" = "true" ]; then
  set -x
fi

function fileAge {
  local fileMod
  if [ ! -f $1 ]
  then
    echo $(( $TOKEN_EXPIRY + 1))
    return $?
  fi

  if [[ $(uname) == "Darwin" ]]; then
    if fileMod=$(stat -f %m -- "$1"); then
      echo $(($(date +%s) - $fileMod))
    else
      return $?
    fi
  else
    if fileMod=$(stat -c %Y -- "$1"); then
      echo $(($(date +%s) - $fileMod))
    else
      return $?
    fi
  fi
}

TERRAFORM_BACKEND_SERVER="${TERRAFORM_BACKEND_SERVER:-http://127.0.0.1:8080/terraform/state}"

TOKEN_EXPIRY=900 #segundos
TSURU_TOKEN_FILE="${HOME}/.tsuru/token"
TERRAFORM_STATE_FILE="./.terraform/terraform.tfstate"

PROJECT_ENV=${TF_VAR_env}
PROJECT_TSURU_TEAM_OWNER=${TF_VAR_team_owner}
PROJECT_NAME=${TF_VAR_project_name}

TERRAFORM_HTTP_RETRY_WAIT_MIN=5

if [ -z $PROJECT_ENV ]; then
  echo "Ambiente nao encontrado"
  exit 1
fi

echo
echo "PROJECT_ENV: ${PROJECT_ENV}"

if [[ "$TF_USERNAME" == "gitlab-ci-token" ]]; then
  TF_PASSWORD="${CI_JOB_TOKEN}"
  echo "PROJECT_ID: ${CI_PROJECT_ID}"

  ## Define backend server para o terraform
  TERRAFORM_BACKEND_ADDRESS="${TERRAFORM_BACKEND_SERVER}/${PROJECT_ENV}/gitlab/project-id/${CI_PROJECT_ID}"
else
  if [[ -z "${TSURU_TOKEN}" && -f ${TSURU_TOKEN_FILE} ]]; then #usuario tem token no diretorio padrao?
    tokenAge=$(fileAge ${TSURU_TOKEN_FILE})
    stageAge=$(fileAge ${TERRAFORM_STATE_FILE})
    echo "TOKEN_AGE = ${tokenAge}s"
    echo "STATE_AGE = ${stageAge}s"

    if [ -f ${TERRAFORM_STATE_FILE} ] && [ $(grep -c "/state/${PROJECT_ENV}/" ${TERRAFORM_STATE_FILE}) -gt 0 ] && [ $tokenAge -le ${TOKEN_EXPIRY} ] && [ $stageAge -le ${TOKEN_EXPIRY} ] # tem init e o token é válido?
    then
      echo "tf-init-${PROJECT_ENV} already done."
      exit 0
    fi

    if [ $tokenAge -ge ${TOKEN_EXPIRY} ] # token expirado
    then
      #refresh token
      tsuru version
    fi
    TSURU_TOKEN=$(< ${TSURU_TOKEN_FILE})
  fi

  TF_USERNAME="tsuru_token"
  TF_PASSWORD="${TSURU_TOKEN}"

  if [ -z $PROJECT_TSURU_TEAM_OWNER ]; then
    echo "Time no Tsuru dono do projeto nao encontrado"
    exit 1
  elif [ -z $PROJECT_NAME ]; then
    echo "Nome projeto nao encontrado"
    exit 1
  fi

  ## Define backend server para o terraform
  TERRAFORM_BACKEND_ADDRESS="${TERRAFORM_BACKEND_SERVER}/${PROJECT_ENV}/team/${PROJECT_TSURU_TEAM_OWNER}/project/${PROJECT_NAME}"

  echo "PROJECT_TSURU_TEAM_OWNER: ${PROJECT_TSURU_TEAM_OWNER}"
  echo "PROJECT_NAME: ${PROJECT_NAME}"
fi

echo
echo

## Verifica se foram definidos todos valores
if [ -z $TF_PASSWORD ]; then
  echo 'Variavel de ambiente $TF_PASSWORD nao encontrada'
  exit 1
elif [ -z $TF_USERNAME ]; then
  echo 'Variavel de ambiente $TF_USERNAME nao encontrada'
  exit 1
fi

echo "Terraform Backend Server"
echo $TERRAFORM_BACKEND_ADDRESS
echo

## Inicia o terraform com o backend server
terraform init -reconfigure \
  -backend-config="username=${TF_USERNAME}" \
  -backend-config="password=${TF_PASSWORD}" \
  -backend-config="address=${TERRAFORM_BACKEND_ADDRESS}" \
  -backend-config="lock_address=${TERRAFORM_BACKEND_ADDRESS}" \
  -backend-config="unlock_address=${TERRAFORM_BACKEND_ADDRESS}" \
  -backend-config="retry_wait_min=${TERRAFORM_HTTP_RETRY_WAIT_MIN}" \
  -backend-config="skip_cert_verification=true"
