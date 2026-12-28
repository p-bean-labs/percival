# Percival 15 — Diagnosticar a ausência do broker MCP Docker

**Data** 2026-12-27 · **Estado** proposto · **Alvo inicial** distribuição Docker Linux x86-64

O perfil publicado permite ativar o gateway sem broker. Nesse caso, a WebUI exibe o mesmo banner
acionado em falhas de implantação. Esta entrega torna a ausência prevista reconhecível, mantém
acionáveis as falhas reais e conserva o acesso às definições já salvas.
[Issue confirmada](../issues/2026-12-27-instalador-broker-mcp-docker-ausente.md) ·
[Decisão do Plano 11](closed/11-2026-12-13-percival-broker-token-install.md#decisões-e-limites) ·
[Ordem de execução](14-2026-12-27-percival-inicializacao-memoria-nativa.md#ordem-de-execução)

## Fase 1 — Sinalizar o perfil efetivo no gateway

- [x] **1.1 · Definir a origem da expectativa do broker.** Usar informação explícita da receita do
  gateway para reconhecer o perfil publicado sem sidecar e o overlay local que espera um broker.
  Declarar a expectativa nas respectivas fontes da receita. Sem a declaração, a expectativa é
  desconhecida e a interface ainda mostra o resultado observado. Servidores salvos seguem
  visíveis como configuração. Mesmo em receita sem sidecar, um token válido na checagem local
  permite o probe existente. A resposta autenticada com prontidão confirmada prevalece na
  apresentação e pode indicar uma integração externa em funcionamento.
- [x] **1.2 · Expor estados compatíveis.** Acrescentar informação ao payload da listagem sem
  invalidar os estados existentes. Aplicar o rótulo de ausência esperada ao caso
  `token-missing` da receita que declara ausência de sidecar. Distinguir token ausente quando
  o broker é esperado, erro na validação local do arquivo, recusa da credencial pelo broker,
  transporte indisponível, broker respondendo sem prontidão e broker pronto. O diagnóstico
  usa motivos normalizados e preserva a autenticação da lista, o CAS e o consentimento das
  mutações já protegidas.
  [Cliente do broker](../../nanobot/mcp_docker/client.py) ·
  [Serviço](../../nanobot/mcp_docker/service.py) ·
  [Rotas](../../nanobot/webui/settings_routes.py)
- [x] **1.3 · Ajustar MCP containers.** Apresentar o estado do perfil padrão e uma explicação de uso
  junto da configuração salva. Usar o erro acionável quando o sidecar é esperado e o token,
  transporte ou probe falha. Identificar o que é intenção salva e o que foi observado.
  Desabilitar ações dependentes de prontidão enquanto o broker estiver inacessível e preservar
  as permissões de cada sessão.
  [Página MCP containers](../../webui/src/components/McpContainersPage.tsx)

O Compose base do produto declara `PERCIVAL_BROKER_EXPECTATION=no-sidecar` e o overlay local
declara `sidecar`. A lista autenticada expõe essa declaração em `brokerExpectation` e mantém
a observação em `brokerStatus`. A etapa 2.1 aplica a mesma declaração à receita gerada pelo instalador.

## Fase 2 — Alinhar instalador e documentação

- [x] **2.1 · Ajustar a fonte da receita.** Em `positronic-bean-IaC`, declarar a expectativa do
  perfil na receita do gateway e aproveitar o resultado do `check-token` da etapa protegida,
  antes da inicialização do estado. No resumo do instalador, informar a expectativa da receita
  e o resultado da validação local do arquivo. A prontidão observada vem do diagnóstico do
  gateway. Conservar a política do perfil publicado que permite ativação com token ausente
  e recusa a ativação quando a validação local falha. Usar estados normalizados na saída.
  Reusar a apresentação do
  [Plano 14](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-2--instalação-e-p-brain)
  se ambas as entregas alterarem o resumo da instalação.
- [x] **2.2 · Ensinar os perfis suportados.** Atualizar as instruções da distribuição e o guia da
  WebUI para o perfil publicado. Alinhar o guia de implantação e o runbook local ao diretório
  `~/.percival` e ao overlay opt-in de desenvolvimento. Descrever `check-token` como verificação
  local e `doctor` como diagnóstico do broker. Regenerar os artefatos de instalação pela fonte
  IaC no fluxo de candidata. [Guia de implantação](../operate/deployment.md) ·
  [Runbook local](../operations/mcp-docker-local-runbook.md) ·
  [Histórico do fluxo de distribuição](closed/10-2026-12-11-percival-user-machine-install.md)

A IaC `4ff08af` declara `no-sidecar` na receita e apresenta o resultado normalizado do
`check-token` na etapa protegida, antes de inicializar o estado. Os dois instaladores foram
regenerados pelo gerador da IaC e passaram em `--check`. O Compose renderizado confirmou
o perfil com e sem o serviço CLI habilitado. Os testes afetados da IaC tiveram 153 aprovações,
11 skips e três testes de Engine real fora desta execução. O ensaio de instalação da
candidata permanece na Fase 3.

## Fase 3 — Aceite e evidência

- [ ] **3.1 · Validar API e UI.** Testar distribuição padrão sem token, perfil sem expectativa
  declarada, perfil com sidecar previsto e token ausente, validação local recusada, recusa
  pelo broker, transporte indisponível, resposta sem prontidão e resposta autenticada de broker
  pronto, inclusive em receita sem sidecar.
  Preservar a visibilidade dos servidores salvos e os controles de autenticação e autorização.
  Exercitar clientes e hosts de versões suportadas entre si. Uma fixture de broker pronto prova
  a reação da UI e da API. [Testes do token](../../tests/mcp_docker/test_broker_token.py) ·
  [Testes da rota](../../tests/mcp_docker/test_routes.py) ·
  [Testes da WebUI](../../webui/src/tests/mcp-containers.test.tsx) ·
  [Contrato de compatibilidade](../../.agent/review-guide.md)
- [ ] **3.2 · Ensaiar a instalação candidata.** Provar ativação do core sem token e orientação
  correspondente no painel. Provar que um token localmente inválido causa recusa antes de
  preparar o workspace ou inicializar KG, preservando bytes e permissões do arquivo. Exercitar
  retomada ou rollback conforme o caminho que tiver mudado. Reusar os resultados
  anteriores das regras de UID/GID onde a regra e as entradas forem as mesmas. Identificar a
  combinação no registro de candidata do
  [Plano 14](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-3--aceite-e-evidência)
  quando o artefato for compartilhado.

## Extensão futura da distribuição

A inclusão do sidecar depende de uma decisão própria de Bill. O core publicado exige Engine Linux a
partir de 28.0.0, enquanto o broker atual aceita servidor 27.x no perfil suportado. O override para
29.x é descartável. O futuro plano precisa qualificar uma combinação compatível, imagem atestada com
digest fixo, perfil de Compose com o socket Docker exclusivo do broker, token com UID/GID
consistentes e teste de `initialize`, `tools/list` e uma chamada segura por meio do gestor. O
contrato desse perfil e sua aprovação vão determinar quando ele entra na distribuição.
[Overlay local](../../docker-compose.mcp-broker.yml) ·
[Contrato do gestor](../mcp-manager-contract.md) ·
[Stage-2 §8.1](closed/01-2026-10-27-stage-2-remediation-plan.md#81-regras-de-execução-e-fronteiras)
