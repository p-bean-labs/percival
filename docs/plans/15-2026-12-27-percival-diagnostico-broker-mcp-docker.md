# Percival 15 — Diagnosticar a ausência do broker MCP Docker

**Data** 2026-12-27 · **Estado** aceite local registrado · **Alvo inicial** distribuição Docker Linux x86-64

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

### Ajustes de execução após o Plano 14

- Rodar os testes em checkout gravável e usar diretório temporário fora da árvore de um
  repositório Git ancestral. O Plano 14 encontrou interferência de `/tmp/.git` e falhas de
  reconstrução da WebUI no checkout sem permissão de escrita.
- Usar um Engine Linux descartável 28 ou superior para a etapa protegida do instalador.
  O Engine 27.5.1 usado primeiro no Plano 14 falhou no pré-requisito do core. O ensaio
  posterior usou Engine 29.10.1 e Compose 5.8.1. Os casos de broker são cobertos por
  fixtures de API e WebUI, sem depender da qualificação do sidecar nesse Engine.
- Usar estados sintéticos separados para ativação e recusa. Provisionar a senha por PTY
  no mesmo estado efetivo do gateway e conferir a credencial local antes do login HTTP.
  No caso recusado, distinguir a preparação dos binds pelo instalador da inicialização
  do workspace pelo produto. Verificar ausência de inicialização, KG e gateway.
- Registrar a combinação exata e os resultados por camada. A etapa protegida após
  aquisição admite imagem OCI local, com ID de configuração e referência OCI
  identificados. O bootstrap público completo exige o bundle atestado e a imagem
  no registry. A ficha de distribuição e o smoke por digest ficam para essa combinação,
  após autorização de release. Reusar evidência do Plano 14 apenas quando as entradas
  e o contrato verificado coincidirem.

- [x] **3.1 · Validar API e UI com fixtures.** Testar distribuição padrão sem token, perfil sem expectativa
  declarada, perfil com sidecar previsto e token ausente, validação local recusada, recusa
  pelo broker, transporte indisponível, resposta sem prontidão e resposta autenticada de broker
  pronto, inclusive em receita sem sidecar.
  Preservar a visibilidade dos servidores salvos e os controles de autenticação e autorização.
  Uma fixture de broker pronto prova
  a reação da UI e da API. [Testes do token](../../tests/mcp_docker/test_broker_token.py) ·
  [Testes da rota](../../tests/mcp_docker/test_routes.py) ·
  [Testes da WebUI](../../webui/src/tests/mcp-containers.test.tsx) ·
  [Contrato de compatibilidade](../../.agent/review-guide.md)
- [x] **3.1 · Cruzar cliente e host de revisões distintas do protocolo suportado.**
- [x] **3.2 · Ensaiar a etapa protegida da instalação candidata.** Provar ativação do core sem token e orientação
  correspondente no painel. Provar que um token localmente inválido causa recusa antes de
  inicializar o workspace ou KG, preservando bytes e permissões do arquivo. Exercitar
  retomada ou rollback em fixture. Reusar os resultados
  anteriores das regras de UID/GID onde a regra e as entradas forem as mesmas. Identificar a
  combinação no registro de candidata do
  [Plano 14](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-3--aceite-e-evidência)
  quando o artefato for compartilhado.
- [x] **3.2 · Verificar rollback com Engine real em ambiente descartável.**
- [ ] **3.3 · Homologar a distribuição após autorização de release.** Por decisão de
  Bill em 2026-12-27, adiar o bootstrap público completo, o pull anônimo pelo digest
  de registry e o smoke em ambiente limpo até haver autorização de release, bundle
  atestado e imagem publicada. Registrar os resultados na ficha canônica da candidata.

### Evidência local — 2026-12-27

- Produto `528f3993a0499c7dc81ad5ce93682f40ca6e2306`, IaC
  `4ff08afee8ceeccdab6296813731be7dc1662626` e SPA KG
  `1583afea2f767247a36592c7e887eb56386fc8e2`. A imagem local 0.2.3
  `linux/amd64` foi construída do SHA do produto. Configuração OCI
  `sha256:17d0a2315eee041081b7ae6f8851c47c577432e3433b1c235743402de3a416d0`,
  índice OCI local
  `sha256:cc7bad5f1c54be5448da230f2abf2106a38286492695a639aaa27b05d1ccb4b2`.
  O manifesto dos assets da WebUI servido pela candidata tem SHA-256
  `aff117378bb9858c6380c3876444d4e46ceccc5460161dbc7861732273fa455f`.
- API e UI: 187 testes MCP Docker, 16 de contrato WebUI e 49 de painel e
  compatibilidade passaram. A rota cobre os estados de 3.1, visibilidade do
  estado salvo, autenticação e autorização das mutações. O painel cobre a
  orientação para ausência esperada, o banner de falha sem a declaração e
  o broker pronto simulado. A cobertura de compatibilidade usa fixtures do
  protocolo 1 (`webui.core.v1`). O ensaio abaixo cobre também a listagem
  autenticada entre duas revisões em execução.
- Ativação: a etapa protegida com a imagem local e Compose 5.8.1 no Engine
  29.10.1 descartável informou `broker-expectation=no-sidecar token=token-missing`.
  A credencial foi provisionada por PTY, a checagem local do instalador reportou
  `credential=usable` e o registro terminou em `activated`. A listagem sem
  autenticação e a senha incorreta retornaram 401. Login, bootstrap e listagem
  autenticada retornaram 200. A listagem informou `no-sidecar` e `token-missing`.
  A orientação visual correspondente foi verificada no teste do painel.
- Recusa: a mesma combinação, em outro Engine descartável para respeitar a
  identidade de instalação por daemon, terminou em `refused` no estágio
  `state`, com `token=check-failed` e motivo `token-invalid`. Bytes, modo, UID
  e GID do token permaneceram iguais. Configuração, workspace interno do
  produto e container do gateway continuaram ausentes. O bind externo de
  trabalho foi preparado como previsto antes da checagem.
- Retomada e rollback: três fixtures da IaC passaram, incluindo retomada após
  interrupção da inicialização e recuperação do deployment anterior após
  recusa de token durante atualização. A combinação acima é distinta da
  candidata do Plano 14.

### Compatibilidade e rollback em Engine descartável

- Os módulos de API dos clientes `d570fc9f` e `528f3993` foram compilados
  separadamente e executados em Node contra os gateways das respectivas imagens
  locais. Ambos os gateways anunciaram protocolo 1 e `webui.core.v1` no
  bootstrap. A listagem autenticada retornou 200 nas quatro combinações. O
  cliente novo leu o estado do gateway anterior sem `brokerExpectation`. O
  cliente anterior leu o estado do gateway novo com o campo adicional. A
  renderização do painel tem a cobertura de UI registrada acima.
- No Engine Linux 29.10.1 descartável com Compose 5.8.1, a etapa protegida da
  IaC `4ff08af` tentou atualizar a instalação sintética do Plano 14
  (`d570fc9f`, índice OCI local `sha256:97f88704e93be1ccfd437db3179ff68f4d4ab3d3a3f430f6fc383d186c033c2d`)
  para a candidata do Plano 15. O instalador parou o writer, verificou o backup
  de 53 arquivos e recusou o token sintético com `token-invalid`. O rollback
  restaurou o gateway anterior e confirmou sua prontidão. A configuração e
  os bytes, modo, UID e GID do token foram preservados, e o `deployment.lock`
  manteve a referência e o digest anteriores.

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
