# Spec Delta — Service Operations

## Purpose

Tornar o serviço fácil de correr, observar e avaliar.

## ADDED Requirements

### Requirement: Health check
`GET /health` SHALL responder sem autenticação com o estado do processo.

### Requirement: Ambiente reproduzível
`docker compose up --build` SHALL arrancar base de dados, migrations, seed e API, sem configuração manual.

### Requirement: Integração contínua
Cada push SHALL executar lint, verificação estática de tipos e testes contra PostgreSQL real.
