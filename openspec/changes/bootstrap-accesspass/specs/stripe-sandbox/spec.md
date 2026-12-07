# Spec Delta

## Purpose

Permitir correr, testar e demonstrar todos os cenários de pagamento sem conta Stripe nem dinheiro real, e validar o mesmo comportamento contra o Stripe real em modo de teste quando houver chaves.

## ADDED Requirements

### Requirement: Stripe simulado em modo demo
Com `DEMO_MODE=true`, o sistema SHALL usar um Stripe simulado local com a mesma interface usada pelo código de produção: clientes, sessões de checkout, assinaturas, faturas, portal e emissão de eventos assinados com o mesmo esquema de assinatura do Stripe, enviados para o endpoint real de webhooks.

#### Scenario: Pagamento aprovado em modo demo
- **WHEN** um utilizador escolhe o plano `mensal` e carrega em "pagar com cartão aprovado" no checkout simulado
- **THEN** o Stripe simulado emite eventos assinados para o endpoint de webhooks e, depois de processados, o utilizador tem acesso

### Requirement: Cenários de checkout simulados
O checkout simulado SHALL oferecer os resultados "cartão aprovado", "cartão recusado" e "abandonar", e o sandbox SHALL permitir avançar o relógio de uma assinatura para gerar renovações com sucesso ou com falha.

#### Scenario: Renovação falhada simulada
- **WHEN** o relógio de uma assinatura simulada é avançado para a renovação com o cenário "falha na renovação"
- **THEN** é emitido `invoice.payment_failed` e a assinatura local passa a `past_due`

### Requirement: Controlos de entrega para demonstração
Em modo demo, SHALL existir controlos (API e página de demo) para reenviar um evento já entregue, entregar vários eventos em ordem inversa, atrasar a entrega, não entregar um evento (para demonstrar a reconciliação) e pôr o Stripe simulado indisponível. Estes controlos MUST devolver `404` fora do modo demo.

#### Scenario: Demonstração de duplicados
- **WHEN** o apresentador reenvia 10 vezes o último `invoice.paid`
- **THEN** o painel de demo mostra 10 entregas, 1 evento na caixa de entrada e 1 pagamento registado

#### Scenario: Controlos fora do modo demo
- **WHEN** `DEMO_MODE=false` e alguém chama um controlo de demo
- **THEN** a API devolve `404`

### Requirement: Só chaves de teste
Fora do modo demo, a aplicação MUST recusar arrancar se a chave secreta do Stripe não for uma chave de modo de teste ou se o segredo do webhook estiver em falta. Nenhuma chave MUST ser escrita em logs, respostas ou no bundle do frontend.

#### Scenario: Chave live configurada
- **WHEN** `STRIPE_SECRET_KEY` começa por `sk_live_`
- **THEN** a aplicação não arranca e indica que o projecto só aceita chaves de teste

### Requirement: Suite opcional contra o Stripe em modo de teste
SHALL existir uma suite de testes marcada à parte que, com chaves de teste e o reencaminhamento de webhooks activo, executa contra o Stripe real os cenários de pagamento aprovado, pagamento recusado, cancelamento, renovação com relógio de teste e reenvio de evento. Sem chaves, a suite MUST ser saltada com uma mensagem clara e MUST NOT falhar.

#### Scenario: Suite sem chaves
- **WHEN** a suite real é pedida sem `STRIPE_SECRET_KEY`
- **THEN** os testes aparecem como saltados com o motivo "sem chaves de teste do Stripe"

### Requirement: Cobertura dos cenários de pagamento
A suite automática (com o Stripe simulado e base de dados real) MUST cobrir: pagamento aprovado, pagamento recusado, assinatura cancelada no fim do período, webhook duplicado sequencial e simultâneo, eventos fora de ordem, assinatura de webhook inválida e expirada, utilizador que fecha o browser antes da página de sucesso, renovação falhada com período de graça, Stripe indisponível durante o processamento e reconciliação de um webhook perdido.

#### Scenario: Corrida no CI
- **WHEN** o CI corre a suite automática
- **THEN** todos os cenários listados passam sem acesso à rede externa
