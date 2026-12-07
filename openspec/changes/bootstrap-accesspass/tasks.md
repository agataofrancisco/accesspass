# Tasks

## 1. Fundações do projecto

- [x] 1.1 Criar a estrutura `backend/app/{subscriptions,webhooks,db,api}`, `backend/tests/{unit,integration}`, `backend/migrations/`
- [x] 1.2 Confirmar versões e fixar em `backend/pyproject.toml`; verificar que `pip install -e backend[dev]` termina sem erros
- [x] 1.3 Implementar `Settings` (Pydantic) com `DEMO_MODE`, `DATABASE_URL`; criar `.env.example`
- [x] 1.4 Configurar Ruff, Pyright (`strict`) e pytest; criar `GET /health`; verificar que `ruff check`, `pyright` e `pytest -m unit` passam

## 2. Base de dados e migrations

- [x] 2.1 Criar os modelos SQLAlchemy e a primeira migration Alembic (`plans`, `subscriptions`, `user_access`, `processed_webhook_events`) com restrição única no event_id; verificar que `alembic upgrade head` e `alembic downgrade base` correm numa base de dados vazia
- [x] 2.2 Criar o script `seed` (planos de assinatura); verificar que corre duas vezes sem duplicar

## 3. Planos e assinaturas

- [x] 3.1 Implementar CRUD de planos (listar, criar, obter por ID); verificar com testes de `409` para plano duplicado e `404` para plano inexistente
- [x] 3.2 Implementar criação de assinatura (`POST /subscriptions`) com `status = pending` e `checkout_session_id`; verificar com teste de unidade

## 4. Webhooks idempotentes

- [x] 4.1 Implementar `POST /webhooks/stripe` com idempotência por `event_id`; verificar com teste de webhook duplicado (segunda chamada retorna `200` sem alterar)
- [x] 4.2 Implementar máquina de estados: `payment.succeeded` ativa assinatura, `customer.subscription.deleted` cancela apenas se `active`; verificar com testes de unidade
- [x] 4.3 Teste de webhook fora de ordem: `deleted` antes de `succeeded` não remove acesso; verificar com teste de unidade

## 5. Operação

- [x] 5.1 Criar `Dockerfile` e `docker-compose.yml` (db, migrate, seed, api); verificar que `docker compose up --build` deixa `/health` em `200`
- [x] 5.2 Criar CI GitHub Actions (lint, typecheck, testes com `postgres:16`); verificar que corre verde num push de teste
- [x] 5.3 Escrever `README.md` (problema, diagrama, stack, como correr, como testar, variáveis, limitações conhecidas)
