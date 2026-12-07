# Spec Delta — Subscription

## Purpose

Gerenciar planos de assinatura e assinaturas de usuários, com transição de estado controlada por webhooks.

## ADDED Requirements

### Requirement: Catálogo de planos
SHALL existir endpoints para listar planos, criar plano e obter plano por ID. Cada plano tem `name`, `price`, `interval` (monthly/yearly).

### Requirement: Criação de assinatura
`POST /subscriptions` SHALL criar uma assinatura com `status = pending` e um `checkout_session_id` único.

### Requirement: Consulta de acesso
SHALL existir endpoint para consultar se um usuário tem acesso ativo (`GET /subscriptions/{user_id}/access`).

### Requirement: Plano inexistente
Consulta ou criação de assinatura para plano não existente SHALL devolver `404`.
