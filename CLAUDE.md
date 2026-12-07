# AccessPass

Plataforma de cursos por assinatura com Stripe em modo de teste: o acesso só muda por webhooks verificados, processados de forma idempotente, tolerantes a eventos fora de ordem e reconciliados com o estado real no Stripe.

## Stack
Python 3.12 · FastAPI · PostgreSQL 16 · SQLAlchemy 2 + Alembic · Stripe (modo de teste) · pytest · Ruff · Pyright · Frontend Next.js.

## Directórios
`backend/` · `frontend/` · `docs/` · `openspec/{changes,specs,config.yaml}`

## Comandos
- Testes: `pytest` (precisa de PostgreSQL: `docker compose up -d db`)
- Suite Stripe real (opcional): `pytest -m stripe_test_mode` (exige `STRIPE_SECRET_KEY=sk_test_...` e Stripe CLI)
- Lint e tipos: `ruff check .` · `ruff format --check .` · `pyright`
- Migrations: `alembic upgrade head`
- Stack: `docker compose up --build` (db, migrate, api, worker, frontend)
- Webhooks locais com Stripe real: `stripe listen --forward-to localhost:8000/api/v1/webhooks/stripe`

## Regras
- Só o webhook verificado (ou a reconciliação) altera o estado da assinatura; a página de sucesso nunca liberta acesso.
- Verificar a assinatura do Stripe sobre o corpo bruto do pedido.
- Cada evento é processado uma única vez (restrição de unicidade + transacção).
- Nunca assumir ordem de eventos: sincronizar a partir do estado actual no Stripe.
- Só chaves `sk_test_`/`whsec_` de teste; nunca credenciais reais no repo. Nenhum dado de cartão passa pelo backend.
- Trabalhar neste repositório. Consultar a change activa em `openspec/changes/` e abrir `docs/briefing.md` apenas quando for preciso recuperar os objectivos originais.
