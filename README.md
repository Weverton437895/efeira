# é Feira! – CI/CD com GitHub Actions

Aplicação das feiras livres de Praia Grande. O front-end (HTML/CSS/JS) é servido por um
back-end **Python + Flask** (Gunicorn em produção), que também expõe uma API JSON e
concentra as regras de negócio testadas no pipeline.

```
e-feira/
├── .github/workflows/ci-cd.yml   # pipeline
├── app/
│   ├── __init__.py               # rotas Flask (site + API)
│   ├── dominio.py                # regras de negócio (filtros, busca, preços)
│   ├── data/dados.json           # dados das feiras (fonte única)
│   └── static/                   # front-end original (index.html, css, js/app.js)
├── tests/                        # testes unitários (pytest)
├── Dockerfile
├── requirements.txt / requirements-dev.txt
└── pyproject.toml                # config do ruff, pytest e cobertura (mín. 80%)
```

> O `js/dados.js` agora é gerado pelo Flask a partir de `app/data/dados.json`, então os
> dados ficam em um lugar só. Para alterar feiras/barracas, edite o JSON.

## Rodar localmente

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python wsgi.py                 # http://127.0.0.1:8000
pytest --cov=app               # testes + cobertura
ruff check . && ruff format --check .
```

Com Docker:

```bash
docker build -t e-feira .
docker run -p 8000:8000 e-feira
```

## Pipeline (`.github/workflows/ci-cd.yml`)

| # | Job | O que faz |
|---|-----|-----------|
| 1 | Build da aplicação | instala dependências, compila o código, valida o JSON e sobe o Gunicorn chamando `/health` |
| 2 | Teste Lint | `ruff check` (estilo, bugs, segurança) e `ruff format --check` |
| 3 | Avaliação de vulnerabilidades | `pip-audit` (CVEs nas dependências) e `bandit` (SAST no código) |
| 4 | Testes unitários | `pytest` com relatório JUnit |
| 5 | Teste de cobertura | `pytest --cov` – **falha abaixo de 80%**; relatório HTML como artefato |
| 6 | Imagem Docker | build, teste do container, scan da imagem com **Docker Scout** e push no Docker Hub (`latest` + SHA do commit) |
| 7 | Deploy em produção | via SSH: `docker pull`, recria o container `efeira` na porta 80, checa `/health` e faz **rollback** se falhar |

Lint, vulnerabilidades e testes rodam em paralelo depois do build. Em *pull request* o
pipeline roda até a cobertura; publicação e deploy só acontecem em *push* na `main`.

## Configuração no GitHub

**Settings → Secrets and variables → Actions**

| Tipo | Nome | Valor |
|------|------|-------|
| Variable | `DOCKERHUB_USERNAME` | usuário do Docker Hub |
| Secret | `DOCKERHUB_TOKEN` | Access Token do Docker Hub (*Account settings → Personal access tokens*, permissão Read & Write) |
| Secret | `SERVER_HOST` | IP ou domínio do servidor |
| Secret | `SERVER_USER` | usuário SSH (ex.: `ubuntu`) |
| Secret | `SERVER_SSH_KEY` | chave **privada** SSH (conteúdo completo) |
| Secret | `SERVER_PORT` | *(opcional)* porta SSH, padrão 22 |

**Settings → Environments → New environment → `production`**. Opcional: marcar
*Required reviewers* para o deploy esperar aprovação manual.

## Preparar o servidor (uma vez)

Qualquer VM Linux com IP público (AWS EC2, Azure, GCP, Oracle Free Tier, DigitalOcean…):

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER          # sair e entrar de novo na sessão

# chave para o GitHub Actions entrar no servidor
ssh-keygen -t ed25519 -f ~/.ssh/github_actions -N ""
cat ~/.ssh/github_actions.pub >> ~/.ssh/authorized_keys
cat ~/.ssh/github_actions              # copiar para o secret SERVER_SSH_KEY
```

Liberar as portas **22** e **80** no firewall/security group. A imagem no Docker Hub deve
ser **pública** (padrão); se for privada, rode `docker login` uma vez no servidor.

## Endpoints

| Rota | Descrição |
|------|-----------|
| `/` | app é Feira! |
| `/health` | verificação de saúde (usada no Docker e no deploy) |
| `/api/dias` | dias da semana com quantidade de feiras |
| `/api/feiras?dia=dom` | feiras do dia |
| `/api/feiras/<id>` | dados de uma feira |
| `/api/feiras/<id>/barracas?busca=maca&categoria=frutas` | barracas na ordem da rua, com destaque da busca |
| `/api/barracas/<id>` | produtos, preços formatados e formas de pagamento |
