# Spec Delta — Webhook Idempotency

## Purpose

Garantir que webhooks do Stripe sejam processados exatamente uma vez, mesmo que chegem duplicados (retry) ou fora de ordem.

## ADDED Requirements

### Requirement: Idempotência por event_id
`POST /webhooks/stripe` SHALL processar cada evento do Stripe exatamente uma vez. O campo `event_id` do evento SHALL ter restrição `UNIQUE` na tabela `processed_webhook_events`. Um evento já processado SHALL retornar `200` sem alterar nada.

#### Scenario: Webhook duplicado
- **WHEN** o mesmo `event_id` é enviado duas vezes
- **THEN** a primeira recebe `200` e processa; a segunda recebe `200` e não altera nenhuma assinatura

### Requirement: Máquina de estados baseada no tipo de evento
A assinatura SHALL ter estados: `pending`, `active`, `cancelled`, `past_due`. O evento `payment.succeeded` SHALL ativar apenas se a assinatura estiver `pending` ou `past_due`. O evento `customer.subscription.deleted` SHALL cancelar apenas se estiver `active`.

#### Scenario: Webhook fora de ordem
- **WHEN** `customer.subscription.deleted` chega antes de `payment.succeeded` para a mesma assinatura
- **THEN** a assinatura permanece `pending` (não é cancelada) e o acesso do usuário não é removido

### Requirement: Acesso do usuário atômico
A atualização da assinatura e do `user_access` SHALL acontecer numa única transação. Se alguma operação falhar, todas as alterações SHALL ser desfeitas.
