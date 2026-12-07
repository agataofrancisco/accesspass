# Spec Delta

## Purpose

Decidir quem pode ver o conteúdo pago com uma regra única, explícita e testável, derivada apenas do estado sincronizado da assinatura.

## ADDED Requirements

### Requirement: Política de acesso única
O acesso ao conteúdo pago SHALL ser decidido por uma única regra, a partir apenas do estado local sincronizado da assinatura e do momento actual. Nenhum outro caminho (página de sucesso, parâmetro de URL, campo enviado pelo cliente) MUST conceder acesso.

#### Scenario: Parâmetro forjado
- **WHEN** um utilizador sem assinatura pede uma lição paga com `?paid=true`
- **THEN** a API devolve `403` `subscription-required`

### Requirement: Acesso por estado da assinatura
Os estados `active` e `trialing` SHALL dar acesso enquanto o momento actual for anterior ao fim do período mais 24 horas de tolerância. O estado `past_due` SHALL dar acesso durante o período de graça configurado (por omissão 3 dias desde a primeira falha). Os estados `canceled`, `unpaid`, `incomplete`, `incomplete_expired`, `paused` e a ausência de assinatura MUST NOT dar acesso.

#### Scenario: Assinatura activa
- **WHEN** um utilizador com assinatura `active` e período até amanhã abre uma lição paga
- **THEN** recebe o conteúdo da lição

#### Scenario: Período de graça
- **WHEN** a assinatura está `past_due` há 2 dias com graça de 3 dias
- **THEN** o utilizador mantém o acesso e vê um aviso para actualizar o pagamento

#### Scenario: Graça esgotada
- **WHEN** a assinatura está `past_due` há 4 dias com graça de 3 dias
- **THEN** o utilizador deixa de ter acesso às lições pagas

#### Scenario: Período terminado sem confirmação de renovação
- **WHEN** a assinatura local está `active` mas o fim do período passou há mais de 24 horas sem nenhuma sincronização
- **THEN** o acesso é negado até a sincronização ou a reconciliação confirmarem a renovação

### Requirement: Protecção do conteúdo no servidor
`GET /api/v1/courses` e `GET /api/v1/courses/{slug}` SHALL listar cursos e lições a qualquer visitante, sem o conteúdo das lições pagas. `GET /api/v1/lessons/{id}` MUST devolver o conteúdo apenas a utilizadores com acesso, excepto lições marcadas como pré-visualização gratuita. Sem acesso, MUST devolver `403` com `type` `subscription-required`; sem sessão, `401`.

#### Scenario: Pré-visualização gratuita
- **WHEN** um visitante sem conta abre a primeira lição de um curso
- **THEN** recebe o conteúdo da lição

#### Scenario: Lição paga sem assinatura
- **WHEN** um utilizador autenticado sem assinatura abre a segunda lição
- **THEN** a API devolve `403` `subscription-required` e o conteúdo não é enviado

### Requirement: Mudança de acesso imediata
Depois de uma sincronização que altera o estado da assinatura, o pedido seguinte do utilizador MUST reflectir o novo acesso, sem depender de nova sessão.

#### Scenario: Cancelamento efectivo durante a sessão
- **WHEN** a assinatura passa a `canceled` enquanto o utilizador tem sessão aberta
- **THEN** o pedido seguinte a uma lição paga devolve `403`
