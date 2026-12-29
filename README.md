# sqlite-crud

![Banner](assets/banner.svg)

[![CI](https://github.com/M2-Labor/snippet_sqlite-crud/actions/workflows/ci.yml/badge.svg)](https://github.com/M2-Labor/snippet_sqlite-crud/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white) ![Tests](https://img.shields.io/badge/tests-10%20passed-brightgreen)

Persistência de chamados em SQLite com queries parametrizadas: schema com
constraints, CRUD, filtro por status, busca por título e proteção contra SQL
injection. Stdlib only — zero dependências externas.

## Como rodar

```bash
python run.py
```

O `run.py` cria o banco em memória, executa o fluxo completo e imprime o
resultado — não deixa arquivos no repositório.

Testes:

```bash
python -m pytest -q --cov=db --cov-report=term
```

## O que prova

- Modelo relacional mínimo: tabela com `PRIMARY KEY`, `NOT NULL`, `CHECK` e default
- CRUD real: `INSERT`, `SELECT` com filtro, `UPDATE` com checagem de linhas afetadas
- **Queries parametrizadas** (`?`) — busca não sofre SQL injection
- Validação na fronteira (título vazio, prioridade/status inválidos) antes de tocar no banco
- Testes in-memory isolados (10 casos, sem arquivo temporário)

## Output real

```text
$ python run.py
criados: ids=[1, 2, 3]
abertos: ['Notebook não liga', 'Trocar toner da impressora']
em andamento: ['Sem acesso ao e-mail']
busca 'notebook': ['Notebook não liga']
busca injetada: []
resumo: {'aberto': 2, 'em_andamento': 1}
```

## Limitação

Não implementa migrações versionadas, concorrência (WAL/lock) nem ORM.
Próximo passo natural: adicionar uma tabela de histórico de mudanças de status.

## Estrutura

```text
db.py        # schema + funções de acesso (SQL parametrizado)
run.py       # demo executável (in-memory)
test_db.py   # testes pytest (in-memory)
```
