# Design

## Context

O repositório está vazio. Motivação e âmbito: ver `proposal.md`. Requisitos: ver `specs/`.

Restrições do ambiente: Windows, Python 3.12, Node e Docker disponíveis, sem GPU.

Objectivo pedagógico: cada decisão tem de ser explicável numa entrevista. A pergunta central do projecto é "como garantes que o acesso do usuário reflita corretamente os pagamentos, mesmo quando webhooks chegam duplicados ou fora de ordem?". Por isso usamos idempotência por `event_id` e atualização baseada em máquina de estados, não em timestamps.

## Goals / Non-Goals

**Goals:**
- Fluxo visível: `criar plano → criar assinatura (pending) → webhook payment.succeeded → ativar acesso`.
- Webhooks idempotentes: mesma `event_id` processada uma única vez.
- Webhooks fora de ordem: `payment.succeeded` depois de `customer.subscription.deleted` não remove o acesso.
- Acesso do usuário atualizado atômico com a assinatura.

**Non-Goals:**
- Pagamentos reais com Stripe (modo de teste apenas).
- Autenticação de usuários, SSO.
- Multi-tenant, fila dedicada (Redis/RabbitMQ/SQS).
- Envio de email de confirmação.

## Decisions

### D1 — Idempotência por event_id

Cada webhook do Stripe tem um `event_id` único. A tabela `processed_webhook_events` tem restrição `UNIQUE (event_id)`. Um webhook já processado é ignorado (retorna `200` sem alterar nada).

**Porquê:** o Stripe faz retry de webhooks que não recebem `200`. Sem idempotência, o mesmo pagamento seria processado múltiplas vezes.

**Alternativa rejeitada:** processar sempre e confiar na aplicação para detectar duplicados (frágil).

### D2 — Máquina de estados baseada no tipo de evento, não na data

A assinatura tem estados: `pending`, `active`, `cancelled`, `past_due`. O webhook `payment.succeeded` só ativa se a assinatura estiver `pending` ou `past_due`. O webhook `customer.subscription.deleted` só cancela se estiver `active`.

**Porquê:** webhooks podem chegar fora de ordem. Se `deleted` chegar antes de `succeeded`, não devemos cancelar uma assinatura que nunca foi ativada.

**Alternativa rejeitada:** usar `created_at` do evento para decidir ordem (os clocks do cliente e servidor podem não estar sincronizados).

### D3 — Transação atômica para acesso do usuário

A atualização da assinatura e do `user_access` acontece numa única transação. Se falhar, tudo é desfeito.

### D4 — Persistência: PostgreSQL + SQLAlchemy 2 + Alembic

Tabelas: `plans`, `subscriptions`, `user_access`, `processed_webhook_events`.

**Porquê PostgreSQL:** precisamos de restrições únicas e transações ACID reais.

### D5 — Qualidade e CI

Ruff (lint + format), Pyright em modo `strict`, pytest com marcadores `unit`/`integration`. GitHub Actions com serviço `postgres:16`, jobs: `lint`, `typecheck`, `test`.

### D6 — Documentação

`README.md` com problema, diagrama, stack, como correr, como testar, variáveis, limitações conhecidas.

## Risks / Trade-offs

- [Acesso ativado sem pagamento real] → mitigado em modo demo com webhooks simulados; em produção, verificar assinatura da webhook com Stripe.
- [Webhook com assinatura inválida] → retornar `400` sem processar.
- [Sem fila dedicada] — suficiente para o portefólio; documentado como limitação.

## Migration Plan

Não há migração (projecto novo).

## Open Questions

- Nenhuma por agora.
