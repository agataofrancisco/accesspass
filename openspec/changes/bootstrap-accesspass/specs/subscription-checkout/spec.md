# Spec Delta

## Purpose

Levar o utilizador do plano escolhido ao pagamento no Stripe sem confiar no cliente para preços, sem criar assinaturas duplicadas e sem tratar o regresso ao site como prova de pagamento.

## ADDED Requirements

### Requirement: Catálogo de planos
`GET /api/v1/plans` SHALL listar os planos activos (`mensal`, `anual`) com nome, preço em cêntimos, moeda e intervalo. A correspondência entre plano e preço no Stripe MUST existir apenas no servidor.

#### Scenario: Listar planos
- **WHEN** um visitante pede os planos
- **THEN** recebe `mensal` a `990` cêntimos e `anual` a `9900` cêntimos, ambos em `EUR`, sem identificadores internos do Stripe

### Requirement: Criação da sessão de checkout
`POST /api/v1/checkout/sessions` SHALL aceitar apenas `plan_code` de um utilizador autenticado e criar uma sessão de checkout de assinatura no Stripe associada a esse utilizador (cliente Stripe reutilizado ou criado uma única vez, e referência ao utilizador na sessão). A resposta MUST ser o URL de checkout. Preço, moeda ou quantidade enviados pelo cliente MUST ser rejeitados.

#### Scenario: Plano válido
- **WHEN** um utilizador autenticado sem assinatura pede o plano `anual`
- **THEN** a API devolve `201` com o URL de checkout e a sessão fica registada localmente como `open`

#### Scenario: Cliente tenta mudar o preço
- **WHEN** o pedido inclui `amount: 1`
- **THEN** a API devolve `422` e nenhuma sessão é criada

### Requirement: Sem assinaturas duplicadas
Um utilizador com assinatura que dá acesso MUST receber `409` com `type` `already-subscribed` ao pedir novo checkout. Pedidos repetidos ou simultâneos de checkout do mesmo utilizador e plano, enquanto existir uma sessão `open` não expirada, MUST devolver a mesma sessão. Se, apesar disso, o Stripe confirmar uma segunda assinatura activa para o mesmo utilizador, o sistema MUST marcá-la `duplicate_subscription` para revisão administrativa e MUST NOT conceder direitos em dobro.

#### Scenario: Duplo clique em "assinar"
- **WHEN** o mesmo utilizador faz dois pedidos de checkout do plano `mensal` ao mesmo tempo
- **THEN** ambos recebem o mesmo URL de checkout e existe uma única sessão aberta

#### Scenario: Utilizador já assinante
- **WHEN** um utilizador com assinatura activa pede checkout
- **THEN** a API devolve `409` `already-subscribed` com o link para gerir a assinatura

### Requirement: Retorno do checkout não liberta acesso
A página de sucesso SHALL mostrar o estado conhecido pelo servidor ("a confirmar pagamento" até o webhook ser processado) e MUST NOT alterar a assinatura nem conceder acesso, mesmo que receba um `session_id` válido. O cancelamento no checkout SHALL voltar à página de planos sem alterar nada.

#### Scenario: Utilizador abre a página de sucesso antes do webhook
- **WHEN** o utilizador chega a `/checkout/sucesso?session_id=...` e o webhook ainda não foi processado
- **THEN** a página mostra "a confirmar pagamento", `GET /me` continua com `has_access: false` e a página actualiza-se quando o estado muda

#### Scenario: URL de sucesso aberto à mão
- **WHEN** alguém sem pagamento abre o URL de sucesso com um `session_id` inventado
- **THEN** nenhum acesso é concedido

### Requirement: Gestão da assinatura
`POST /api/v1/billing/portal` SHALL devolver um link para o portal de cliente do Stripe (ou para a página equivalente do sandbox), só para utilizadores com cliente Stripe.

#### Scenario: Utilizador sem cliente Stripe
- **WHEN** um utilizador que nunca iniciou um checkout pede o portal
- **THEN** a API devolve `409` com `type` `no-billing-account`
