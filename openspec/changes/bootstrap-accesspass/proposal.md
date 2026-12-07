# Proposal

## Why

Uma plataforma de assinaturas (ex: curso online) precisa garantir que o acesso do usuário esteja sempre sincronizado com o pagamento. O Stripe envia webhooks para confirmar pagamentos, mas esses webhooks podem: (1) chegar duplicados (retry do Stripe quando a resposta não chega), (2) chegar fora de ordem, ou (3) o servidor pode falhar após processar o pagamento mas antes de responder. Sem idempotência, o sistema pode cobrar duas vezes ou retirar acesso de quem já pagou.

Domínio fictício: plataforma de cursos por assinatura. Usuários escolhem um plano, pagam via Stripe (modo de teste), e o sistema libera o acesso. Webhooks do Stripe atualizam a assinatura de forma idempotente e ordenada por estado, não por data de chegada.

## What Changes

- Projecto novo em `projects/accesspass`: backend Python/FastAPI, PostgreSQL, migrations Alembic.
- **Catálogo de planos**: planos de assinatura com preço e duração.
- **Criação de assinatura**: usuário escolhe um plano, cria uma assinatura em `pending` com um `checkout_session_id`.
- **Webhooks idempotentes**: `POST /webhooks/stripe` recebe eventos do Stripe, processa cada evento apenas uma vez (restrição única no `event_id`), e atualiza a assinatura baseado no estado do evento (não na data de chegada).
- **Transações atômicas**: atualização de assinatura e acesso do usuário numa única transação.
- **Acesso do usuário**: tabela `user_access` controla se o usuário tem acesso ativo ao conteúdo.
- **Operação e entrega**: health check, migrations, `docker compose up --build`, CI com Ruff, Pyright, pytest contra PostgreSQL real, README e `.env.example`.
- `DEMO_MODE=true`: corre sem chaves externas (webhooks simulados).

## Capabilities

### New Capabilities
- `subscription`: planos, criação de assinatura, consulta de acesso do usuário.
- `webhook`: recepção idempotente de webhooks do Stripe, atualização ordenada por estado, acesso do usuário atômico.
- `service-operations`: health checks, migrations, Docker, CI, documentação.

### Modified Capabilities
<!-- Nenhuma: projecto novo, sem specs existentes. -->

## Impact

- **Código novo**: `backend/app/subscriptions/`, `backend/app/webhooks/`, `backend/app/db/`, `backend/migrations/`, `backend/tests/`, `.github/workflows/`.
- **Dependências**: FastAPI, Pydantic v2, SQLAlchemy 2, psycopg 3, Alembic, pytest, Ruff, Pyright; PostgreSQL 16 em contentor.
- **Ambiente**: Windows, Python 3.12, Node e Docker disponíveis localmente. Os testes de integração correm contra PostgreSQL real.
- **Fora do âmbito**: pagamentos reais com Stripe (modo de teste documentado), autenticação de usuários, multi-tenant, fila dedicada, envio de email.
