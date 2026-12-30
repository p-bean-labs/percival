# Percival 18 — Preparar o runtime e as imagens dos MCPs incluídos

**Data** 2026-12-28 · **Estado** planejado · **Primeiro alvo** Linux x86-64

Preparar Notes, Khan Calendar, AgentMail e Deep Research para a instalação padrão do Percival.
O gestor nativo registra os quatro servidores. Notes e Khan iniciam com dados locais novos.
AgentMail e Deep Research permanecem instalados e aguardam configuração até poderem ser ativados.
O [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md) integra as imagens ao instalador
e o [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md) entrega a experiência do cliente.

O instalador público exige backend Linux e Engine a partir de 28.0.0. O broker suporta servidor
27.x e o override de 29.x tem evidência apenas em ambiente descartável. O catálogo local está vazio.
A integração reaproveita o lifecycle do gestor e a qualificação de imagens prevista na IaC.
O conjunto incluído é determinado pela release do Percival. O índice continua sendo a fonte de
descoberta de outros apps. [Plano 15](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md#extensão-futura-da-distribuição)
· [Contrato do gestor](../mcp-manager-contract.md) · [Plano 3 da IaC](../../../positronic-bean-IaC/docs/plans/03-loja-mcp-docker-hub.md)
· [Plano 4 da IaC](../../../positronic-bean-IaC/docs/plans/04-percival-mcp-agentico.md)

## Fase 1 — Verificar a execução e o alinhamento dos planos individuais

Executar primeiro o trabalho de origem dos quatro MCPs, incluindo os ajustes de cada servidor,
a publicação autorizada no Docker Hub, a homologação individual da imagem publicada e a entrega
da ficha de release e do perfil candidato. A refatoração do Percival começa pela conferência
dessas entregas. A prova de origem usa uma receita Docker independente do gestor e do catálogo.
Os testes pelo gestor e pelo instalador aproveitam o digest já entregue. A promoção na loja
segue o Plano 3 da IaC e pode aproveitar a evidência aplicável da integração.

- [ ] **1.1 · Conferir o que foi entregue em cada repositório.** Verificar os ajustes concluídos,
  a ficha da versão e as evidências do candidato publicado. Usar os quatro planos como origem
  do registro.

  - [Plano individual de AgentMail](../../../percival-agentmail-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md)
  - [Plano individual de Deep Research](../../../percival-deep-research/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md)
  - [Ficha de origem Deep Research 3.1.2](../../../percival-deep-research/docs/plans/ficha-percival-deep-research-3.1.2.md) — digest publicado, perfil direto homologado e evidências sanitizadas; pull anônimo e perfil completo passaram em Engine 29.10.1 descartável sem cache.
  - [Plano individual de Khan Calendar](../../../percival-khan-calendar/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md)
  - [Ficha de origem Khan Calendar 0.4.4](../../../percival-khan-calendar/docs/plans/ficha-khan-calendar-0.4.4.md) — digest publicado, perfil e evidências; pull anônimo e smoke passaram em Engine 29.10.1 descartável sem cache.
  - [Plano individual de Notes](../../../percival-notes-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md)
  - [Ficha de origem Notes 0.1.5](../../../percival-notes-mcp/docs/plans/ficha-notes-0.1.5.md) — digest publicado e homologado em Engine sem cache; metadados candidatos reconciliados no índice local (`b643578`). O Plano 18 qualifica o gestor e entrega o mesmo pin ao Plano 19.

  O Notes publicou `0.1.5` por tag e ensaiou o digest público em 2026-12-30. A ficha
  registra o perfil e os resultados; a promoção e a prova pelo gestor continuam pendentes.
  O ensaio anterior da candidata local foi construído diretamente no Engine e não tem recibo
  de build gerenciado. Dois achados de origem precisam ser aplicados na conferência do
  contrato de integração, no perfil efetivo do broker e na prova pelo gestor:

  | Achado de origem (Notes, 2026-12-30) | Consequência neste plano |
  | --- | --- |
  | **SIGINT não para o contêiner.** Em 10 s o servidor deixa de responder, mas o processo sobrevive; a saída só veio do escalonamento para SIGTERM (0,03 s, código de saída 130). | O prazo de parada é ancorado em **SIGTERM, com escalonamento**. SIGINT não pode ser o sinal de parada. Vale para a desativação (3.3) e para a prova do perfil na fase 4. |
  | **A rede precisa ser declarada.** O fixture Compose do Notes não declarava a rede; agora declara `network_mode: "none"` e o harness de conformance passou a exigir essa declaração. | A rede `none` é explícita na receita de referência de cada app, sem depender do padrão do broker. Registrar no perfil efetivo (2.2) e conferir na fase 4. |

  A medição completa, com os tempos de startup, EOF, SIGTERM e SIGINT, os controles efetivos do
  contêiner e o ensaio de escrita interrompida, está em **Execução concluída em 2026-12-30** no
  plano individual do Notes.
  [Etapa 1 do plano do Notes](../../../percival-notes-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md#etapa-1--perfil-de-execução-e-evidência-local)

- [ ] **1.2 · Validar as quatro imagens exatas.** Conferir commit de origem, versão, repositório
  oficial no Docker Hub, tag, digest OCI e plataforma `linux/amd64` para o primeiro alvo. Ligar
  cada identidade à procedência, ao SBOM, ao scan e à prova de pull anônimo pelo digest em Engine
  limpo, com `initialize`, `tools/list` e o teste seguro do próprio servidor. Reusar as evidências
  dos repositórios de origem enquanto se aplicarem ao mesmo artefato e perfil.
- [ ] **1.3 · Conferir o contrato de integração.** Comparar a ficha e a receita testada de cada
  imagem com o [contrato do app da IaC](../../../positronic-bean-IaC/docs/mcp-app-contract.md),
  os metadados do índice e a integração prevista no Percival. Conferir ID estável, entrada
  `stdio`, UID/GID, mounts e persistência, rede, segredos por arquivo, limites e timeouts, estado
  inicial e compatibilidade de atualização e retorno. Usar os IDs estáveis a seguir nas fichas,
  no bundle e nas operações dos Planos 19 e 20. Preservar as identidades MCP externas
  (`mcp_name`) e os nomes de servidores existentes ao associar o ID interno. Anotar os controles
  já disponíveis e os que o broker ou o gestor precisarão implementar para aplicar o perfil. Fixar os casos que
  serão provados pelo gestor na fase 4 e pelos instaladores na homologação conjunta.
- [ ] **1.4 · Registrar a base validada para a refatoração.** Referenciar neste plano uma ficha
  de origem por MCP, com a identidade e o resultado da conferência. Resolver no repositório
  responsável as divergências de imagem, perfil ou metadados que impeçam a integração.
  Avançar para a fase 2 quando as quatro imagens publicadas tiverem evidência aplicável e
  um perfil acordado para o Percival. Entregar esses mesmos pins ao Plano 19. Se mudar um
  digest ou perfil, reavaliar apenas a evidência afetada antes de usá-lo.

| Servidor | ID estável |
| --- | --- |
| Notes | `pblabs.percival-notes` |
| Khan Calendar | `pblabs.percival-khan-calendar` |
| AgentMail | `pblabs.percival-agentmail` |
| Deep Research | `pblabs.percival-deep-research` |

## Fase 2 — Qualificar o broker na distribuição

- [ ] **2.1 · Qualificar um Engine comum.** Começar pela combinação 29.x já exercitada para o core
  em ambiente descartável. Confirmar a versão candidata do Engine e do cliente Docker do broker.
  Cobrir startup, verificação de identidade do daemon e dos containers, binds e UID/GID,
  limites de recursos, aquisição, reinício e encerramento durante uma chamada MCP. Usar o
  resultado para definir as versões aceitas no código e no preflight do instalador. Conservar a
  cobertura do perfil 27.x existente e a recusa de versões fora da matriz. O override continua
  restrito à fixture. [Gate do broker](../../nanobot/mcp_docker/broker.py:159)
- [ ] **2.2 · Fechar o perfil efetivo.** Reusar o broker existente e a topologia gateway + broker.
  Validar loopback autenticado, socket exclusivo do broker, token e grupos, proteção do estado do
  gateway e ausência de portas publicadas nos MCPs stdio. Usar `mounts: []` com binds de app
  específicos. Criar diretórios de app fora da raiz protegida pelo broker. Confrontar o que o
  broker aplica com os requisitos dos quatro Dockerfiles e receitas de referência, incluindo raiz
  somente leitura, `tmpfs`, limites de processo e grace period onde o contrato do app exigir.
  Implementar os controles tipados que faltarem e verificar sua configuração efetiva no Engine.
  Duas medições do plano individual do Notes fixam o desenho: a rede `none` é **declarada
  explicitamente** na receita de cada app, sem depender do padrão do broker, e o caminho de
  parada usa **SIGTERM com escalonamento** — no Notes, SIGINT deixou o contêiner no ar por 10 s
  (o servidor parou de responder, o processo sobreviveu) e a saída só veio do escalonamento para
  SIGTERM (0,03 s, código 130). Um grace period que conte apenas com SIGINT deixaria o
  container no ar.
  [Overlay do broker](../../docker-compose.mcp-broker.yml) · [Política de mounts](../../nanobot/mcp_docker/mount_policy.py)
  · [Etapa 1 do plano do Notes](../../../percival-notes-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md#etapa-1--perfil-de-execução-e-evidência-local)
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
  provisionada pelo instalador. Nas instalações novas, inicializar o schema que suporta binds de app;
  nas existentes, reusar a migração explícita com backup, CAS e confirmação quando aplicável.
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
  runtime e ao encerramento do container. Persistir a escolha separadamente de falhas de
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
| **Notes** | Usar um bind gravável dedicado em `/vault`, UID/GID `65532:65532` e rede `none` declarada explicitamente na receita, não herdada do broker. Abrir um vault descartável, chamar `notes_get_status`, gravar uma nota de teste e lê-la após recriar o container. A parada usa **SIGTERM**: no ensaio de origem de 2026-12-30, SIGINT deixou o contêiner no ar por 10 s e a saída só veio do escalonamento para SIGTERM (0,03 s, código 130). O vault existente só entra mediante escolha explícita do usuário. [Contrato do Notes](../../../percival-notes-mcp/README.md#managed-runtime-authoritative) · [Etapa 1 do plano do Notes](../../../percival-notes-mcp/docs/plans/2026-12-28-distribuicao-docker-hub-e-catalogo.md#etapa-1--perfil-de-execução-e-evidência-local) |
| **Khan Calendar** | Montar `/data` gravável para UID/GID `1000:1000` com rede `none`. Verificar inicialização do calendário, `khan_get_status` e consistência de uma entrada sintética depois de recriar o container. Manter a associação do calendário escolhido e o fuso horário durante o ciclo. [Contrato do Khan](../../../percival-khan-calendar/README.md#run-with-docker) |
| **AgentMail** | Montar a chave e o identificador da caixa como arquivos individuais somente leitura. Qualificar o egress e o tempo de startup e de encerramento. Exercitar `mail_get_status` e uma leitura segura em fixture. A origem `0.5.1` foi homologada com a configuração AgentMail existente do Positronic, por decisão do operador, sem envio; a prova do lifecycle pelo gestor permanece pendente. Usar o mesmo digest da [ficha de origem](../../../percival-agentmail-mcp/docs/plans/ficha-agentmail-0.5.1.md) e do manifesto na fase 1. [Configuração do AgentMail](../../../percival-agentmail-mcp/README.md#configuration) · [Manifesto](../../../pblabs-mcp-index/servers/agentmail/pblabs.app.yaml) |
| **Deep Research** | Aplicar `INFERENCE_API_KEY_FILE` com bind individual somente leitura e o scratch do perfil; a prova direta dispensou binds de relatórios e logs. Conciliar o teto padrão de 1 GiB do broker com a carga sintética medida sob 2 GiB e 256 tarefas, incluindo relatórios e cache miss fora do limitador compartilhado. A parada direta usou prazo de 10 s e terminou por SIGTERM; qualificar lifecycle e limites pelo gestor, sem inferir término gracioso. Provar pesquisa, relatório, timeout e cancelamento e medir os orçamentos do worker, broker e cliente. [Evidência e receita](../../../percival-deep-research/docs/runtime-profile.md#direct-sizing-evidence-for-percival-18) · [Contrato de chamadas](../../../percival-deep-research/README.md) |

- [ ] **4.1 · Exercitar os quatro perfis no Percival.** Usar os digests conferidos na fase 1
  com o broker qualificado na fase 2. Verificar `initialize`, `tools/list` e os testes da tabela
  pelo caminho do gestor, registrando os controles efetivos de cada container. Usar as operações
  da fase 3 nos casos que dependem do provisionamento novo. Para AgentMail, a prova com fixture
  cobre a entrega de segredos. Registrar também a validação com o provedor antes de homologar
  a ativação pública, conforme o contrato da IaC. A prova de origem para a fase 1 continua
  independente. Entregar ao Plano 19 as evidências de integração e os casos aplicáveis de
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
  reativação e respeito à configuração existente na reexecução. Nenhuma prova depende de conta,
  calendário ou vault pessoal.
- [ ] Executar os gates afetados do produto, broker e dos projetos MCP, com os resultados ligados
  à revisão e às imagens testadas. Reusar as evidências aplicáveis dos Planos 3 e 4 da IaC e
  entregar ao Plano 19 a matriz, os digests e os casos de upgrade e recuperação.
- [ ] Fechar a qualificação do runtime por alvo Desktop com a evidência da fase 5 e da sessão
  correspondente do Plano 19. Registrar o estado de cada host na matriz da candidata.
