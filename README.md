# BOTX

## Descrição

Serviço que integra com o **GitLab** para analisar código em merge requests com **Google Gemini** (Vertex AI) e publicar sugestões como comentário no MR. A API é **Flask**, o processamento assíncrono usa **Celery** e **Redis**.

- Tutorial Celery (workers / pools): [celery.school](https://celery.school/celery-worker-pools)

## Requisitos

* [Python](https://www.python.org/downloads/)
* [Git](https://git-scm.com/downloads)
* [GitLab](https://about.gitlab.com/)
* [Google AI / Vertex](https://ai.google.dev/gemini-api/docs/overview)
* [Docker](https://docs.docker.com/engine/install/) (opcional, para Compose)
* [Docker Compose](https://docs.docker.com/compose/install/)
* [Celery](https://docs.celeryq.dev/en/stable/getting-started/introduction.html)
* [Flower](https://flower.readthedocs.io/en/latest/) (opcional, monitor da fila)

## Fluxograma do Aplicativo

![Fluxo](./workflow2.png)

## Funcionalidades (resumo)

1. **Webhook** em `/gitlab-webhook` com evento de merge request (ou payload compatível enviado pelo CI).
2. **Fila Celery** processa o job em background.
3. **API GitLab** obtém o diff do MR e o envia ao modelo.
4. **Gemini** gera sugestões; o resultado é postado como comentário no MR.
5. Rota **`/generateReadme`** opcional para análise de repositório clonado (README assistido).

## Componentes principais

- **Flask** (`app/app.py`): rotas HTTP.
- **GitLab API** (`app/worker/gitlab.py`): comentários e diff do MR (URL base via `GITLAB_URL` / `GITLAB_API_URL`).
- **Gemini / Vertex** (`app/worker/gemini.py`): análise; projeto GCP em `GOOGLE_CLOUD_PROJECT`, região em `VERTEX_LOCATION`.
- **Celery** (`app/worker/celery_config.py`): filas; em produção, Redis Sentinel via variáveis `DBAAS_*`; localmente `ENVIRONMENT=local` + Redis em `localhost`.
- **requirements.txt**: dependências (PyPI público).

## Configuração (variáveis de ambiente)

| Variável | Descrição |
|----------|-----------|
| `GOOGLE_API_KEY` | Chave da API Google (fluxos `google-generativeai`) |
| `GOOGLE_CLOUD_PROJECT` | ID do projeto GCP para Vertex AI |
| `VERTEX_LOCATION` | Região Vertex (ex.: `us-central1`) |
| `GITLAB_URL` | Base do GitLab (ex.: `https://gitlab.com`) |
| `GITLAB_API_URL` | Opcional; sobrescreve a URL da API v4 |
| `GITLAB_ACCESS_TOKEN` | Token de API do GitLab |
| `GITLAB_WEBHOOK_SECRET` | Segredo para validar webhooks (recomendado implementar na rota) |
| `GITLAB_SSL_VERIFY` | Verificação SSL (`True`/`False`) |
| `ENVIRONMENT` | `local` usa Redis em localhost; omitir usa Sentinel se configurado |
| `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` | Sobrescreve broker/backend no modo local |
| `DBAAS_SENTINEL_HOSTS`, `DBAAS_SENTINEL_PORT`, `DBAAS_SENTINEL_SERVICE_NAME`, `DBAAS_SENTINEL_PASSWORD` | Redis Sentinel (produção) |

Credenciais Vertex: copie `app/worker/credentials/credentials.example.json` para `app/worker/credentials/credentials.json` e preencha (o arquivo real não deve ser versionado).

## Estrutura do código

```
/
├── app/
│   ├── app.py
│   └── worker/
│       ├── celery_config.py
│       ├── gemini.py
│       ├── gitlab.py
│       ├── prompt.py
│       └── worker.py
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── tests/
├── Procfile
├── Makefile
├── requirements.txt
└── botx.yml          # exemplo de CI GitLab opcional
```

## Rodar o projeto

Clone o repositório e instale dependências:

```
make setup
```

ou:

```
python -m pip install -r requirements.txt
```

### Local (Redis + Celery)

1. Redis em `localhost:6379` (ex.: `docker run -d -p 6379:6379 redis:7-alpine`).
2. Copie `.env.example` para `.env` e ajuste chaves e URLs.
3. Use `make start-api` e, em outro terminal, `make start-celery` (definem `ENVIRONMENT=local`).

Ou tudo de uma vez:

```
make start-all
```

API: [http://localhost:8888/](http://localhost:8888/) · health: `/healthcheck`

**Docker Compose** (API + worker + Redis), na pasta `docker/`:

```
docker compose up --build
```

### Imagem Docker local

```
make deploy-docker
```

## Testes manuais

Na pasta `tests/`, ajuste URLs e tokens via variáveis de ambiente e execute os scripts desejados (ex.: `teste_botx.py` apontando para `http://localhost:8888`).

## Uso no GitLab

1. Configure um webhook (ou o job em `botx.yml`) apontando para `/gitlab-webhook`.
2. Defina no CI a variável **`BOTX_WEBHOOK_URL`** com a URL pública do seu BotX (ex.: `https://seu-dominio/gitlab-webhook`).
3. Abra ou atualize um merge request; o pipeline pode disparar o webhook com o payload esperado pelo worker.

## Deploy

Adapte ao seu provedor (Kubernetes, VM, PaaS). O `Procfile` referencia Gunicorn e Celery; ajuste domínio, secrets e Redis conforme o ambiente.

## Telas (opcional)

![Web](./web.png)

Flower (se iniciado): [http://localhost:8889](http://localhost:8889) — fila e workers.

![Dashboard](./dashboard.png)
