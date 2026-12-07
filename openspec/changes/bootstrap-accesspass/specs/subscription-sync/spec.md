# Spec Delta

## Purpose

Manter o estado local de cada assinatura igual ao estado real no Stripe, mesmo com eventos duplicados, atrasados, fora de ordem ou perdidos.

## ADDED Requirements

### Requirement: Sincronização a partir do estado actual
Ao processar um evento relacionado com uma assinatura, o sistema MUST obter o estado actual dessa assinatura no Stripe e gravar esse estado (estado, plano, início e fim do período actual, cancelamento agendado, data de cancelamento), em vez de aplicar os dados contidos no evento. A gravação MUST bloquear o registo local da assinatura durante a transacção.

#### Scenario: Utilizador fecha o browser depois de pagar
- **WHEN** o pagamento é aprovado e o utilizador fecha o browser antes da página de sucesso
- **THEN** o webhook é processado, a assinatura fica `active` e o utilizador tem acesso no próximo login

### Requirement: Eventos fora de ordem
O sistema MUST NOT substituir o estado local por um estado mais antigo. Quando a sincronização não é possível, um evento mais antigo do que o último estado aplicado MUST ser ignorado para efeitos de estado (mas registado como processado).

#### Scenario: `updated` antigo chega depois de `deleted`
- **WHEN** um `customer.subscription.deleted` é processado e depois chega um `customer.subscription.updated` mais antigo com `status: "active"`
- **THEN** a assinatura local continua `canceled` e o utilizador continua sem acesso

#### Scenario: `invoice.paid` chega antes de `checkout.session.completed`
- **WHEN** o primeiro evento processado de uma nova assinatura é `invoice.paid`
- **THEN** o sistema associa a assinatura ao utilizador correcto através do cliente Stripe e o estado final é o mesmo que com a ordem natural

### Requirement: Pagamentos registados uma vez
Cada fatura paga MUST ser registada uma única vez no histórico de pagamentos do utilizador, identificada pelo id da fatura, independentemente de quantas vezes o evento chega. Um pagamento MUST NOT estender o período da assinatura por soma; o período vem sempre do estado no Stripe.

#### Scenario: Notificação de renovação duplicada
- **WHEN** o `invoice.paid` da renovação de Março é entregue três vezes e a reconciliação também encontra a mesma fatura
- **THEN** existe um único pagamento de Março e o fim do período é o indicado pelo Stripe, não três meses depois

### Requirement: Pagamento recusado
Um pagamento recusado no checkout MUST NOT criar acesso. Uma renovação falhada SHALL levar a assinatura a `past_due` segundo o Stripe, e o histórico MUST registar a tentativa falhada.

#### Scenario: Cartão recusado no primeiro pagamento
- **WHEN** o utilizador tenta pagar com um cartão de teste recusado e abandona o checkout
- **THEN** não existe assinatura activa, `GET /me` devolve `has_access: false` e a sessão acaba `expired`

#### Scenario: Renovação falhada
- **WHEN** a renovação mensal falha e chega `invoice.payment_failed`
- **THEN** a assinatura local fica `past_due` e o pagamento falhado aparece no histórico

### Requirement: Cancelamento e retoma
`POST /api/v1/subscription/cancel` SHALL agendar o cancelamento no fim do período no Stripe; `POST /api/v1/subscription/resume` SHALL anular o agendamento antes do fim do período. A resposta SHALL indicar a alteração pedida, mas o estado definitivo MUST vir da sincronização. Quando o período termina, a assinatura MUST ficar `canceled`.

#### Scenario: Cancelamento agendado
- **WHEN** um assinante cancela a meio do período
- **THEN** a assinatura fica com `cancel_at_period_end: true`, o acesso mantém-se até ao fim do período e depois a assinatura passa a `canceled`

### Requirement: Reconciliação periódica
Um processo de reconciliação SHALL comparar, para todas as assinaturas locais não terminadas e para todos os clientes com sessões de checkout recentes, o estado local com o estado no Stripe, corrigir divergências e registar quantas encontrou. MUST poder correr manualmente por comando.

#### Scenario: Webhook perdido
- **WHEN** o evento de cancelamento nunca chegou e a reconciliação corre
- **THEN** a assinatura local passa a `canceled`, o acesso é retirado e o relatório indica 1 divergência corrigida
