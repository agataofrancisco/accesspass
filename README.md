# AccessPass

Plataforma de assinaturas com **webhooks idempotentes**: quando o Stripe envia o mesmo pagamento duas vezes (retry) ou os webhooks chegam fora de ordem, o acesso do usuário fica sincronizado corretamente.

## O problema

O Stripe envia webhooks para confirmar pagamentos, mas eles podem:
1. **Chegar duplicados**: o Stripe faz retry quando não recebe `200`.
2. **Chegar fora de ordem**: `customer.subscription.deleted` pode chegar antes de `payment.succeeded`.
3. **O servidor falhar** após processar o pagamento mas antes de responder.

Sem idempotência, o sistema pode cobrar duas vezes ou retirar acesso de quem já pagou.

## A solução

- **Idempotência por `event_id`**: cada evento do Stripe é processado exatamente uma vez (restrição `UNIQUE` na tabela `processed_webhook_events`).
- **Máquina de estados**: `payment.succeeded` só ativa se a assinatura estiver `pending` ou `past_due`; `customer.subscription.deleted` só cancela se estiver `active`.
- **Transação atômica**: atualização de assinatura e `user_access` numa única transação.

## Stack

- Backend: Python 3.12, FastAPI, SQLAlchemy 2, psycopg 3, Alembic, Pydantic v2
- Base de dados: PostgreSQL 16
- Qualidade: Ruff, Pyright, pytest
- CI: GitHub Actions (lint, typecheck, testes contra PostgreSQL real)

## Como correr (demo, sem chaves)

```bash
cd accesspass

# Levantar base de dados, migrations, seed e API
docker compose up --build

# Acessar
# API:           http://localhost:8003
# Documentação:  http://localhost:8003/docs
# Health:        http://localhost:8003/health
```

## Como testar

```bash
cd backend
pytest -m unit                 # testes unitários
pytest -m integration          # integração contra PostgreSQL real
pytest -q                      # todos
```

## Variáveis de ambiente

Ver `backend/.env.example`.

| Variável | Padrão |
|---|---|
| `DEMO_MODE` | `true` |
| `DATABASE_URL` | `postgresql+psycopg://accesspass:accesspass@localhost:5432/accesspass` |
| `STRIPE_WEBHOOK_SECRET` | `whsec_teste_sem_valor` |

## Endpoints principais

| Método | Caminho | Descrição |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/subscriptions` | Listar planos |
| POST | `/subscriptions` | Criar plano |
| GET | `/subscriptions/{plan_id}` | Obter plano |
| POST | `/subscriptions` | Criar assinatura (status `pending`) |
| GET | `/subscriptions/{user_id}/access` | Consultar acesso do usuário |
| POST | `/webhooks/stripe` | Webhook idempotente do Stripe (200) |

## Limitações conhecidas

- Não há verificação de assinatura do webhook com Stripe em produção (configurar `STRIPE_WEBHOOK_SECRET`).
- Sem pagamentos reais com Stripe (modo de teste apenas).
- Sem autenticação de usuários, multi-tenant, fila dedicada, envio de email.

## Documentação

Este projeto segue as especificações OpenSpec em `openspec/changes/bootstrap-accesspass/`.
