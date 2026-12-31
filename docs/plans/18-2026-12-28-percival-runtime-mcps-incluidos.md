# Percival 18 — Preparar o runtime e as imagens dos MCPs incluídos

**Data** 2026-12-28 · **Revisão** 2026-12-31 · **Estado** imagens de origem homologadas, integração planejada · **Primeiro alvo** Linux x86-64

Preparar Notes, Khan Calendar, AgentMail e Deep Research para a instalação padrão do Percival.
O gestor nativo registra os quatro servidores. Notes e Khan iniciam com dados locais novos.
AgentMail e Deep Research permanecem instalados e aguardam configuração até poderem ser ativados.
O [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md) integra as imagens ao instalador
e o [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md) entrega a experiência do cliente.

O instalador público exige backend Linux e Engine a partir de 28.0.0. O broker suporta servidor
27.x e o override de 29.x é restrito a fixtures. A combinação para a distribuição depende da
qualificação da fase 2. A release do Percival fixa os quatro MCPs no bundle atestado. O índice
fornece metadados candidatos para a conferência e tem um fluxo próprio de descoberta e promoção.
[Plano 15](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md#extensão-futura-da-distribuição)
· [Contrato do gestor](../mcp-manager-contract.md) · [Plano 3 da IaC](../../../positronic-bean-IaC/docs/plans/03-loja-mcp-docker-hub.md)
· [Plano 4 da IaC](../../../positronic-bean-IaC/docs/plans/04-percival-mcp-agentico.md)

## Fase 1 — Verificar a execução e o alinhamento dos planos individuais

Os quatro projetos publicaram as imagens oficiais no Docker Hub pelo workflow compartilhado
disparado por tag Git. As fichas registram pull anônimo por digest em Engine Linux 29.10.1
descartável, sem cache, e a homologação direta para `linux/amd64`. Essa evidência serve de
base para a qualificação do broker e do gestor. A homologação do bundle inclui as provas
gerenciadas e os ensaios do instalador.

- [x] **1.1 · Conferir as entregas de origem.** Versão, origem, ID, nome MCP, plataforma e
  digest das fichas conferem com os metadados candidatos do índice. As fichas são a referência
  para o SHA de origem, a receita, as evidências e o pin `repo:tag@sha256:…` de aquisição. O
  índice usa `repo@sha256:…`. O digest OCI e o ID da configuração são campos distintos, inclusive
  em Engines cujo armazenamento apresenta o digest do manifesto como image ID.

  | Servidor e plano individual | ID estável | Ficha de origem | Reconciliação no índice |
  | --- | --- | --- | --- |
  | [Notes](../../../percival-notes-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md) | `pblabs.percival-notes` | [0.1.5](../../../percival-notes-mcp/docs/plans/ficha-notes-0.1.5.md) | `b643578` |
  | [Khan Calendar](../../../percival-khan-calendar/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md) | `pblabs.percival-khan-calendar` | [0.4.4](../../../percival-khan-calendar/docs/plans/ficha-khan-calendar-0.4.4.md) | `6c34aac` |
  | [AgentMail](../../../percival-agentmail-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md) | `pblabs.percival-agentmail` | [0.5.1](../../../percival-agentmail-mcp/docs/plans/ficha-agentmail-0.5.1.md) | `0cd5273` |
  | [Deep Research](../../../percival-deep-research/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md) | `pblabs.percival-deep-research` | [3.1.2](../../../percival-deep-research/docs/plans/ficha-percival-deep-research-3.1.2.md) | `d646a78` |

  As quatro entradas estão em `manifest-approved`, sem `approved_release`, e o catálogo
  gerado está vazio. As observações de lifecycle existentes são diretas ou históricas.
  Usar os drafts para conferir os perfis do bundle. A promoção na loja segue os Planos 3 e 4
  da IaC. [Índice PBLabs](../../../pblabs-mcp-index/README.md)

- [ ] **1.2 · Consolidar as evidências das quatro imagens exatas.** Reusar a procedência, o SBOM,
  os scans e as provas de pull anônimo, `initialize`, `tools/list` e chamada segura conforme o
  digest e o perfil exercitados. Para Deep Research `3.1.2`, a ficha registra os jobs de release
  bem-sucedidos, a atestação e a prova direta. Registrar a lacuna do SBOM, do manifesto de
  build e dos relatórios originais e recuperar os artefatos do run se estiverem disponíveis.
  O scan complementar e o VEX v3 cobrem o digest publicado e têm evidência própria.
  [Lacuna do run](../../../percival-deep-research/docs/plans/evidencias/percival-deep-research-3.1.2/artefatos-indisponiveis.md)
  · [Registro F3](../../../pblabs-mcp-index/docs/f3-tracker.md#percival-deep-research--312-published-digest-a5bc2bcb)
- [ ] **1.3 · Fechar o contrato de integração.** Usar os perfis da fase 4 e o contrato da IaC
  para fechar os controles e orçamentos que o broker e o gestor aplicarão. Preservar o nome
  MCP externo (`mcp_name`) e os nomes de servidores existentes ao associar o ID interno.
  As quatro referências são as primeiras releases públicas nos respectivos repositórios
  Docker Hub. Os ensaios com imagens locais anteriores orientam a recuperação onde aplicáveis.
  O Plano 19 ensaia retorno à composição anterior, inclusive quando ela ainda não incluía os
  MCPs. [Contrato do app da IaC](../../../positronic-bean-IaC/docs/mcp-app-contract.md)
- [ ] **1.4 · Entregar os pins e perfis ao Plano 19.** Usar os quatro digests das fichas e
  resolver no repositório responsável qualquer divergência de imagem, perfil ou metadados
  que impeça a integração. Usar a base documentada para qualificar o runtime. Fechar a
  conferência antes de fixar a composição candidata e reavaliar a evidência afetada se
  mudar um digest ou perfil.

## Fase 2 — Qualificar o broker na distribuição

- [ ] **2.1 · Qualificar um Engine comum.** Começar pelo Engine 29.10.1 exercitado em ambiente
  descartável pelo core e pelas receitas diretas. Confirmar a versão candidata do Engine e
  do cliente Docker do broker.
  Cobrir startup, verificação de identidade do daemon e dos containers, binds e UID/GID,
  limites de recursos, uso das imagens já adquiridas, reinício e encerramento durante uma
  chamada MCP. Usar o resultado para definir as versões aceitas no código e no preflight do
  instalador. Conservar a cobertura do perfil 27.x existente e a recusa de versões fora da
  matriz. O override continua restrito à fixture. [Gate do broker](../../nanobot/mcp_docker/broker.py:159)
- [ ] **2.2 · Fechar o perfil efetivo.** Reusar o broker existente e a topologia gateway + broker.
  Validar loopback autenticado, socket exclusivo do broker, token e grupos, proteção do estado do
  gateway e ausência de portas publicadas nos MCPs stdio. Usar `mounts: []` com binds de app
  específicos. Criar diretórios de app fora da raiz protegida pelo broker. Declarar rede
  `none` para Notes e Khan Calendar e `bridge` para AgentMail e Deep Research, com o egress
  necessário a cada perfil. Distinguir os resultados de conformance offline, dos doubles em
  rede isolada e de chamadas a provedores autorizadas. Registrar as restrições de saída
  efetivamente aplicadas.
  Confirmar stdin aberto, stdout reservado ao JSON-RPC, stderr sanitizado, ausência de TTY e
  healthcheck HTTP e um único init. Reusar o suporte do broker a init, remoção de capabilities
  e `no-new-privileges`. Implementar os controles tipados de raiz somente leitura, tmpfs
  privado de 64 MiB em `/tmp` com `noexec,nosuid,nodev`, limites de processos e prazos de
  startup e parada conforme cada ficha. Verificar os controles efetivos na criação e no
  reaproveitamento de contêineres. Registrar o perfil no contrato do bundle, com política
  independente do broker para qualquer ampliação de acesso ou de teto de recursos.
  [Overlay do broker](../../docker-compose.mcp-broker.yml) · [Política de mounts](../../nanobot/mcp_docker/mount_policy.py)
- [ ] **2.3 · Preparar a imagem do broker.** Aplicar o fluxo de imagem do Percival ao broker
  candidato, com revisão de origem, versão, plataforma, SBOM, scan, digest OCI e prova de pull
  anônimo após publicação autorizada. Usar a combinação broker/gateway qualificada no Plano 19.
  [Distribuição do produto](../releasing.md) · [Contrato de runtime](../agent-runtime-contract.md)

## Fase 3 — Provisionamento e lifecycle no gestor

- [ ] **3.1 · Registrar o conjunto oficial.** Acrescentar uma operação tipada ao caminho de
  provisionamento do gestor que valide a composição entregue pelo instalador e aceite somente
  os IDs e pins oficiais daquela release. O Plano 19 define a entrega da composição em entrada
  protegida contra escrita do workspace e da sessão do agente. Reusar CAS, journal, rótulos
  Docker e auditoria. Revalidar o pedido vinculado à instalação e aplicar a política do broker
  provisionada pelo instalador. O instalador adquire e verifica os pins para o daemon escolhido.
  O gestor revalida a identidade local e o broker cria os contêineres com `--pull=never`.
  Nas instalações novas, inicializar o schema 2 para binds de app. Nas existentes, reusar
  a migração explícita com backup, CAS e confirmação quando aplicável.
  Vincular a confirmação à instalação e à revisão migrada. Se um ID estiver associado a outro
  servidor ou dono, informar o conflito e preservar o registro.
  [Serviço do gestor](../../nanobot/mcp_docker/service.py) · [Modelo persistido](../../nanobot/mcp_docker/contracts.py)
- [ ] **3.2 · Registrar e ativar em etapas distintas.** Permitir que um servidor adquirido seja
  registrado sem tentativa de startup enquanto faltar configuração. Validar os mounts e a
  conectividade antes de publicar suas ferramentas. Distinguir **Aguardando configuração**
  (faltam requisitos), **Pronto** (teste de uso passou), **Desativado** (escolha persistida)
  e **Com problema** (falha de operação ou validação). Manter o status do último teste separado
  da intenção de ativar. A projeção do Plano 20 combina intenção e observação do broker e omite
  credenciais, valores de ambiente e caminhos privados.
- [ ] **3.3 · Configurar, testar e desativar.** Reusar transições autorizadas do gestor para
  aplicar parâmetros tipados, testar e ativar. Ligar a desativação à remoção das ferramentas do
  runtime e ao encerramento do contêiner. Aplicar os prazos por app, com EOF quando previsto,
  SIGTERM e escalonamento limitado. Observar saída durante uma chamada e registrar o resultado
  antes de afirmar que houve encerramento gracioso. Persistir a escolha separadamente de falhas de
  startup ou credenciais faltantes. Preservar configuração, dados e referência de imagem ao
  desativar. Para reativar, testar novamente a configuração aplicável. Para substituir um pin
  oficial, aplicar a composição verificada, com CAS, classificação de mudança e recuperação.
  Manter a preferência pela desativação durante troca de imagem e reinício do gateway.
- [ ] **3.4 · Isolar a entrega de segredos.** Definir a fronteira entre a configuração local
  autenticada do Plano 20 e o gestor que armazena referências. Para valores cadastrados na
  WebUI, implementar uma operação restrita a app e campo permitidos, com destino gerado e
  arquivos privados fora dos mounts do workspace e das tools. Manter o caminho já suportado
  de referenciar um arquivo do operador. O broker deve permitir apenas os binds individuais
  autenticados para os destinos declarados, com validação da raiz e acesso somente leitura
  pelo UID efetivo. Provar acesso pelo app e recusa a app ou sessão sem autorização.

## Fase 4 — Provar o contrato de cada imagem pelo gestor

| Servidor | Perfil conferido na fase 1 e prova pelo gestor |
| --- | --- |
| **Notes** | Vincular apenas `/vault` gravável para `65532:65532`, com rede `none` e sem credenciais. Chamar `notes_get_status`, gravar uma nota sintética e reler após recriar e reativar o contêiner. Conferir uma escrita interrompida e o retorno com o vault preservado. Testar SIGTERM com prazo limitado. No digest publicado, SIGINT deixou o processo vivo por 10 s e exigiu SIGTERM. Selecionar um vault existente por escolha explícita. [Perfil direto](../../../percival-notes-mcp/docs/plans/ficha-notes-0.1.5.md#perfil-e-contrato) |
| **Khan Calendar** | Vincular apenas `/data` gravável para `1000:1000`, com rede `none` e sem credenciais. Usar `KHAN_WORKSPACE_DIR=/data`, lock habilitado, um escritor por workspace e manter o calendário e o fuso escolhidos. Usar os defaults homologados `nanobot` e `America/Sao_Paulo` no caso novo. Conferir `khan_get_status`, recriação e persistência de evento sintético. Ensaiar EOF com prazo inicial de 15 s, seguido de SIGTERM com prazo limitado e escalonamento. Reler o estado após uma operação interrompida. [Perfil direto](../../../percival-khan-calendar/docs/plans/ficha-khan-calendar-0.4.4.md#perfil-direto) |
| **AgentMail** | Usar `1000:1000`, bridge com egress ao provedor já no startup e apenas os binds de segredo somente leitura `AGENTMAIL_API_KEY_FILE=/app/.secrets/agentmail_api_key` e `AGENTMAIL_INBOX_ID_FILE=/app/.secrets/agentmail_inbox_id`. Dimensionar `initialize` em toda a cadeia gateway/broker/cliente para três tentativas HTTP, backoff e folga. O prazo curto atual do broker é 18 s. Com timeout HTTP de 30 s, a origem registrou 92,53 s contra o provedor sem resposta. Reservar no mínimo 10 s para parada. Exercitar `mail_get_status`, `mail_get_inbox_info`, configuração ausente, falha sanitizada e retorno à revisão anterior. [Perfil direto](../../../percival-agentmail-mcp/docs/plans/ficha-agentmail-0.5.1.md#perfil-direto) |
| **Deep Research** | Usar `1000:1000`, bridge com egress para o endpoint de inferência, DuckDuckGo, Yahoo no fallback e páginas fonte. Configurar somente o bind de segredo `INFERENCE_API_KEY_FILE=/app/.secrets/inference_api_key` em leitura. Validar `INFERENCE_BASE_URL` quando aplicável e `INFERENCE_LLM` (padrão `openai:gpt-4o-mini`) por chamada de pesquisa em fixture. Os relatórios retornam como texto, os logs vão a stderr e sessão, contexto e cache ficam em memória. Acompanhar os limites e as provas abaixo. [Perfil direto](../../../percival-deep-research/docs/plans/ficha-percival-deep-research-3.1.2.md#perfil-direto-homologado) · [Política de rede](../../../percival-deep-research/docs/runtime-profile.md#network-policy) |

- [ ] **Dimensionar Deep Research pelo caminho gerenciado.** Sob tetos de ensaio de 2 GiB e
  256 processos, a origem publicada mediu 918,9 MiB e 76 processos. Uma imagem local anterior
  chegou a 1,150 GiB e 100 tarefas. Conciliar o teto padrão de 1 GiB do broker com a
  carga integrada, incluindo relatórios e leituras em cache miss que criam workers fora do
  limitador compartilhado de três posições. Medir também a serialização das chamadas pelo
  broker. Conferir os 30 s de fila e 90 s por worker dentro dos orçamentos de 150 s do broker,
  180 s do wrapper e 190 s da leitura HTTP, com margem para criação e coleta do worker e
  serialização. Provar busca, pesquisa, fontes, contexto e relatório com dados sintéticos.
  Verificar timeout e cancelamento com coleta do worker e recuperação na chamada seguinte.
  Partir da parada em 10 s com SIGTERM usada na origem e medir durante chamada ativa. No
  digest publicado, SIGTERM encerrou o processo e SIGINT deixou o contêiner rodando.
  [Medições e lifecycle](../../../percival-deep-research/docs/plans/ficha-percival-deep-research-3.1.2.md#limites-orçamento-e-parada)

- [ ] **4.1 · Exercitar os quatro perfis no Percival.** Usar os digests conferidos na fase 1
  com o broker qualificado na fase 2. Verificar `initialize`, `tools/list` e os testes da tabela
  pelo caminho do gestor, registrando os controles efetivos de cada container. Usar as operações
  da fase 3 para provar registro pendente sem contêiner, entrega de segredos, ativação,
  desativação, reativação e recuperação. Para AgentMail, reusar a leitura de origem no
  provedor real, sem envio, autorizada por Bill com a caixa existente do Positronic.
  Verificar entrega e lifecycle pelo gestor em fixture. Se o perfil integrado mudar as
  condições da prova com o provedor, registrar a validação complementar antes de homologar
  a ativação pública. Para Deep Research, a prova gerenciada do pipeline usa serviços
  sintéticos. Qualquer ensaio com provedor real requer opt-in específico. Registrar as
  observações de lifecycle por digest e perfil para futura reconciliação com as fichas e o
  índice. Entregar ao Plano 19 as evidências de integração e os casos aplicáveis de
  migração, atualização e recuperação.

## Fase 5 — Qualificar o runtime em Docker Desktop

- [ ] **5.1 · Entregar a matriz que o instalador usa.** Para Linux x86-64, macOS Apple Silicon
  e Windows 11 x64, registrar SO e arquitetura do host, Engine, Compose, backend, versão do
  Desktop quando aplicável e plataforma OCI de cada uma das seis imagens. No macOS Apple Silicon,
  partir das mesmas imagens `linux/amd64` do primeiro lote e provar execução emulada do conjunto.
  Anotar backend e configuração de emulação disponíveis no host ensaiado. Uma oferta
  `linux/arm64` nativa posterior precisa de build, publicação e smoke das seis imagens nessa
  plataforma e de evidência do perfil integrado.
  No Windows, qualificar o Desktop local com backend WSL 2 e containers Linux. Usar a versão
  real do daemon para aplicar o gate do broker. Entregar a combinação candidata para implementar
  e ensaiar a preparação do host. Habilitar a oferta pública de instalação automática do Docker
  para o perfil que concluir a fase 9 do Plano 19.
  [Decisão multiplataforma da IaC](../../../positronic-bean-IaC/docs/decisions/2026-12-06-user-machine-install-and-percival-docker-installer.md)
- [ ] **5.2 · Provar o contrato no Desktop local.** Conferir o vínculo entre o contexto escolhido
  no host e o socket Linux montado só no broker. Distinguir os caminhos do cliente no host
  dos que o daemon e o inventário de mounts do broker efetivamente veem na VM. Validar a
  correspondência para o compartilhamento configurado, inclusive ACLs, aliases e recusa de
  caminho protegido. Ensaiar token, identidade do daemon, limites, loopback do gateway e acesso
  aos binds com os UIDs dos apps. Manter as proteções de mounts no perfil Desktop. Verificar
  Notes e Khan com escrita e persistência em raízes descartáveis e confirmar as pendências dos
  dois serviços externos na instalação limpa. Após configuração de teste pelo Plano 20, provar
  também o acesso pelos arquivos privados e as chamadas seguras de AgentMail e Deep Research.
  Após reiniciar o Desktop, conferir os dados e as escolhas de ativação e desativação.
  [Contrato do gestor](../mcp-manager-contract.md) · [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md)
  · [Bind mounts no Docker Desktop](https://docs.docker.com/engine/storage/bind-mounts/)
- [ ] **5.3 · Usar a sessão de ponta a ponta do instalador.** Preparar casos e fixtures de runtime
  antes da sessão real. Para cada host Desktop, colher a evidência desta fase na mesma rodada em
  que se prepara o host e se homologa a candidata do Plano 19. Vincular os resultados ao asset,
  à composição e ao backend efetivos na ficha canônica da IaC. Usar os ensaios sem Desktop para
  comprovar apenas os contratos que eles exercitam. Uma falha de plataforma, compartilhamento
  ou socket deve aparecer como incompatibilidade acionável.
  [Homologação conjunta](19-2026-12-28-percival-instalador-mcps-incluidos.md#fase-9--homologação-por-sistema)

## Aceite do plano

- [ ] A conferência inicial registra a execução e o alinhamento dos quatro planos individuais,
  com os mesmos digests homologados na origem e entregues ao Plano 19.
- [ ] Um Engine aceito pelo novo perfil inicia gateway e broker, exercita o protocolo stdio dos
  quatro MCPs e aplica mounts, rede, recursos e ownership esperados. A auth do broker e a
  recusa de um mount protegido são observadas em fixture. O smoke de leitura do Notes passa pelo
  loop de prompts do agente e a persistência de Notes e Khan sobrevive à recriação.
- [ ] As imagens incluídas têm evidência ligada ao digest de origem e provas de integração
  vinculadas ao bundle candidato antes de anunciá-lo como homologado. O gestor
  demonstra registro sem credenciais, ativação após configurá-las, erro rastreável, desativação,
  reativação e respeito à configuração existente na reexecução. A integração usa fixtures
  e dados sintéticos. A prova de origem do AgentMail com caixa existente fica vinculada à
  autorização e ao resultado sanitizado da ficha.
- [ ] Executar os gates afetados do produto, broker e dos projetos MCP, com os resultados ligados
  à revisão e às imagens testadas. Reusar as evidências aplicáveis dos Planos 3 e 4 da IaC e
  entregar ao Plano 19 a matriz, os digests e os casos de upgrade e recuperação.
- [ ] Fechar a qualificação do runtime por alvo Desktop com a evidência da fase 5 e da sessão
  correspondente do Plano 19. Registrar o estado de cada host na matriz da candidata.
