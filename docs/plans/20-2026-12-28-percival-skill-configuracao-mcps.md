# Percival 20 — Entregar configuração guiada dos MCPs incluídos

**Data** 2026-12-28 · **Revisão** 2026-12-31 · **Estado** planejado · **Primeiro alvo** WebUI e gateway da instalação padrão

Incluir uma skill nativa que ajuda o cliente a configurar, testar, desativar e reativar Notes,
Khan Calendar, AgentMail e Deep Research. A skill vem na própria imagem e pode ser invocada na
primeira conversa após configurar um provedor para o chat. A área MCP da WebUI funciona
antes dessa escolha. O template `AGENTS.md` ensina como pedir ajuda. O gateway informa o estado
observado de cada integração para que o cliente saiba o que falta antes de tentar usá-la.

O Plano 18 confirma os perfis dos quatro servidores e dá ao gestor o modelo de estado e as
operações. O Plano 19 os provisiona pelo instalador. Usar fixtures dos perfis conferidos na
fase 1 do Plano 18 e o contrato tipado do gestor para desenvolver a WebUI e a skill.
Entregar ambos na imagem de core usada pelo bundle do Plano 19. O aceite integrado usa
as imagens fixadas nesse bundle e a sessão de homologação correspondente. Reusar o empacotamento
de skills do Plano 16 e as configurações autenticadas do gestor.
[Conferência inicial do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-1--verificar-a-execução-e-o-alinhamento-dos-planos-individuais)
· [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md) · [Plano 16](16-2026-12-27-percival-dependencias-skills-docker.md) ·
[Rotas MCP Docker](../../nanobot/webui/settings_routes.py:413)

## Evidência herdada e limites do host

- **Gestor no Engine nativo.** A Fase 4 do Plano 18 comprovou registro pendente
  sem contêiner, persistência de Notes e Khan, leitura autorizada do
  AgentMail e busca e inferência sintéticas do Deep Research. O smoke do Notes
  usou o loop do agente com provedor determinístico. A WebUI local, a
  invocação da skill e a atualização de uma sessão aberta ainda precisam
  ser exercitadas no fluxo deste plano. O reinício isolado do broker
  comprovou a reconciliação ao abrir uma nova conexão do runtime.
  [Evidências da Fase 4](evidencias/plan18-fase4/README.md)
  · [Aceite local](18-2026-12-28-percival-runtime-mcps-incluidos.md#aceite-local-no-engine-nativo--2026-12-31)
- **Fixtures no Omarchy.** A bridge padrão não alcançou a fixture HTTP no
  endereço do host. Recriar os serviços sintéticos em contêineres alcançáveis
  pelos MCPs na mesma rede e usar notas pequenas, pois o corpo HTTP do
  broker tem limite de 64 KiB. A prova de segredos usou o grupo `docker`
  por falta de elevação para criar um GID dedicado. A sessão integrada
  precisa da raiz e do grupo dedicados do Plano 19.
  [Achados da Fase 4](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-4--provar-o-contrato-de-cada-imagem-pelo-gestor)
- **Aceite por plataforma.** A candidata de seis imagens e o ensaio de
  host limpo Ubuntu 24.04 LTS estão pendentes. Falta acesso a um Mac arm64
  e à VM Windows 11 x64. No Desktop Linux sondado, Engine 29.10.2,
  tradução de caminhos e visibilidade efetiva das ACLs impediram a prova
  dos mounts gerenciados. O desenvolvimento da WebUI e da skill pode
  avançar no Engine nativo. Registrar o aceite integrado por alvo
  na mesma rodada da Fase 9 do Plano 19, com o backend e os arquivos
  privados exercitados nessa candidata.
  [Limites do host no Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md#evidência-herdada-e-limites-do-host)

## Fase 1 — Estado e configuração na WebUI

- [ ] **1.1 · Projetar o estado do gestor.** Usar uma projeção do estado do gestor por ID
  estável para a WebUI autenticada e a consulta de leitura da skill no gateway. Incluir nome,
  estado, requisitos pendentes, último teste e motivo acionável quando aplicável. Distinguir
  **Aguardando configuração**, **Pronto**, **Desativado** e **Com problema**. Vincular o último
  teste à revisão exercitada e informar quando a configuração ativa ainda precisa ser testada.
  A projeção do Plano 18 pode retornar `needsRetest=true` após reiniciar um app,
  com intenção habilitada. Mostrar a necessidade de reteste mesmo quando todos
  os parâmetros estão presentes.
  Se a observação estiver indisponível, sinalizar isso e conservar a intenção registrada.
  Negociar a capacidade opcional pelo contrato da WebUI e manter o protocolo base. Se o host
  oferecer a função e ainda não tiver o conjunto oficial, informar que falta provisioná-lo.
  Quando faltar a capacidade, limitar a indisponibilidade à área afetada.
  [Contrato da WebUI](../../nanobot/webui/client_contract.py) · [Guia de compatibilidade](../../.agent/review-guide.md)
- [ ] **1.2 · Oferecer configuração pelo gerenciador existente.** Acrescentar à área MCP a visão
  dos quatro apps, com a ação apropriada a cada estado. Permitir usar o vault e o calendário
  provisionados ou selecionar explicitamente uma raiz existente na máquina do gateway.
  Passar a seleção ao gestor para validar mount, permissões e formato antes de abrir a raiz.
  Para Khan, conferir o layout do workspace, o calendário e o fuso escolhidos antes de
  iniciar o escritor. Para AgentMail, indicar se falta a chave ou o identificador da caixa,
  sem mostrar seus valores. Para Deep Research, oferecer chave de inferência, modelo no
  formato `provider:model` em `INFERENCE_LLM` (padrão `openai:gpt-4o-mini`) e endpoint
  OpenAI-compatible opcional em `INFERENCE_BASE_URL`, exigido quando o perfil de inferência
  selecionado depender de um endpoint explícito. Validar a combinação
  endpoint/modelo conforme o perfil do Plano 18. O perfil inicial usa DuckDuckGo com
  fallback para Yahoo e dispensa credencial de busca. Limitar as entradas ao contrato tipado
  do app. [Configuração do Deep Research](../../../pblabs-mcp-index/servers/deep-research/README.md)
- [ ] **1.3 · Entregar credenciais fora do chat.** Receber a chave e o identificador da caixa
  do AgentMail e a chave do Deep Research em configuração local autenticada e elevada.
  Usar o canal WebSocket autenticado das mutações da WebUI e vincular a ação à sessão, ao
  host, ao ID e à revisão. Ligar o formulário à operação restrita da fase 3 do Plano 18.
  O gestor persiste referências e monta os arquivos individuais em leitura com
  `AGENTMAIL_API_KEY_FILE`, `AGENTMAIL_INBOX_ID_FILE` e `INFERENCE_API_KEY_FILE`.
  Usar a raiz gerenciada dedicada provisionada pelo Plano 19, fora do estado protegido,
  do workspace e dos mounts de tools. No perfil nativo, a restrição de travessia
  depende dos diretórios `0710` e do grupo dedicado. Os arquivos `0444` dão
  leitura ao UID do app via bind. Validar
  o acesso efetivo também no backend Desktop da candidata.
  Implementar no gestor a troca recuperável de credenciais com CAS nas revisões do
  gestor e do servidor. Aplicar os campos da nova configuração em conjunto,
  preservando arquivos, referências e intenção da revisão utilizável até o resultado
  do teste. Restaurá-los se a ativação falhar e permitir recuperação após interrupção.
  O Plano 18 provou a restauração pelo gestor com reaplicação do segredo anterior.
  A operação atual grava cada campo no mesmo destino e exige teste separado.
  Mostrar a falha da tentativa com o estado observado da revisão efetiva. Verificar com
  valores sintéticos que status, respostas, exportações, auditoria, logs, workspace,
  contexto do agente e transcripts ficam livres de valores secretos e caminhos privados
  de credenciais.
- [ ] **1.4 · Confirmar disponibilidade e desativação.** Usar as operações autorizadas do
  gestor para testar, salvar, ativar e desativar. Confirmar **Pronto** após `initialize`,
  `tools/list` e a chamada MCP aplicável. Para Notes e Khan, usar leitura de fixture.
  Para AgentMail, verificar status e leitura segura da caixa com serviços sintéticos
  e reusar a leitura autorizada no provedor nas condições do Plano 18. A chave inválida
  derrubou o startup antes da leitura e chegou ao gestor como falha sanitizada de
  transporte. Distinguir rejeição de credencial, indisponibilidade do provedor e
  falha de configuração quando o gestor tiver evidência para o diagnóstico.
  Para Deep Research, exigir busca e inferência no pipeline com serviços sintéticos.
  Usar os prazos da Fase 4, incluindo `initialize` de 120 s e operação HTTP
  de probe/ativação de até 300 s para AgentMail, e mostrar o teste em andamento
  até o resultado do gestor. Ao desativar,
  atualizar a listagem e retirar as ferramentas da sessão já aberta. Preservar dados e
  referências de credenciais. Para retestar um app ativo, explicitar a interrupção
  e usar a transição autorizada de desativar e testar, pois `test_official` exige o
  app inativo. Para reativar, exigir teste válido da revisão corrente antes de
  voltar a expor as ferramentas. No Khan, aferir a parada gerenciada por SIGTERM.
  [Gerenciador](../../nanobot/mcp_docker/service.py) · [Projeção das ferramentas](../../nanobot/agent/tools/mcp.py)

## Fase 2 — Skill nativa e template

- [ ] **2.1 · Empacotar a skill de configuração.** Incluir uma skill nativa com instruções
  suficientes na própria imagem. Cobrir pedidos comuns como “quais integrações estão prontas?”,
  “configure minha caixa de e-mail” e “desative o Deep Research”. Consultar o estado pelo
  gateway e encaminhar à ação autenticada correspondente. A skill orienta a ação e pode ler
  o status autorizado. O usuário confirma as mutações no gerenciador, sob a sessão com
  elevação. A skill encaminha o usuário à WebUI para informar segredos. A consulta de status
  usa a projeção redigida do gateway e funciona com todos os MCPs pendentes ou desativados.
  A skill deve conter as instruções necessárias na imagem de distribuição. Verificar
  carregamento e invocação com e sem nome explícito.
  [Carregador de skills](../../nanobot/agent/skills.py) ·
  [Empacotamento](../../pyproject.toml:145) · [Skill operacional de referência](../../nanobot/skills/mcp-docker-operations/SKILL.md)
- [ ] **2.2 · Atualizar o template `AGENTS.md`.** Nomear os quatro servidores, explicar como
  acionar a skill e orientar o agente a informar uma pendência que afete o pedido. Manter as
  instruções de projeto existentes e o sincronizador que cria apenas arquivos ausentes.
  Usar a orientação permanente das capacidades do agente e o estado efetivo da sessão vindos
  do gateway. Assim o aviso também funciona quando o template padrão é omitido ou o projeto
  usa um `AGENTS.md` próprio. [Template](../../nanobot/templates/AGENTS.md) ·
  [Capacidades no contexto](../../nanobot/templates/agent/capabilities.md) ·
  [Contexto do agente](../../nanobot/agent/context.py:237) · [Sincronizador](../../nanobot/utils/helpers.py:967)
- [ ] **2.3 · Apresentar a próxima ação ao cliente.** Mostrar as pendências relevantes no
  primeiro acesso à WebUI e quando o cliente pede uma tarefa que depende da integração.
  Diferenciar a configuração que falta de um servidor desativado por escolha. Encaminhar
  para a ativação sob demanda, com autenticação, e evitar avisos repetidos em conversas sem
  relação com aquela integração. A configuração direta na WebUI deve funcionar para quem ainda
  não configurou o provedor do agente. [Guia da WebUI](../use/webui.md)

## Fase 3 — Aceite pelo fluxo real do cliente

- [ ] Na sessão por alvo da Fase 9 do Plano 19, abrir a WebUI da instalação nova e
  comprovar a skill presente no core, Notes e Khan prontos e os dois serviços externos
  pendentes sem contêiner. Configurar um deles pela
  WebUI antes de escolher um provedor para o agente. Depois de configurar um provedor de teste
  para o chat, configurar o outro pela orientação da skill. Usar os serviços sintéticos e os
  casos de falha do Plano 18. Exercitar uma troca de credencial inválida após uma ativação
  válida e conferir o retorno automático à configuração utilizável pela mesma
  ação, mantendo a sessão e o estado efetivo coerentes. No Deep Research, conferir
  a seleção do modelo padrão e validar uma combinação customizada de endpoint e modelo em fixture.
  Confirmar no chat que o aviso muda quando a integração fica pronta.
- [ ] Em fixtures de Notes e Khan, selecionar explicitamente raízes existentes válidas,
  conferir que o gestor abre os dados preservados e provar a recusa de raiz incompatível ou
  sem permissão. Pedir a desativação em uma sessão já aberta. Confirmar a ação autenticada,
  conferir o encerramento do contêiner, a retirada das tools e a preservação dos dados.
  Reusar a prova da mesma candidata no Plano 19 para restart, reexecução e atualização.
  Conferir que a escolha se mantém e que a reativação explícita devolve o serviço após o teste
  de prontidão.
- [ ] Verificar o template original, o `AGENTS.md` próprio e um projeto selecionado. Exercitar
  as recusas para sessão sem elevação, revisão obsoleta e tentativa de entrega de credencial
  fora do canal local autorizado. Testar cliente atual e gateway atual, cliente anterior
  compatível contra gateway novo e cliente novo contra gateway compatível sem a capacidade,
  verificando bootstrap, leitura e mutação. Conferir a retomada da sessão depois de reinício
  do host e que uma resposta atrasada de outro host não muda o estado selecionado nem permite
  salvar segredos nele. Conferir que os controles restantes continuam utilizáveis.
  Registrar os resultados da WebUI, do agente e do gestor por caso. Referenciar a mesma prova
  na ficha de homologação do Plano 19 quando a candidata exata for a mesma.
