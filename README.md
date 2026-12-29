# mvp-triagem-chamados

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/mvp-triagem-chamados/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/mvp-triagem-chamados/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-node-F7DF1E?logo=javascript&logoColor=black)
![HTML](https://img.shields.io/badge/HTML5-orange?logo=html5&logoColor=white)
![MVP](https://img.shields.io/badge/MVP-triagem%20de%20chamados-purple)

**MVP** que evolui os snippets `25-triagem-demandas-ia` (classificação), `09-sqlite-crud`
(persistência) e `32-web-app-minimal` (HTML+JS): formulário web → API HTTP →
classificação determinística → SQLite → listagem. Stdlib only.

## Em 30 segundos

- **Problema:** chamados chegam em texto livre e viram fila sem classificação nem registro.
- **Decisão:** fatia vertical mínima — `index.html` + `app.js` → `app.py` (HTTP) → `triagem.py` → `repositorio.py` (SQLite).
- **Prova:** 8 testes offline (classificação, repositório, API HTTP real em porta efêmera).
- **Limitação:** classificação por palavras-chave (não LLM), sem autenticação/edição/exclusão; foco em ser usável ponta a ponta.

## Como rodar

```bash
python run.py
```

Abrir <http://localhost:8000> no navegador.

API:

```bash
curl -X POST http://localhost:8000/api/chamados -H "Content-Type: application/json" \
  -d '{"texto": "senha expirada, urgente"}'
curl http://localhost:8000/api/chamados
```

Testes:

```bash
python -m pytest -q --cov=app --cov=repositorio --cov=triagem --cov-report=term
```

## Fluxo (MVP)

```text
index.html + app.js  --POST /api/chamados-->  app.py  -->  triagem.classificar()
       ^                                            |
       |                                            v
   GET /api/chamados  <------------------------  SQLite (repositorio.py)
```

## Output esperado (API)

```text
$ curl -X POST http://localhost:8000/api/chamados -d '{"texto": "senha expirada, urgente"}'
{"id": 1, "texto": "senha expirada, urgente", "area": "TI", "prioridade": "alta",
 "resumo": "senha expirada, urgente", "revisao_humana": false, "criado_em": "..."}
```

## Limitação

Sem autenticação, sem edição/fechamento de chamado, sem deploy. Próximo passo:
trocar a regra por LLM real (ver `triagem-demandas-ia`) e adicionar login/RBAC
(ver `controle-acesso-backup`).
