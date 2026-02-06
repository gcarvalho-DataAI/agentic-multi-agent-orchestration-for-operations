# Contexto do Trabalho (Codex)

## Objetivo
Transformar a implementacao original do sistema multi-agent (paper company) em um projeto robusto e estruturado para GitHub, mantendo a funcionalidade e alinhando com a rubrica.

## Implementacao Original
- Arquivo principal: `project_starter.py` (tudo em um arquivo)
- Framework: **smolagents**
- Artefatos: diagrama, relatorios, CSVs e banco SQLite

## Mudancas no Produto
- Pacote Python em `src/beavers_choice/`
- Modulos separados: `db.py`, `services/`, `tools/`, `agents/`, `evaluation.py`, `cli.py`
- CLI `beavers-choice` com comandos `init-db`, `run-requests`, `financial-report`
- Dados movidos para `data/`
- Documentacao produto em `docs/`

## Proximos Passos
- Ajustar README com historia, quickstart e demo
- Executar testes e validar CI
- (Opcional) Ajustar prompts/outputs para remover placeholders
