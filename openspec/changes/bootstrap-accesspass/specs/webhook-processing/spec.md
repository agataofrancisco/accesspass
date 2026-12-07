# Spec Delta

## Purpose

Receber as notificações do Stripe de forma segura e fiável: aceitar só o que vem mesmo do Stripe, nunca perder um evento e nunca aplicar o mesmo evento duas vezes.

## ADDED Requirements

### Requirement: Verificação da assinatura do webhook
`POST /api/v1/webhooks/stripe` MUST verificar o cabeçalho `Stripe-Signature` sobre o corpo bruto do pedido, tal como recebido, com o segredo do endpoint e uma tolerância de tempo de 300 segundos. Pedidos sem cabeçalho, com assinatura inválida ou com timestamp fora da tolerância MUST receber `400` e MUST NOT ser guardados nem processados.

#### Scenario: Evento forjado
- **WHEN** alguém envia um `checkout.session.completed` com assinatura calculada com outro segredo
- **THEN** o endpoint devolve `400`, nada é guardado e o log regista `invalid_signature` sem o corpo

#### Scenario: Evento reenviado por um atacante uma hora depois
- **WHEN** um pedido verdadeiro capturado é reenviado com o timestamp original 1 hora mais tarde
- **THEN** o endpoint devolve `400` por timestamp fora da tolerância

#### Scenario: Corpo alterado
- **WHEN** o corpo é re-serializado (por exemplo, espaços removidos) mantendo o cabeçalho original
- **THEN** a verificação falha e o endpoint devolve `400`

### Requirement: Caixa de entrada idempotente
Cada evento verificado MUST ser guardado numa caixa de entrada em que o identificador do evento é chave única. Uma entrega repetida do mesmo evento, sequencial ou simultânea, MUST resultar num único registo e MUST receber `200`.

#### Scenario: O mesmo evento entregue 10 vezes em simultâneo
- **WHEN** o mesmo `invoice.paid` chega 10 vezes ao mesmo tempo
- **THEN** existe um único registo na caixa de entrada, as 10 respostas são `200` e o efeito é aplicado uma vez

### Requirement: Resposta rápida e semântica de retry
O endpoint SHALL responder `200` logo que o evento esteja guardado, sem esperar pelo processamento. Se o evento não puder ser guardado (por exemplo, base de dados indisponível), o endpoint MUST responder `5xx` para que o Stripe volte a tentar. Corpos acima de 512 KB MUST receber `413`.

#### Scenario: Base de dados em baixo
- **WHEN** chega um evento válido e a base de dados não responde
- **THEN** o endpoint devolve `503` e o evento não é dado como recebido

### Requirement: Processamento único com retries
Um processo de fundo SHALL processar os eventos guardados. O efeito de um evento e a marcação do evento como `processed` MUST acontecer na mesma transacção, de modo que um evento nunca fica aplicado sem estar marcado nem marcado sem estar aplicado. Falhas transitórias SHALL deixar o evento `failed` com nova tentativa agendada por backoff; depois de 8 tentativas o evento MUST ficar `dead` e gerar um alerta.

#### Scenario: Stripe indisponível durante o processamento
- **WHEN** o worker precisa de consultar a assinatura no Stripe e recebe erro de rede
- **THEN** o evento fica `failed` com `attempts: 1`, nenhuma alteração parcial é gravada e o evento é processado com sucesso numa tentativa seguinte

#### Scenario: Worker termina depois de aplicar e antes de marcar
- **WHEN** o processo termina abruptamente a meio do processamento de um evento
- **THEN** a transacção é revertida e o evento volta a ser processado uma única vez

### Requirement: Tipos de evento suportados e desconhecidos
O sistema SHALL tratar `checkout.session.completed`, `checkout.session.expired`, `customer.subscription.created`, `customer.subscription.updated`, `customer.subscription.deleted`, `invoice.paid` e `invoice.payment_failed`. Qualquer outro tipo MUST ser guardado como `ignored` e respondido com `200`.

#### Scenario: Evento não subscrito
- **WHEN** chega um `customer.updated` correctamente assinado
- **THEN** o endpoint devolve `200` e o evento fica `ignored`

### Requirement: Eventos de modo errado
Eventos com `livemode: true` MUST ser rejeitados no processamento (marcados `rejected`) e MUST gerar um alerta, porque o projecto só funciona em modo de teste.

#### Scenario: Evento live
- **WHEN** chega um evento verificado com `livemode: true`
- **THEN** o evento fica `rejected`, nenhum estado muda e é emitido um log de nível `error`
