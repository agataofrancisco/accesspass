# Spec Delta

## Purpose

Permitir que cada pessoa tenha uma conta segura à qual ficam associados o cliente no Stripe, a assinatura e o acesso aos cursos.

## ADDED Requirements

### Requirement: Registo
`POST /api/v1/auth/register` SHALL criar uma conta com `email` válido (normalizado em minúsculas) e `password` com 10 a 128 caracteres. O email MUST ser único. A password MUST ser guardada apenas como hash com um algoritmo de derivação lento e sal, e MUST NOT aparecer em logs nem em respostas.

#### Scenario: Email repetido
- **WHEN** alguém tenta registar `Ana@Exemplo.pt` e já existe `ana@exemplo.pt`
- **THEN** a API devolve `409` com `type` `email-taken` e não cria conta

#### Scenario: Password curta
- **WHEN** a password tem 9 caracteres
- **THEN** a API devolve `422` indicando o campo `password`

### Requirement: Login e sessão
`POST /api/v1/auth/login` SHALL validar as credenciais e criar uma sessão num cookie `HttpOnly`, `SameSite=Lax` e `Secure` fora do ambiente local, com expiração. Credenciais erradas MUST devolver `401` com a mesma mensagem para email inexistente e password errada. `POST /api/v1/auth/logout` SHALL terminar a sessão.

#### Scenario: Password errada
- **WHEN** um utilizador existente envia a password errada
- **THEN** a API devolve `401` com `type` `invalid-credentials`, igual ao caso de email inexistente

### Requirement: Limitação de tentativas
O login MUST limitar tentativas falhadas por email e por endereço IP (por omissão 5 em 15 minutos), devolvendo `429` com `Retry-After` quando o limite é excedido.

#### Scenario: Ataque de força bruta
- **WHEN** chegam 6 tentativas falhadas para o mesmo email em 2 minutos
- **THEN** a sexta recebe `429` e o evento fica registado sem a password

### Requirement: Perfil com estado da assinatura
`GET /api/v1/me` SHALL devolver o email, o plano actual, o estado da assinatura, a data de fim do período, se o cancelamento está agendado e se o utilizador tem acesso neste momento.

#### Scenario: Utilizador sem assinatura
- **WHEN** um utilizador recém-registado chama `/me`
- **THEN** recebe `subscription: null` e `has_access: false`

### Requirement: Papéis
Cada conta SHALL ter o papel `member` ou `admin`. O registo público MUST criar sempre `member`; o papel `admin` só SHALL ser atribuído por comando de administração ou pelo seed de demonstração. Operações administrativas (métricas, revisão de assinaturas duplicadas, eventos `dead`, reconciliação manual) MUST exigir `admin`.

#### Scenario: Registo a pedir papel de administrador
- **WHEN** um pedido de registo inclui `role: "admin"`
- **THEN** a API devolve `422` e nenhuma conta é criada

### Requirement: Protecção contra pedidos forjados
Operações que alteram estado com sessão por cookie MUST exigir um token anti-CSRF ou a verificação da origem do pedido.

#### Scenario: Pedido de outro site
- **WHEN** um pedido `POST /api/v1/subscription/cancel` chega com cookie válido mas de uma origem não permitida
- **THEN** a API devolve `403` e a assinatura não muda
