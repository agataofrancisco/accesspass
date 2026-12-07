# PROMPT 13 — AccessPass: plataforma de assinaturas com pagamentos

> Origem: vídeo "3 Projetos Que Eu Gostaria de Ver no GitHub de um Júnior" (projecto 3). Este briefing reescreve os critérios do vídeo como especificação executável.

## Missão e produto
Uma plataforma de cursos fictícia em que o utilizador paga uma assinatura para ter acesso ao conteúdo. O utilizador escolhe um plano, paga no Stripe em modo de teste (sem dinheiro real) e o sistema liberta o acesso. Parece simples, mas o utilizador pode pagar e fechar o browser logo a seguir: a página de "pagamento concluído" não pode ser a fonte de verdade. A confirmação chega por **webhook**, o backend verifica que veio mesmo do Stripe e só depois actualiza o estado da assinatura.

## Arquitectura técnica obrigatória
- Backend Python/FastAPI com PostgreSQL e migrations; frontend simples (Next.js) com planos, checkout, estado da assinatura e conteúdo protegido.
- Stripe Checkout em modo de teste; nenhum dado de cartão passa pelo nosso servidor.
- Endpoint de webhook que verifica a assinatura do Stripe sobre o corpo bruto e rejeita eventos falsos ou antigos.
- **Idempotência**: o mesmo evento pode chegar 1, 2 ou 10 vezes; o resultado financeiro e o acesso continuam correctos. Guardar o identificador do evento processado com restrição de unicidade, dentro de uma transacção.
- **Ordem não garantida**: os eventos podem chegar fora de ordem; o sistema consulta o estado actual da assinatura no Stripe em vez de assumir que a última notificação recebida é o último acontecimento.
- Tratamento de falhas: Stripe indisponível, base de dados indisponível, webhook perdido (reconciliação periódica).

## Avaliação e aceitação
Testes automatizados para: pagamento aprovado, pagamento recusado, assinatura cancelada, webhook duplicado (incluindo entregas simultâneas), eventos fora de ordem, assinatura inválida, utilizador que fecha o browser antes da página de sucesso, renovação falhada e reconciliação de um webhook perdido. Suite opcional contra o Stripe real em modo de teste com Stripe CLI e test clocks.

## Diferencial para o portefólio
Demonstra ao vivo: um pagamento aprovado que liberta o acesso sem a página de sucesso; o mesmo evento reenviado várias vezes sem efeitos duplicados; eventos entregues fora de ordem sem estado errado. O README explica webhooks, idempotência e ordem de eventos com referência à documentação oficial do Stripe e lista as limitações conhecidas.

## Regras de execução (obrigatórias)
Normas comuns do portefólio: Python 3.12, tipagem verificada com Pyright, Pydantic v2, `.env.example` (nunca credenciais reais), FastAPI com OpenAPI, Ruff, pytest, Alembic, logging estruturado sem PII nem segredos, Dockerfile e `docker-compose.yml`, CI no GitHub Actions, README que permita correr o projecto em poucos minutos, `docs/case-study.md` e `docs/learn/`. Modo DEMO sem conta Stripe nem custos. Só chaves de teste do Stripe. Commits convencionais e compreensíveis.
