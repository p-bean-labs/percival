# Percival 18 — Preparar o runtime e as imagens dos MCPs incluídos

**Data** 2026-12-28 · **Revisão** 2026-12-31 · **Estado** fases 1–4 concluídas para integração local; fase 5 encerrada por decisão do operador; aceite da candidata pendente · **Primeiro alvo** Linux x86-64

Preparar Notes, Khan Calendar, AgentMail e Deep Research para a instalação padrão do Percival.
O gestor nativo registra os quatro servidores. Notes e Khan iniciam com dados locais novos.
AgentMail e Deep Research permanecem instalados e aguardam configuração até poderem ser ativados.
O [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md) integra as imagens ao instalador
e o [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md) entrega a experiência do cliente.

O instalador do core exige backend Linux e Engine a partir de 28.0.0. O broker
aceita servidor 27.x e 29.10.1. O preflight do par gateway/broker da distribuição
exige 29.10.1, conforme a Fase 2. O override de outros 29.x é restrito a
fixtures. A release do Percival fixa os quatro MCPs no bundle atestado. O índice
fornece metadados candidatos para a conferência e tem um fluxo próprio de descoberta e promoção.
[Plano 15](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md#extensão-futura-da-distribuição)
· [Contrato do gestor](../mcp-manager-contract.md) · [Plano 3 da IaC](../../../positronic-bean-IaC/docs/plans/03-loja-mcp-docker-hub.md)
· [Plano 4 da IaC](../../../positronic-bean-IaC/docs/plans/04-percival-mcp-agentico.md)

## Fase 1 — Verificar a execução e o alinhamento dos planos individuais

Os quatro projetos publicaram as imagens oficiais no Docker Hub pelo workflow compartilhado
disparado por tag Git. As fichas registram pull anônimo por digest em Engine Linux 29.10.1
descartável e a homologação direta para `linux/amd64`. Notes comprova armazenamento vazio;
Deep Research retém um re-pull. Essa evidência serve de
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

- [x] **1.2 · Consolidar as evidências das quatro imagens exatas.** Reusar a procedência, o SBOM,
  os scans e as provas de pull anônimo, `initialize`, `tools/list` e chamada segura conforme o
  digest e o perfil exercitados. Para Deep Research `3.1.2`, a ficha registra os jobs de release
  bem-sucedidos, a atestação e a prova direta. Registrar a lacuna do SBOM, do manifesto de
  build e dos relatórios originais e recuperar os artefatos do run se estiverem disponíveis.
  O scan complementar e o VEX v3 cobrem o digest publicado e têm evidência própria.
  [Lacuna do run](../../../percival-deep-research/docs/plans/evidencias/percival-deep-research-3.1.2/artefatos-indisponiveis.md)
  · [Registro F3](../../../pblabs-mcp-index/docs/f3-tracker.md#percival-deep-research--312-published-digest-a5bc2bcb)

  **Execução — 2026-12-31.** As quatro pastas de evidência foram conferidas com `sha256sum -c` e
  todos os arquivos batem com os respectivos `SHA256SUMS`. O que cada digest retém:

  | Imagem | Procedência | SBOM | Manifesto de build | Relatórios do job | Pull anônimo | `initialize`, `tools/list`, chamada segura |
  | --- | --- | --- | --- | --- | --- | --- |
  | Notes `ed0e0ff2` | atestação verificada na ficha, sem artefato retido | `sbom.cdx.json`, CycloneDX 1.6, 3497 componentes | `docker-build-manifest.json` | `trivy-results.json`, `trivy-critical-high.txt`, `trivy-version.txt` (0.76.1, data do banco ausente) | `verify-record.json` do job e `engine-limpo-pull.txt` em Engine descartável com armazenamento vazio e camadas baixadas | `engine-limpo-smoke.txt`, `engine-limpo-profile.txt`, `engine-limpo-vault.txt` |
  | Khan Calendar `7c6c9084` | `khan-attestation-verified.json` | `sbom.cdx.json`, 3694 componentes | `docker-build-manifest.json` | `trivy-results.json`, `trivy-critical-high.txt`, `trivy-secret-fs.txt`, `trivy-secret-image.txt`, `trivy-version.txt` | `verify-record.json` do job; a prova em Engine descartável de 2026-12-30 está na ficha e na etapa 3, sem log retido | na ficha e na etapa 3, sem log retido |
  | AgentMail `addc49e7` | `github-attestations.json` | `sbom.cdx.json.gz`, 3543 componentes | `docker-build-manifest.json` | `trivy-results.json.gz`, `trivy-critical-high.txt.gz`, `trivy-secret-fs.txt.gz`, `trivy-secret-image.txt.gz`, `trivy-version.txt` | `verify-record.json` do job; a prova em Engine descartável está na ficha, sem log retido | na ficha, sem log retido |
  | Deep Research `a5bc2bcb` | `attestation-statement.json`, leitura pública da API de atestações | ausente | ausente | ausentes; `2026-12-30-published-digest-trivy.json.gz` é scan complementar próprio | `local-anonymous-pull.json` e `engine-limpo-pull.txt`, ambos sobre armazenamento já povoado | `engine-limpo-smoke.txt`, `engine-limpo-contrato.json`, `controles-efetivos.txt`, `engine-limpo-falhas.txt` |

  Achados da consolidação, por digest e perfil:

  - **Deep Research `3.1.2` não comprova aquisição sem cache.** `engine-limpo-pull.txt` registra
    `imagens_antes_do_pull=1` e o `docker pull` respondeu `Image is up to date`; as provas de
    smoke e de falha (23:06–23:11Z) são anteriores ao log de pull (23:13:27Z) e
    `identidade-imagem.json` registra `images_in_store_before_pull: 0` no mesmo instante. Digest,
    plataforma, identidade OCI, controles efetivos e perfil direto estão comprovados; o que não
    tem evidência retida é a transferência de camadas para um armazenamento vazio. O log
    equivalente do Notes registra armazenamento vazio e camadas baixadas. A ficha, o plano e o
    perfil de runtime do Deep Research foram corrigidos em 2026-12-31 para não tratar esse
    re-pull como aquisição sem cache. O log original não foi recuperado.
  - **Khan Calendar e AgentMail não retêm o log da prova em Engine descartável.** A prova de
    2026-12-30 está descrita na ficha e na etapa 3 de cada plano, mas as pastas de evidência
    guardam apenas os artefatos de CI — e, para o AgentMail, o scan complementar. As fichas
    passaram a dizer isso explicitamente. O `verify-record.json` de CI documenta pull anônimo
    por digest em Engine limpo com `DOCKER_CONFIG` vazio, o que é evidência distinta e mais
    fraca quanto a cache.
  - **Recuperação dos artefatos do run `52854204811` tentada e bloqueada.** A listagem de
    artefatos e a de jobs respondem anonimamente (HTTP 200; cinco artefatos, nenhum expirado; os
    quatro jobs em `success`), mas o download responde HTTP 401 `Requires authentication` e os
    logs HTTP 403 `Must have admin rights to Repository`; o `gh` desta máquina não está
    autenticado. A lacuna de conteúdo permanece. O inventário anônimo acrescenta dois artefatos
    aos três já registrados: `p-bean-labs~percival-deep-research~PXS8OT.dockerbuild` e
    `p-bean-labs~percival-deep-research~PPASZ8.dockerbuild`.
  - **F3 e VEX cobrem só o Deep Research.** A seção do `f3-tracker` e
    `security-scan-b5661217-a5bc2bcb.json` (Trivy 0.77.0, banco v2 de 2026-12-31T01:11:15Z, 0 no
    gate, 32 abaixo, VEX v3 com 32 declarações ligadas ao digest) cobrem o digest publicado.
    Notes, Khan Calendar e AgentMail não têm seção nem arquivo `security-scan-*` para o digest
    publicado: o Notes tem três seções de candidatas substituídas e o scan do job registra 0
    achados; o Khan registra 2 MEDIUM em pacotes Python; o AgentMail registra 0 no job e no
    complementar. Não bloqueia o bundle, mas é divergência do índice a resolver antes da
    promoção dos Planos 3 e 4 da IaC.
  - **Vínculo dos artefatos com o digest.** Os SBOM são CycloneDX 1.6 com componente
    `mcp:release-candidate` e nenhum digest embutido: o vínculo vem do run e do
    `release-record.json`. Só o Khan retém um manifesto cujo SHA-256 do arquivo é o digest
    publicado (`khan-manifest-044.json`); Notes e AgentMail retêm ponteiros
    (`mediaType`/`digest`/`size`) e o Deep Research retém uma resserialização cujo hash difere
    do digest publicado, com o digest da configuração correto no corpo.

- [x] **1.3 · Fechar o contrato de integração.** Usar os perfis da fase 4 e o contrato da IaC
  para fechar os controles e orçamentos que o broker e o gestor aplicarão. Preservar o nome
  MCP externo (`mcp_name`) e os nomes de servidores existentes ao associar o ID interno.
  As quatro referências são as primeiras releases públicas nos respectivos repositórios
  Docker Hub. Os ensaios com imagens locais anteriores orientam a recuperação onde aplicáveis.
  O Plano 19 ensaia retorno à composição anterior, inclusive quando ela ainda não incluía os
  MCPs. [Contrato do app da IaC](../../../positronic-bean-IaC/docs/mcp-app-contract.md)

  **Execução — 2026-12-31.** Contrato fechado a partir dos perfis diretos das fichas, da tabela
  da fase 4 e do contrato da IaC. Controles e orçamentos que o broker e o gestor aplicarão:

  | Controle | Notes | Khan Calendar | AgentMail | Deep Research |
  | --- | --- | --- | --- | --- |
  | Transporte | stdio, stdin aberto, stdout só JSON-RPC, diagnóstico em stderr, sem TTY, sem portas publicadas, sem healthcheck HTTP, um init do runtime | idem | idem | idem |
  | UID/GID | `65532:65532` | `1000:1000` | `1000:1000` | `1000:1000` |
  | Raiz e `/tmp` | somente leitura; tmpfs 64 MiB `noexec,nosuid,nodev` | idem | idem | idem |
  | Capabilities e escalonamento | `cap_drop=ALL`, `no-new-privileges` | idem | idem | idem |
  | Rede | `none` | `none` | `bridge`, egress ao provedor já no startup | `bridge`, egress ao endpoint de inferência, DuckDuckGo, Yahoo no fallback e páginas fonte |
  | `mounts` do host | `[]` | `[]` | `[]` | `[]` |
  | `app_mounts` | `/vault`, `data`, leitura e escrita | `/data`, `data`, leitura e escrita | `/app/.secrets/agentmail_api_key` e `/app/.secrets/agentmail_inbox_id`, `secret`, somente leitura | `/app/.secrets/inference_api_key`, `secret`, somente leitura |
  | Variáveis | nenhuma | `KHAN_WORKSPACE_DIR=/data` obrigatória; `KHAN_ENABLE_LOCK`, `KHAN_DEFAULT_CALENDAR` e `KHAN_TIMEZONE` opcionais com default do produto | `AGENTMAIL_API_KEY_FILE` e `AGENTMAIL_INBOX_ID_FILE` obrigatórias | `INFERENCE_API_KEY_FILE` obrigatória; `INFERENCE_BASE_URL`, `INFERENCE_LLM` e `RETRIEVER` opcionais |
  | Startup | 1,5–1,7 s até `initialize` | 1,53 s até `initialize` | reserva para três tentativas de 30 s e backoff; 92,53 s observados com provedor sem resposta | 90 s por worker, admissão em fila de 30 s, limitador compartilhado de 3 posições |
  | Parada | SIGTERM com escalonamento; SIGINT não encerra em 10 s | EOF com prazo inicial de 15 s, depois SIGTERM com prazo limitado e remoção forçada | reserva mínima de 10 s; SIGTERM medido em 2,23 s, saída 0 | SIGTERM com escalonamento; SIGINT não encerra em 12 s |
  | Teto de recursos | teto do broker | teto do broker | teto do broker | teto do broker; reconciliação com a carga integrada é da fase 4 |

  O que o broker aplica hoje, verificado no código, e o que falta para este contrato:

  - **Aplica e verifica:** `--pull=never`, `--init`, `--network`, `--cap-drop=ALL`,
    `--security-opt=no-new-privileges`, `--memory` e `--memory-swap` no mesmo valor (e `--cpus`
    quando declarado), binds de política e `app_mounts`, covers tmpfs dos caminhos protegidos do
    host; após o spawn confere rede, init, limites, ausência de binds quando `mounts: []` e
    covers, e recusa retomar contêiner parado cuja imagem, binds, covers, env, capabilities ou
    limites não correspondam à política atual.
  - **Não aplica:** raiz somente leitura, tmpfs privado de 64 MiB em `/tmp`, `--user`, limite de
    processos e prazos de startup e de parada por app — `docker stop` usa o prazo padrão do
    daemon. O schema 0.2 não tem campo de limite de processos, então esse teto é política do
    broker. Os prazos de requisição são 18 s para métodos curtos e 150 s para `tools/call` e
    `resources/read`.
  - **Matriz de versão incompatível hoje:** o gate do broker aceita cliente 27.x ou 29.x e
    servidor 27.x, com 29.x apenas sob `PERCIVAL_DISPOSABLE_ENGINE29=1`; o core e o instalador
    exigem Engine 28.0.0 ou posterior. Nenhuma versão satisfaz as duas condições, e as quatro
    provas de origem rodaram em 29.10.1, isto é, no caminho restrito a fixture. A fase 2.1
    define a matriz aceita; até lá o perfil integrado não é reproduzível fora de fixture.
    [Gate do broker](../../nanobot/mcp_docker/broker.py:159)
  - **Orçamento de parada do AgentMail:** o contrato da IaC registra "2-second grace +
    5-second pool-close bound"; a ficha mediu SIGTERM em 2,23 s com saída 0 e o índice declara
    `grace_period_seconds: 10`. O contrato fechado adota reserva mínima de 10 s, acima da
    conclusão observada; o limite registrado na IaC precisa de reconciliação explícita do owner
    antes de o broker aplicá-lo.

  **Associação de identidade.** O ID estável (`pblabs.percival-notes` e seguintes) é válido como
  `id` do schema 0.2, mas não como `server_id` do gestor, cujo padrão é `[a-z][a-z0-9-]{0,39}`.
  O gestor recebe `server_id` e `app_id` em campos separados e confirma com
  `server_id/app_id@version`. Contrato: o `server_id` interno é o ID estável com `.` trocado por
  `-`; `app_id` permanece o ID estável e `mcp_name` permanece a identidade externa, sem renomear
  nada. Um `server_id` já ocupado por outro servidor ou dono é reportado como conflito e o
  registro existente é preservado. [Modelo persistido](../../nanobot/mcp_docker/contracts.py)

  **Retorno.** As quatro referências são as primeiras releases públicas nos respectivos
  repositórios do Docker Hub e não há digest anterior homologado para retorno. Os ensaios A→B→A
  com imagens locais anteriores — Notes `sha256:409b8d76…`, Khan Calendar
  `percival-khan-calendar:0.4.0-5b4698b-f2-0c139187cd1e` e `stage1-4fcbbe2` — orientam a
  recuperação de dados e de imagem, mas não constituem alvo público de retorno. O retorno à
  composição anterior, inclusive quando ela ainda não incluía os MCPs, é do Plano 19.

- [x] **1.4 · Entregar os pins e perfis ao Plano 19.** Usar os quatro digests das fichas e
  resolver no repositório responsável qualquer divergência de imagem, perfil ou metadados
  que impeça a integração. Usar a base documentada para qualificar o runtime. Fechar a
  conferência antes de fixar a composição candidata e reavaliar a evidência afetada se
  mudar um digest ou perfil.

  **Execução — 2026-12-31.** Os quatro pins e os perfis da tabela do item 1.3 estão entregues na
  seção de entrega abaixo. Divergências tratadas nesta fase:

  - **Resolvida no índice.** `servers/khan-calendar/server.json` não declarava as quatro
    variáveis `KHAN_*` que a ficha curta e o perfil homologado exigem, e o gestor recusa
    variáveis de instalação que o pacote não declare — o perfil do Khan seria rejeitado na
    instalação. A declaração foi acrescentada, com `KHAN_WORKSPACE_DIR` obrigatória e as outras
    três opcionais carregando o default do produto, no mesmo padrão já aplicado ao Deep
    Research. O arquivo valida contra `schemas/server.schema.2025-12-11.json`, o
    `scripts/catalog.py --check` continua em `catalog valid: 0 entries` e a entrada segue
    `manifest-approved`, sem `approved_release` e fora do catálogo.
    [Entrada do Khan](../../../pblabs-mcp-index/servers/khan-calendar/server.json)
  - **Aberta, no índice.** O `f3-tracker` não tem seção para os digests publicados de Notes,
    Khan Calendar e AgentMail, e não há `security-scan-*` correspondente. Não impede o bundle,
    que é instalado pelo conjunto fixado na release e não pelo catálogo; impede a promoção da
    loja, que segue os Planos 3 e 4 da IaC.
  - **Registrada, no Deep Research.** `artefatos-indisponiveis.md` distinguia mal listagem e
    download. O registro agora diz que, em 2026-12-31, a listagem anônima respondia HTTP 200 e
    o download HTTP 401. A lacuna de conteúdo permanece.
  - **Resolvida, no checkout do Khan Calendar.** O remote local usava `git@github.com:` para um
    repositório `p-bean-labs`. Passou a `git@github.com-pblabs:`; `git ls-remote` leu o mesmo
    `main`. O `user.email` local passou a `p.bean.labs@gmail.com`. Os commits já publicados
    continuam com `bill.kopp.dev@gmail.com`.
  - **Conferido.** As cinco origens — o índice e os quatro MCPs — têm `main` local idêntico ao
    remoto. As fichas, as evidências e as reconciliações do índice citadas nesta fase estão
    publicadas, e a ressalva da ficha do Notes sobre o envio dos commits locais está resolvida.
  - **Conferência fechada.** A composição candidata do Plano 19 pode ser fixada com estes quatro
    digests e perfis. Se um digest ou perfil mudar, a evidência afetada desta fase precisa ser
    reavaliada antes de fixar a composição.

### Entrega ao Plano 19 — pins e perfis homologados

O [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md#fase-1--bundle-e-aquisição)
consome esta seção. A referência de aquisição é `repo:tag@sha256:…`; o índice usa
`repo@sha256:…`. O digest OCI e o digest da configuração são campos distintos: em Engines cujo
armazenamento apresenta o digest do manifesto como image ID, os dois valores coincidem na
inspeção e o digest da configuração continua sendo o do build.

| ID estável e `mcp_name` | `server_id` interno | Repositório e tag | Aquisição | Digest OCI e plataforma | Digest da configuração | SHA de origem |
| --- | --- | --- | --- | --- | --- | --- |
| `pblabs.percival-notes` · `io.github.p-bean-labs/percival-notes-mcp` | `pblabs-percival-notes` | `docker.io/pbeanlabs/percival-notes-mcp:0.1.5` | `docker.io/pbeanlabs/percival-notes-mcp:0.1.5@sha256:ed0e0ff2b700254a0764b70e5b2519666417069b9e01de635d05cc1197ef624c` | `sha256:ed0e0ff2b700254a0764b70e5b2519666417069b9e01de635d05cc1197ef624c` · `linux/amd64` | `sha256:fbb3321a6e0e08673c578bd5d12e459cefda551b0e89837a5c2b50f6cb6091e5` | `41034bd9447ac5a53d1a33cb9b39ea7f5117b107` |
| `pblabs.percival-khan-calendar` · `io.github.p-bean-labs/percival-khan-calendar` | `pblabs-percival-khan-calendar` | `docker.io/pbeanlabs/percival-khan-calendar:0.4.4` | `docker.io/pbeanlabs/percival-khan-calendar:0.4.4@sha256:7c6c90840714698bba2efd945c9770b41bc0c45d920fdf50ca991dc74fb1607e` | `sha256:7c6c90840714698bba2efd945c9770b41bc0c45d920fdf50ca991dc74fb1607e` · `linux/amd64` | `sha256:537252440f83b60861f47a51a4a5e1959d691a4376065ef35fd56466ffe2cad8` | `71d07c03bb52b7334c4c157ff9996b136191e42a` |
| `pblabs.percival-agentmail` · `io.github.p-bean-labs/percival-agentmail-mcp` | `pblabs-percival-agentmail` | `docker.io/pbeanlabs/percival-agentmail-mcp:0.5.1` | `docker.io/pbeanlabs/percival-agentmail-mcp:0.5.1@sha256:addc49e7fd7b7e00937f7cccd49af2fa4d98aaa868337b8b1409b93b3d65c934` | `sha256:addc49e7fd7b7e00937f7cccd49af2fa4d98aaa868337b8b1409b93b3d65c934` · `linux/amd64` | `sha256:9440ac35b2c8e9852009d7380bc678942c263cb9365da6558fd0a4dda1ef07a4` | `b95c8959c2e638c1d36b7dab0c2a47056a99f6b1` |
| `pblabs.percival-deep-research` · `io.github.p-bean-labs/percival-deep-research` | `pblabs-percival-deep-research` | `docker.io/pbeanlabs/percival-deep-research:3.1.2` | `docker.io/pbeanlabs/percival-deep-research:3.1.2@sha256:a5bc2bcbb1f8da32d16322d65a0f5541dd6a46672bd002aa0eed1b4c46af99cd` | `sha256:a5bc2bcbb1f8da32d16322d65a0f5541dd6a46672bd002aa0eed1b4c46af99cd` · `linux/amd64` | `sha256:5c00aa78c75c1341b0446f33254f7689db2315a0f98224e84030e14d308f5607` | `b56612170b22d4d41168bb3304be1436685cd49f` |

O perfil operacional exato de cada app é a tabela do item 1.3. A política do broker é
provisionada a partir destes insumos da release, independentemente do índice; o índice continua
sendo a fonte de metadados candidatos para a conferência e o fluxo próprio de descoberta e
promoção.

## Fase 2 — Qualificar o broker na distribuição

- [x] **2.1 · Qualificar um Engine comum.** Começar pelo Engine 29.10.1 exercitado em ambiente
  descartável pelo core e pelas receitas diretas. Confirmar a versão candidata do Engine e
  do cliente Docker do broker.
  Cobrir startup, verificação de identidade do daemon e dos containers, binds e UID/GID,
  limites de recursos, uso das imagens já adquiridas, reinício e encerramento durante uma
  chamada MCP. Usar o resultado para definir as versões aceitas no código e no preflight do
  instalador. Conservar a cobertura do perfil 27.x existente e a recusa de versões fora da
  matriz. O override continua restrito à fixture. [Gate do broker](../../nanobot/mcp_docker/broker.py:159)

  **Execução — 2026-12-31.** O daemon descartável foi
  `docker:29.10.1-dind@sha256:7cf9bd36769c77fbcdad6eb3d272dff7036ce951202b264ff24918e361d68671`,
  o mesmo pin das provas do core. O cliente do host que falou com esse daemon era 29.10.1.
  O cliente pinado na imagem do broker continua `docker-ce-cli` 29.9.2; a matriz de cliente
  27.x/29.x já o aceita. O ensaio cobriu startup do dockerd, identidade
  (`29.10.1`, `linux`, `overlayfs`, seccomp e cgroupns, sem rootless), reuso de
  `alpine:3.20` já adquirida, recusa de `--pull=never` para imagem ausente, bind gravável
  com dono `65532:65532`, raiz somente leitura, tmpfs privado de 64 MiB, limite de 256
  processos, memória e swap de 64 MiB, init, `cap-drop=ALL`, `no-new-privileges`, rede
  `none`, stdin aberto, sem TTY e sem healthcheck. O reinício preservou o arquivo do bind.
  `docker stop --time 10` durante `docker attach` encerrou com saída 143.

  A matriz ficou no código e no preflight do par. Sem override, o broker aceita servidor
  27.x e exatamente 29.10.1. Outro 29.x continua exigindo `PERCIVAL_DISPOSABLE_ENGINE29=1`.
  Servidor 28.x continua recusado, com ou sem override. O instalador do core mantém o piso
  histórico de 28.0.0. `require_broker_distribution_engine` aceita só 29.10.1 e é o check
  que o Plano 19 aplica quando o bundle inclui o broker; o caminho atual do core não foi
  estreitado. [Preflight do par](../../../positronic-bean-IaC/scripts/distribution_compose.py)
- [x] **2.2 · Fechar o perfil efetivo.** Reusar o broker existente e a topologia gateway + broker.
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

  **Execução — 2026-12-31.** O broker passa a criar e a recusar retomar um contêiner sem
  raiz somente leitura, tmpfs privado `/tmp:rw,noexec,nosuid,nodev,size=64m`, teto de
  processos e os controles já existentes de init, capabilities e `no-new-privileges`. O teto
  padrão é 256 processos, por `PERCIVAL_MCP_PIDS_LIMIT`; um manifesto não pode elevá-lo.
  Os quatro `server_id` oficiais recebem `--user` e `docker stop --time` da ficha: Notes
  `65532:65532` e 15 s, Khan `1000:1000` e 15 s, AgentMail `1000:1000` e 10 s, Deep Research
  `1000:1000` e 15 s. O `initialize` do AgentMail passa a 120 s; os outros permanecem em 18 s.
  A parada por EOF do Khan não entrou neste prazo. O perfil está no
  [contrato do bundle](../../../positronic-bean-IaC/docs/deployment-bundle-v2.md). Ampliar
  rede, bind ou teto continua sendo política de deployment, não edição de catálogo.

  O que esta fase não reexecutou: a topologia gateway + broker com loopback autenticado,
  socket exclusivo, token e grupos. Essa prova continua sendo a do perfil 27.x. Também não
  houve double em rede isolada nem chamada a provedor. A restrição de saída efetivamente
  aplicada pelo broker é só `network=none` ou `network=bridge`; não há filtro de egress
  mais fino. Notes e Khan ficam em `none`. AgentMail e Deep Research ficam em `bridge`,
  com o egress do perfil declarado e sem uma política de destino aplicada pelo broker.
- [x] **2.3 · Preparar a imagem do broker.** Aplicar o fluxo de imagem do Percival ao broker
  candidato, com revisão de origem, versão, plataforma, SBOM, scan, digest OCI e prova de pull
  anônimo após publicação autorizada. Usar a combinação broker/gateway qualificada no Plano 19.
  [Distribuição do produto](../releasing.md) · [Contrato de runtime](../agent-runtime-contract.md)

  **Execução — 2026-12-31.** A candidata local é `percival-mcp-broker:plan18-fase2`,
  revisão `183c53dedd261b26e0e081dbac718237426cc2d9`, plataforma `linux/amd64`, versão
  OCI `0.2.3-plan18-fase2`. O manifesto é
  `sha256:55e70618ac13cbe5a9f5356f944da3238a20138631274bed1a11f3d4bac519bd` e a
  configuração `sha256:12f8fc0fd848871769dad276aad607bd7be775249b637826648ece60e02116c6`.
  O build usou `--provenance=false`: um export anterior com proveniência do BuildKit
  trocou o digest do índice sem mudar as camadas. O cliente dentro da imagem é Docker
  29.9.2. O SBOM CycloneDX 1.7 e o scan Trivy 0.77.0 estão em
  [broker-plan18-fase2](evidencias/broker-plan18-fase2/README.md). O scan tem 0 CRITICAL
  e 72 HIGH, na base Debian e no `stdlib` do binário Docker; não há VEX para esta
  candidata. A publicação não foi autorizada, então o pull anônimo não foi executado.
  A combinação publicada com o gateway continua sendo do Plano 19.

## Fase 3 — Provisionamento e lifecycle no gestor

- [x] **3.1 · Registrar o conjunto oficial.** Acrescentar uma operação tipada ao caminho de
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
- [x] **3.2 · Registrar e ativar em etapas distintas.** Permitir que um servidor adquirido seja
  registrado sem tentativa de startup enquanto faltar configuração. Validar os mounts e a
  conectividade antes de publicar suas ferramentas. Distinguir **Aguardando configuração**
  (faltam requisitos), **Pronto** (teste de uso passou), **Desativado** (escolha persistida)
  e **Com problema** (falha de operação ou validação). Manter o status do último teste separado
  da intenção de ativar. A projeção do Plano 20 combina intenção e observação do broker e omite
  credenciais, valores de ambiente e caminhos privados.
- [x] **3.3 · Configurar, testar e desativar.** Reusar transições autorizadas do gestor para
  aplicar parâmetros tipados, testar e ativar. Ligar a desativação à remoção das ferramentas do
  runtime e ao encerramento do contêiner. Aplicar os prazos por app, com EOF quando previsto,
  SIGTERM e escalonamento limitado. Observar saída durante uma chamada e registrar o resultado
  antes de afirmar que houve encerramento gracioso. Persistir a escolha separadamente de falhas de
  startup ou credenciais faltantes. Preservar configuração, dados e referência de imagem ao
  desativar. Para reativar, testar novamente a configuração aplicável. Para substituir um pin
  oficial, aplicar a composição verificada, com CAS, classificação de mudança e recuperação.
  Manter a preferência pela desativação durante troca de imagem e reinício do gateway.
- [x] **3.4 · Isolar a entrega de segredos.** Definir a fronteira entre a configuração local
  autenticada do Plano 20 e o gestor que armazena referências. Para valores cadastrados na
  WebUI, implementar uma operação restrita a app e campo permitidos, com destino gerado e
  arquivos privados fora dos mounts do workspace e das tools. Manter o caminho já suportado
  de referenciar um arquivo do operador. O broker deve permitir apenas os binds individuais
  autenticados para os destinos declarados, com validação da raiz e acesso somente leitura
  pelo UID efetivo. Provar acesso pelo app e recusa a app ou sessão sem autorização.

  **Execução — 2026-12-31.** `register_official_set` aceita só a composição
  `2026-12-31.plan18`. A confirmação ata a revisão e, no schema 2, a instalação.
  No schema 1 a mesma operação faz o backup da migração e cria a instalação.
  Um ID com outra origem, ou um contêiner de outro dono, responde conflito e
  não altera o registro. O registro não chama `install`, `probe` nem `activate`.
  O broker só cria contêiner na prova ou na ativação, com `--pull=never`.
  A entrega da composição em entrada protegida do instalador continua no Plano 19.

  A projeção distingue Aguardando configuração, Pronto, Desativado e Com problema.
  Pronto exige intenção habilitada e teste passado na revisão atual. O último
  teste fica separado da intenção. A listagem omite valor de segredo e caminho
  do arquivo privado. Desativar zera as ferramentas, preserva configuração e
  pin, e grava a parada observada. EOF do Khan precede SIGTERM; SIGKILL não é
  chamado de gracioso. Reativar sem novo teste é recusado. Troca de pin oficial
  desativa antes, classifica `image-replacement` e não grava a config se a
  compensação do broker falhar. Servidor inativo não é retomado no boot do gateway.

  Segredo da WebUI só entra por app e campo declarados, em arquivo `0444` sob
  `mcp-docker/secrets/<server>/<field>`, fora do workspace. O config guarda a
  referência, não o valor. Arquivo do operador continua aceito fora dessa raiz.
  O broker recusa o arquivo gerenciado de outro app e um modo gravável. A rota
  exige consentimento local elevado; sessão remota recebe 403. O modo `0444` é
  legível pelo UID do app e também por outros UIDs do host: não houve `chown`
  para o UID da imagem. A prova desta fase é fixture. As quatro imagens não
  foram exercitadas pelo gestor; isso permanece na fase 4.

## Fase 4 — Provar o contrato de cada imagem pelo gestor

| Servidor          | Perfil conferido na fase 1 e prova pelo gestor                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Notes**         | Vincular apenas `/vault` gravável para `65532:65532`, com rede `none` e sem credenciais. Chamar `notes_get_status`, gravar uma nota sintética e reler após recriar e reativar o contêiner. Conferir uma escrita interrompida e o retorno com o vault preservado. Testar SIGTERM com prazo limitado. No digest publicado, SIGINT deixou o processo vivo por 10 s e exigiu SIGTERM. Selecionar um vault existente por escolha explícita. [Perfil direto](../../../percival-notes-mcp/docs/plans/ficha-notes-0.1.5.md#perfil-e-contrato)                                                                                                                                                                                                      |
| **Khan Calendar** | Vincular apenas `/data` gravável para `1000:1000`, com rede `none` e sem credenciais. Usar `KHAN_WORKSPACE_DIR=/data`, lock habilitado, um escritor por workspace e manter o calendário e o fuso escolhidos. Usar os defaults homologados `nanobot` e `America/Sao_Paulo` no caso novo. Conferir `khan_get_status`, recriação e persistência de evento sintético. Ensaiar EOF com prazo inicial de 15 s, seguido de SIGTERM com prazo limitado e escalonamento. Reler o estado após uma operação interrompida. [Perfil direto](../../../percival-khan-calendar/docs/plans/ficha-khan-calendar-0.4.4.md#perfil-direto)                                                                                                                      |
| **AgentMail**     | Usar `1000:1000`, bridge com egress ao provedor já no startup e apenas os binds de segredo somente leitura `AGENTMAIL_API_KEY_FILE=/app/.secrets/agentmail_api_key` e `AGENTMAIL_INBOX_ID_FILE=/app/.secrets/agentmail_inbox_id`. Dimensionar `initialize` em toda a cadeia gateway/broker/cliente para três tentativas HTTP, backoff e folga. O prazo curto atual do broker é 18 s. Com timeout HTTP de 30 s, a origem registrou 92,53 s contra o provedor sem resposta. Reservar no mínimo 10 s para parada. Exercitar `mail_get_status`, `mail_get_inbox_info`, configuração ausente, falha sanitizada e retorno à revisão anterior. [Perfil direto](../../../percival-agentmail-mcp/docs/plans/ficha-agentmail-0.5.1.md#perfil-direto) |
| **Deep Research** | Usar `1000:1000`, bridge com egress para o endpoint de inferência, DuckDuckGo, Yahoo no fallback e páginas fonte. Configurar somente o bind de segredo `INFERENCE_API_KEY_FILE=/app/.secrets/inference_api_key` em leitura. Validar `INFERENCE_BASE_URL` quando aplicável e `INFERENCE_LLM` (padrão `openai:gpt-4o-mini`) por chamada de pesquisa em fixture. Os relatórios retornam como texto, os logs vão a stderr e sessão, contexto e cache ficam em memória. Acompanhar os limites e as provas abaixo. [Perfil direto](../../../percival-deep-research/docs/plans/ficha-percival-deep-research-3.1.2.md#perfil-direto-homologado) · [Política de rede](../../../percival-deep-research/docs/runtime-profile.md#network-policy)       |

- [x] **Dimensionar Deep Research pelo caminho gerenciado.** Sob tetos de ensaio de 2 GiB e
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

- [x] **4.1 · Exercitar os quatro perfis no Percival.** Usar os digests conferidos na fase 1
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

  **Fase 4 concluída para a integração local.** As evidências por digest estão em
  [plan18-fase4](evidencias/plan18-fase4/). Nenhuma imagem foi publicada e nada
  foi enviado a remoto.

  *O que já foi implementado e corrigido no código:*

  - `f09ee422` — `initialize` usa o orçamento da app e não o prazo curto do
    método que vem depois; cada fase mede o próprio prazo. O cliente HTTP do
    broker dimensiona o prazo por operação (`probe`/`activate` do AgentMail:
    300 s; `verify-local`: 90 s). O wrapper de 180 s passa a valer para o id
    oficial `pblabs-percival-deep-research` (antes só valia para `deep-research`).
    O segredo gerenciado sai da raiz de estado para uma raiz própria
    (`PERCIVAL_MANAGED_SECRET_ROOT`), porque o broker trata a raiz de estado como
    caminho protegido e recusa app mount que a reabra. Diretórios do segredo em
    `0710` com o grupo `PERCIVAL_BROKER_TOKEN_GID` para o broker inspecionar o
    arquivo `0444`. Khan usa as variáveis que a imagem lê de fato
    (`KHAN_DEFAULT_CALENDAR` no lugar de `KHAN_CALENDAR`, mais
    `KHAN_ENABLE_LOCK=true`); orçamento de EOF do Khan em 15 s. Defaults
    declarados em `plain_env` passam a valer também para apps sem bind de dados.
    Env opcionais do Deep Research para a prova sintética. O
    `Dockerfile.mcp-broker` passou a copiar `official_set.py` (faltava; a imagem do
    broker do HEAD da fase 3 não importaria).
  - `213ddafc` — `verify-local`/`image_reference` aceitam o RepoDigest do Docker
    Hub sem `docker.io/` (o Engine grava `pbeanlabs/…@sha256:…`, o pin oficial usa
    `docker.io/…`).
  - `2bb0e819` — o `_spawn` rejeitava todo bind quando `mounts` era `[]`, inclusive
    os `app_mounts` declarados: nenhum servidor com `/vault`, `/data` ou segredo
    subia (`minimum host access has unexpected binds`). Corrigido por
    `_assert_app_mounts`: só binds declarados com origem, destino e leitura exatos,
    e todo `app_mount` declarado presente.
  - `c5741602` revertido em `d9f21ad7` — tentativa de criar contêineres com
    `--attach stdin` (ver dificuldades abaixo). O broker usado nas provas abaixo é
    `percival-mcp-broker:plan18-fase4` a partir de `d9f21ad7` (ID
    `sha256:49c3e56e…`). `tests/mcp_docker` passou com 202 testes antes do revert e
    202 depois dele, com os fixtures alinhados.
  - Sem commit até esta pausa: `PERCIVAL_RESEARCH_TIMEOUT_S` nas envs opcionais do
    Deep Research (para reproduzir o timeout de worker da ficha sem esperar 90 s).

  *O que já foi provado pelo gestor (Engine 29.10.1, broker em `d9f21ad7`):*

  - Registro oficial (`2026-12-31.plan18`): os quatro IDs registrados em Aguardando
    configuração, sem contêiner e com o `missing` correto. `test_official` sem
    configuração é recusado sem criar contêiner.
  - **Notes** (`ed0e0ff2…`, `0.1.5`): perfil efetivo `65532:65532`, único bind
    `/vault` gravável, rede `none`, `ReadonlyRootfs`, tmpfs `/tmp` de 64 MiB, 256
    pids, sem credenciais, 12 tools. `notes_get_status` 0,042 s; nota sintética
    gravada e lida; persistência após recriação e reativação; SIGKILL na janela de
    escrita deixou a vizinha íntegra e nenhum arquivo parcial (nas 3 tentativas a
    chamada recebeu 409 antes de concluir); `restart` recuperou e a nota continuou
    legível. SIGINT não encerrou o processo em 2 s; a parada pelo gestor usou
    SIGTERM (0,34 s, observada como graciosa). `activate` sem novo teste depois de
    desativar é recusado; retestar e publicar volta para Pronto. Uso em repouso:
    ~51 MiB, 4 tarefas.
  - **Khan** (`7c6c9084…`, `0.4.4`): perfil `1000:1000`, único bind `/data`
    gravável, rede `none`, `KHAN_WORKSPACE_DIR=/data`, lock habilitado, calendário
    `nanobot`, fuso `America/Sao_Paulo` (confirmado por `khan_get_status` em
    0,044 s), 12 tools. Evento sintético criado, persistido após desativação e
    recriação. Após SIGKILL no meio de uma criação, o relato mostrou o evento
    anterior uma vez e o evento interrompido zero vezes. `restart` recuperou o
    contêiner (2,1 s). **O EOF não foi entregue:** as paradas terminaram por
    SIGTERM depois de esperar o orçamento de 15 s (desativar: 15,4 s).
  - **AgentMail** (`addc49e7…`, `0.5.1`; pull anônimo feito nesta sessão): perfil
    `1000:1000`, rede `bridge`, 32 tools e apenas os dois binds de segredo
    somente leitura nos destinos declarados. Segredos entregues pelo gestor em
    arquivos `0444` sob diretórios `0710` com o grupo do broker; config guarda só a
    referência e a listagem não expõe valor nem caminho. Leitura real no provedor
    (caixa Positronic existente, reutilizada do contêiner Percival em produção, sem
    envio): `mail_get_status` online e API alcançável (`api_latency_ms` 421), e
    `mail_get_inbox_info` com sucesso. Chave inválida: health check HTTP 403 nos
    logs, chave ausente dos logs, gestor recebe `503 MCP server closed transport`
    (falha sanitizada, o servidor não sobe). Bind apontando para arquivo de segredo
    de outro app é recusado pelo broker (`secret bind rejected`), sem contêiner.
    Restaurar o segredo original pelo gestor voltou para Pronto. Parada por SIGTERM
    levou 2,5–2,6 s (reserva de 10 s comporta).
  - **Khan — recuperação após interrupção de reteste:** depois do `restart` o Khan
    ficou em Aguardando configuração (`needsRetest=true`, `intent=enabled`), porque
    a revisão mudou e invalidou o último teste. Como `test_official` recusa retestar
    enquanto o servidor está ativo, o caminho funcionou foi `deactivate` (15,4 s)
    seguido de `test_official` com publicação (2,14 s), que devolveu o Khan para
    Pronto (bloco `khanRecovery` da evidência do AgentMail).
  - **Deep Research funcional** (`a5bc2bcb…`, `3.1.2`): provado com serviços
    sintéticos (SearX + fontes HTML + OpenAI-compatível em contêiner descartável na
    bridge padrão) e chave sintética, com `INFERENCE_LLM=openai:fixture`,
    `INFERENCE_BASE_URL`, `RETRIEVER=searx` e `SEARX_URL` configurados pelo gestor.
    Passou sob o teto padrão de **1024 MiB e 256 processos**: 5 tools, template
    `research://{topic}`, 4 prompts; `research_quick_search` 0,052 s com envelope;
    `research_deep` 7,7 s (fixture); fontes 0,041 s e contexto 0,042 s com
    `[SECURITY WARNING:…]`; `research_write_report` 7,6 s com relatório em
    Markdown como texto; `resources/read` ok. Controles efetivos: `1000:1000`,
    raiz somente leitura, bridge, tmpfs 64 MiB, e **apenas o bind do segredo** em
    `/app/.secrets/inference_api_key` (nenhum `/app/logs` ou `/app/reports`).
    Uso após as chamadas: 208,9 MiB e 16 tarefas.

  **Medições adicionais — 2026-12-31.** Sete chamadas sintéticas pelo gestor
  terminaram em 57,153 s, serializadas, com pico amostrado de 432,7 MiB e
  28 processos sob o limite de 1 GiB. Timeout de worker em 12 s e cancelamento
  foram seguidos de ausência do worker observado e chamada bem-sucedida. Parada
  direta com prazo de 10 s durante worker ativo terminou em 0,226 s. A parada
  pelo gestor aguardou a chamada terminar (43,139 s), sem interrompê-la.
  Evidências e limitações em [plan18-fase4](evidencias/plan18-fase4/README.md).

  **Restauração do AgentMail — 2026-12-31.** A exclusão deixava um lifecycle
  órfão e invalidava a configuração. A correção o remove na mesma transação e
  o inclui no backup. Em uma configuração descartável migrada a schema 2,
  o gestor restaurou o backup anterior, desativou o app, gerou novo backup
  por exclusão e restaurou o pin original com a intenção desativada.
  [Registro do ensaio](evidencias/plan18-fase4/phase4-agentmail-recovery.json).

  *Fechamento do contrato integrado:*

  - **Deep Research.** O limite de 1 GiB comportou a carga sintética serializada.
    Com 2 GiB e 256 processos, as sete chamadas passaram em 49,127 s, com pico
    amostrado de 429 MiB, 27 processos e um worker. O broker atualizado cancela
    chamadas em curso antes de desativar. Com worker ativo, SIGTERM encerrou
    em 0,486 s e a busca após recriação passou. Quatro chamadas lentas com
    orçamento padrão do worker resultaram em três respostas válidas em
    49,506 s, 97,604 s e 145,436 s. A quarta recebeu HTTP 503 em 150,007 s.
    A busca seguinte passou. O prazo do broker inclui a espera pelo lock e pode
    interromper o worker quando o orçamento restante acabar. Os 30 s de fila
    e 90 s de worker da ficha descrevem a fila interna da aplicação. O ensaio
    mostrou serialização no broker e conferiu os prazos de wrapper e leitura
    de 180 s e 190 s no código. O limite de 1 GiB vale para o perfil gerenciado
    medido com fixture.
  - **Khan Calendar.** A ficha direta preserva o ensaio de EOF. No perfil
    gerenciado, o attach não entrega EOF e o broker usa SIGTERM com 15 s de
    graça. A API tipada confirmou parada em 0,309 s, saída 143, recriação com
    12 ferramentas e leitura por `khan_get_status`.
  - **AgentMail.** O gestor restaurou o pin e a intenção após exclusão. A mesma
    operação tipada de probe acionada pelo gestor fez três conexões a um
    proxy sintético sem resposta, confirmou `ReadTimeout` e retornou HTTP 503
    sanitizado em 93,166 s. O resultado cabe nos 120 s de inicialização e no
    prazo HTTP da operação. A prova de leitura real permanece a registrada
    anteriormente, sob as condições da ficha.
  - **Entrega ao Plano 19.** Reusar as provas de persistência, migração,
    recuperação de pin e interrupção. O smoke do Notes pelo loop do agente está
    registrado no aceite local. A qualificação Desktop continua na Fase 9 do Plano 19.
    [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md).

  *Dificuldades e achados (para quem retomar):*

  - **Credenciais do Docker Desktop:** `docker pull`/`docker build` com a config
    padrão travam no helper `desktop`, que falha com `gpg: public key decryption
    failed: Timeout`. Para builds e pulls anônimos usei `DOCKER_CONFIG=/tmp/docker-anon`
    contendo `{}`.
  - **Broker escuta só em loopback:** publicar a porta no contêiner de gateway não
    entrega conexões externas a ele (`Connection: reset`). A solução foi rodar o
    driver no mesmo namespace de rede do gateway (`--network container:…`), com o
    Python do host montado. `ready()` exige inspecionar um contêiner de gateway com
    bind de estado exato.
  - **GIDs e permissões no host (sem sudo):** não há `groupadd` sem senha, então a
    prova local usou o GID 966 (grupo `docker`, do qual bill é membro) como grupo do
    token e das pastas de segredo. Funciona para o broker (`--group-add 966`), mas
    **não é um grupo dedicado**: qualquer processo do grupo `docker` acessa. Na
    instalação real o instalador precisa provisionar GID dedicado. O vault do Notes
    (`0700`, dono `65532`) não é legível por `bill`; foi inspecionado por um
    contêiner auxiliar root.
  - **Rede `bridge` até o host:** contêineres na bridge padrão não alcançaram um
    servidor HTTP em `172.17.0.1` (timeout) neste host. A fixture sintética
    precisou rodar em contêiner na própria bridge padrão (IP dinâmico; a bridge
    padrão não aceita IP fixo). A fixture usada está em `/tmp/plan18-fase4/fixture.py`
    (fora do repositório; recriar se for refazer).
  - **EOF por `docker attach` não chega ao processo com o spawn atual:** o broker
    cria contêineres com `-i`, que dá `OpenStdin=true` mas `AttachStdin=false`. Com
    `AttachStdin=false`, o `docker attach` só acompanha stdout/stderr e **não lê o
    stdin local**: provado com contêineres de teste onde nem fechar o pipe do
    cliente, nem pty, nem fechar a conexão via API de attach entregou EOF (`cat`
    continuava vivo). `docker run -i` e `docker exec -i` entregam EOF normalmente.
    Com `--attach stdin` (`AttachStdin=true`), o EOF passou a ser entregue e o
    processo saiu com código 0 — mas todo `attach` do broker passa a anexar stdin, e
    quando o attach da chamada termina o servidor recebe EOF e morre
    (`MCP server closed transport` no probe). Por isso a mudança foi revertida.
    Corrigir isso de verdade exige o broker manter um canal de stdin próprio por
    contêiner ou usar outro mecanismo de parada graciosa.
  - **Limites do broker e do gestor encontrados em runtime:** corpo HTTP do
    broker limitado a 64 KiB (`invalid payload size` numa escrita de nota grande —
    usar notas menores nas provas). Reiniciar um servidor oficial pelo gestor
    incrementa a revisão, invalida `last_test_revision` e derruba a projeção para
    Aguardando configuração (`needsRetest=true`) mesmo com intenção habilitada; e
    `test_official` exige `active=false` (desativar antes). Depois de `deactivate`,
    `activate` sem novo teste é recusado. A leitura de `mail_get_status` com chave
    inválida não deixa o AgentMail vivo: o health check no startup derruba o
    servidor antes de o probe concluir.

## Fase 5 — Qualificar o runtime em Docker Desktop

- [x] **5.1 · Entregar a matriz que o instalador usa.** Para Linux x86-64, macOS Apple Silicon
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
- [x] **5.2 · Provar o contrato no Desktop local.** Conferir o vínculo entre o contexto escolhido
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
- [x] **5.3 · Usar a sessão de ponta a ponta do instalador.** Preparar casos e fixtures de runtime
  antes da sessão real. Para cada host Desktop, colher a evidência desta fase na mesma rodada em
  que se prepara o host e se homologa a candidata do Plano 19. Vincular os resultados ao asset,
  à composição e ao backend efetivos na ficha canônica da IaC. Usar os ensaios sem Desktop para
  comprovar apenas os contratos que eles exercitam. Uma falha de plataforma, compartilhamento
  ou socket deve aparecer como incompatibilidade acionável.
  [Homologação conjunta](19-2026-12-28-percival-instalador-mcps-incluidos.md#fase-9--homologação-por-sistema)

### Matriz de pré-qualificação — 2026-12-31

| Alvo | Backend | SO e arquitetura observados | Engine (servidor) / Compose / Desktop | Estado da sessão |
| --- | --- | --- | --- | --- |
| Linux x86-64 | Engine nativo, contexto `default` | Omarchy 4.6.3, kernel 7.3.10-6-omarchy, x86_64 | 29.10.1 / v5.8.1 / não aplicável | Engine atende ao gate do par. Integração local da Fase 4 disponível. Sessão de host limpo da Fase 9 pendente. |
| macOS Apple Silicon | Desktop local com VM Linux e emulação amd64 | A medir em host arm64 | A medir, incluindo backend da VM e configuração de emulação | Sessão pendente. |
| Windows 11 x64 | Desktop local com WSL 2 e containers Linux | A medir em host x64 | A medir pelo daemon do contexto selecionado | Sessão pendente. |

O contexto adicional `desktop-linux` no host Omarchy aponta para um socket ausente e
o serviço de usuário está inativo. A evidência Linux veio do Engine nativo.
**Encerramento do item 5.1 por decisão do operador.** A matriz foi entregue ao
Plano 19 com a evidência disponível neste host. A revisão Linux confirmou daemon
`linux/amd64` 29.10.1 e Compose 5.8.1 no Omarchy. Os checks focados da IaC
somaram seis testes e seis subtestes aprovados, com dois casos ignorados pela suíte.
Foi encontrado um ISO Ubuntu 26.04.1, enquanto o perfil de preparo do Plano 19
exige Ubuntu 24.04 LTS. A sessão de host limpo em Ubuntu 24.04 e os ensaios de
macOS e Windows continuam previstos na Fase 9 do Plano 19 e na qualificação
Desktop dos itens 5.2 e 5.3. A oferta pública segue o aceite por alvo da Fase 9.

#### Perfil de entrada para o instalador

Usar o servidor do contexto selecionado no preflight. O gate do par exige Engine
**29.10.1** com `OSType=linux`; o bootstrap exige Compose v2 ou posterior via
`docker compose`. Apliquei diretamente o gate da IaC: 29.10.1 Linux passou;
29.10.2 Linux, 27.5.1 Linux e 29.10.1 com `OSType=windows` foram recusados.
A versão do aplicativo Desktop e a do daemon têm campos próprios na ficha.
[Preflight do par](../../../positronic-bean-IaC/scripts/distribution_compose.py)
· [Bootstrap](../../../positronic-bean-IaC/scripts/install_bootstrap.py)

| Perfil do instalador | Preparação candidata | Evidência exigida para habilitar a oferta |
| --- | --- | --- |
| Linux x86-64 | Ubuntu 24.04 LTS x86-64, Engine nativo por APT. Usar o gate acima para validar o daemon e registrar a versão efetiva do plugin Compose. | Host limpo Ubuntu 24.04 e sessão da Fase 9. Omarchy 4.6.3 com Compose v5.8.1 cobre a execução com Engine já disponível. |
| macOS Apple Silicon | Desktop local, backend de VM Linux e execução emulada amd64. Usar o mesmo bundle OCI da primeira rodada e registrar o backend e a configuração de emulação efetivos. | Sessão da Fase 9 com versão do macOS, Desktop e Compose, daemon aceito e execução comprovada das seis imagens em emulação. |
| Windows 11 x64 | Desktop local com WSL 2 e containers Linux. Aplicar o gate ao daemon do contexto selecionado dentro da sessão Windows. | Sessão da Fase 9 com build do Windows, versões do WSL 2, Desktop e Compose, daemon aceito e execução comprovada das seis imagens. |

| Imagem | OCI exigida no primeiro lote | OCI observada no Engine local |
| --- | --- | --- |
| Gateway | `linux/amd64` | `linux/amd64` na imagem da instalação existente |
| Broker | `linux/amd64` | `linux/amd64` no build da fixture |
| Notes | `linux/amd64` | `linux/amd64` no pin da Fase 1 |
| Khan Calendar | `linux/amd64` | `linux/amd64` no pin da Fase 1 |
| AgentMail | `linux/amd64` | `linux/amd64` no pin da Fase 1 |
| Deep Research | `linux/amd64` | `linux/amd64` no pin da Fase 1 |

Na ficha da sessão, registrar a plataforma observada de cada imagem pelos digests
do bundle, incluindo os digests do gateway e do broker, e os hashes do asset e da
composição. A oferta pública de preparação automática continua condicionada ao
aceite da Fase 9 por perfil. O perfil arm64 nativo depende da qualificação própria
das seis imagens prevista no item 5.1.

### Casos para a sessão conjunta

| Caso | Fixture e prova a registrar |
| --- | --- |
| Contexto e identidade | Capturar versão do servidor e backend, comparar a identidade vista pelo cliente e pelo broker e inspecionar o socket Linux exclusivo do broker. Com Engine incompatível ou socket inacessível, verificar mensagem acionável antes da ativação. |
| Rede e autorização | Usar token descartável do instalador, provar recusa sem token e prontidão autenticada. Conferir loopback do gateway, ausência de portas MCP publicadas, rede por perfil e limites efetivos dos contêineres. |
| Compartilhamento | Usar raiz descartável fora do estado protegido. Registrar caminho do cliente, caminho canônico visível ao daemon e mount observado pelo broker. Exercitar ACLs e aliases reais do backend e a recusa de alias apontando para raiz protegida. Confirmar escrita como UID 65532 no Notes e UID 1000 no Khan. |
| Instalação e configuração | Escrever nota e evento sintéticos e ler pelo gestor. Partir de AgentMail e Deep Research pendentes, aplicar a configuração do Plano 20, verificar arquivos privados em leitura para UID 1000 e executar leitura do AgentMail e busca rápida do Deep Research. Usar os cenários sintéticos da Fase 4. |
| Reinício e reexecução | Desativar um MCP, reiniciar o Desktop e reexecutar o mesmo asset. Reler nota e evento e confirmar a intenção dos MCPs ativos e a desativação preservada. No Linux, aplicar o mesmo caso ao Engine nativo. |

Vincular cada resultado à ficha canônica da IaC na rodada correspondente da Fase 9.
A qualificação Desktop permanece pendente até haver evidência em macOS Apple Silicon
e Windows 11 x64 com os respectivos assets da candidata e o fluxo do Plano 20.

[Evidência local da Fase 4](evidencias/plan18-fase4/README.md) ·
[Ficha da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#aceite-e-registro-por-release)

### Preparação da rodada do item 5.3

1. Na ficha da IaC, abrir uma entrada por alvo e por rodada. Registrar nomes e
   SHA-256 do asset e do bundle, revisões do produto e da IaC, identidade da
   composição e o digest e a plataforma OCI de cada uma das seis imagens.
   Identificar também a geração anterior para o ensaio de recuperação.
2. Capturar SO, arquitetura, shell, contexto, tipo e versão do daemon, Compose,
   versão e backend do Desktop e configuração de emulação antes do primeiro pull.
   Preservar a ordem observada entre verificação da procedência, preparação nativa
   do Docker e aquisição. Guardar as saídas sanitizadas junto à mesma entrada.
3. Preparar uma raiz descartável de dados, um arquivo comum, um alias comum e um
   alias para a raiz protegida da fixture. Usar uma nota e um evento com
   marcadores sintéticos. Reutilizar os cenários de credenciais sintéticas da
   Fase 4 para AgentMail e Deep Research pelo fluxo do Plano 20. Registrar
   presença, modo e UID/GID dos arquivos privados sem registrar seus valores.
4. Ensaiar três recusas independentes antes da ativação. Para plataforma ou
   Engine incompatível, registrar o valor observado e o aceito. Para socket
   indisponível, registrar contexto e ação de recuperação do acesso. Para
   compartilhamento inválido, registrar a origem, onde ela deixou de resolver
   e a ação exigida no compartilhamento. Confirmar que a recusa não acionou
   pull nem alterou a instalação anterior.
5. Na mesma rodada, registrar a escrita e leitura pelo gestor, a pendência
   inicial dos dois serviços externos, as chamadas sintéticas após configuração
   e a escolha de desativação. Após reinício e reexecução, conferir novamente os
   marcadores e a intenção de ativação. Vincular também o ensaio de troca e
   recuperação ao par de gerações da ficha.

**Verificação preliminar no host Linux.** Na IaC (revisão `0539aef`), passaram
14 testes e 17 subtestes selecionados de Engine, binds, daemon indisponível,
inspeção, hash de bundle e retomada. No Percival (revisão `fbf5f9d9`), passaram
11 testes de mounts e estado, e os 12 arquivos de evidência da Fase 4 passaram
na conferência de hashes. As fixtures cobrem as recusas verificadas em código.
Os resultados reais do Desktop Linux continuam nas seções de diagnóstico
abaixo. A mensagem acionável para a tradução de compartilhamento daquele
backend ainda precisa ser verificada no fluxo completo do instalador.

O release local `v0.2.5` contém assets de instalação e um bundle com
`compose/core.yml`. A inspeção do manifesto e do conteúdo não encontrou a
composição candidata de seis imagens da Fase 9.

**Encerramento do item 5.3 por decisão do operador.** A preparação da rodada e
as verificações possíveis neste host foram concluídas. A sessão ponta a ponta
permanece como critério de homologação da Fase 9 do Plano 19, com os assets e o
bundle candidato de seis imagens, o fluxo do Plano 20 e os respectivos ambientes.
O aceite da qualificação por alvo depende dos resultados dessa sessão na ficha
canônica da IaC.

### Verificação no Engine Linux local

- Inspecionei as seis imagens no daemon 29.10.1. Todas são `linux/amd64`. Os quatro
  `RepoDigests` MCP coincidem com os pins da Fase 1. O gateway observado
  (`pbeanlabs/percival:0.2.5-3b15a6f`, ID `sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`)
  é da instalação existente. O broker da fixture da Fase 4
  (`percival-mcp-broker:plan18-fase4-cancel`, ID `sha256:7e7e6ef5a5c957eb2c7059991c97d5f2b96dad90cde2d979506ce4b81178a680`)
  é um build local. A sessão da candidata ainda precisa vincular o par a um único bundle.
- O ID do daemon retornado no host coincidiu com o ID retornado via socket no broker da
  fixture. O broker compartilha o namespace de rede do gateway descartável e respondeu
  em loopback com HTTP 401 sem token e 200 com token. O gateway não tinha o socket montado.
- Notes e Khan tinham rede `none`, raiz somente leitura, 1 GiB, 256 processos e
  binds graváveis em `/vault` e `/data`. Os marcadores sintéticos continuavam legíveis
  diretamente nesses binds sob os UIDs 65532 e 1000, respectivamente. A tentativa
  de reler pelo protocolo recebeu 404 no `initialize` do Notes na fixture remanescente.
  A prova de leitura e persistência pelo gestor continua sendo a da recriação na Fase 4.
- Deep Research tinha rede `bridge`, raiz somente leitura, 2 GiB, 256 processos e
  bind do arquivo privado somente leitura. Notes, Khan e Deep Research estavam sem portas
  publicadas. As provas de instalação pendente, AgentMail e chamadas sintéticas
  seguem no registro da Fase 4, cujos 12 arquivos passaram na conferência de hashes.
  Os 11 testes locais de mounts e estado passaram, incluindo aliases, caminhos
  protegidos e arquivo de segredo somente leitura. Esses testes usam fixtures Linux.
- O daemon local também atende à instalação existente. A rodada não reiniciou esse
  serviço compartilhado. Reinício com reexecução do asset, preparo do host limpo
  e preservação de intenção na mesma candidata seguem para a sessão da Fase 9.

### Recuperação após reinício do broker no Linux

No Engine nativo 29.10.1, reiniciei apenas o broker descartável
`sha256:7e7e6ef5a5c957eb2c7059991c97d5f2b96dad90cde2d979506ce4b81178a680`.
O comando de reinício levou 0,190 s. O horário de início do gateway da instalação
existente permaneceu igual. Usei um driver no namespace do gateway descartável
para chamar `MCPProvider.connect()`, o ponto de entrada de conexão do runtime,
e ler pelo protocolo MCP.

| Verificação | Resultado |
| --- | --- |
| Registro volátil | Notes e Khan estavam registrados antes do reinício. Após o reinício os dois tinham `registered=false`; `tools/list` do Notes retornou HTTP 404 antes da conexão do runtime. |
| Reconciliação | O runtime recuperou o registro dos dois MCPs e conectou ambos. Os IDs dos contêineres permaneceram `aaa21fb292d0` (Notes) e `703f2f02e98a` (Khan). |
| Dados sintéticos | `notes_read` e `khan_list_events` retornaram HTTP 200 com os marcadores esperados antes e depois do reinício. |
| Desativação | O AgentMail ficou com intenção `disabled`, `active=false`, sem registro no broker e sem contêiner. |
| Configuração | O SHA-256 da configuração de ensaio foi `f244142183be3e1029dcf7878b908fd6540120f738cd72b29aa05eafb22a3cb3` antes e depois. |

A configuração remanescente da Fase 4 foi recusada pela validação do schema 2:
continha lifecycle do AgentMail sem o servidor correspondente. Para o ensaio,
gravei uma configuração descartável validada, combinando os registros ativos
de Notes e Khan com a configuração de recuperação do AgentMail desativado.
A configuração original ficou intacta. O caso cobre a reconciliação na abertura
de uma conexão do runtime. O reinício do daemon, a recuperação de uma sessão já
aberta e a reexecução do instalador da candidata seguem fora deste ensaio.

### Ensaio do item 5.2 no Docker Desktop para Linux

Docker Desktop 4.103.0 (build 249122), Compose v5.8.1 e Engine 29.10.2
`linux/amd64` responderam no contexto `desktop-linux` no host Omarchy.
O ensaio usou um gateway descartável Alpine como namespace de rede e o
build local do broker já identificado nas verificações Linux.

| Ação | Resultado |
| --- | --- |
| 1. Contexto e gate | O Desktop iniciou e criou seu socket Unix. O broker padrão encerrou com código 1 e diagnóstico de versão. O servidor 29.10.2 está fora do gate de distribuição 29.10.1. |
| 2. Socket e autenticação | O socket Linux da VM era `0660 root:root`. A sondagem sem acesso ao grupo foi recusada. O cliente no contêiner e a CLI no contexto Desktop viram o mesmo ID de daemon. A fixture do broker, com grupo suplementar 0 e override descartável de Engine 29, respondeu 401 sem token e 200 com token em `127.0.0.1:18081`. O gateway descartável tinha somente o bind de estado. |
| 3. Compartilhamento e política | O daemon recusou a origem em `/tmp` e aceitou a raiz descartável em `/home/bill`. A inspeção do gateway exibiu o caminho do cliente como origem. Um alias para o diretório compartilhado funcionou em bind direto. O inventário montado da VM não resolveu a raiz, o alias comum ou o alias para estado protegido. A política do broker recusou os quatro casos sondados, inclusive a origem comum, por origem indisponível ou de controle. A ACL concedida a UID 65532 permitiu leitura, mas sua remoção no host não revogou a leitura no contêiner: o bind apresentou o arquivo `0600` como pertencente a UID 65532. |
| 4. Notes e Khan | Contêineres Alpine descartáveis gravaram marcadores pelos UIDs 65532 e 1000, com rede `none`, raiz somente leitura, 64 MiB e 256 processos; o broker recusou a origem compartilhada para seus mounts gerenciados. As provas das ferramentas Notes e Khan e dos limites dos apps permanecem no Engine nativo, na Fase 4. |
| 5. AgentMail e Deep Research | A incompatibilidade do Engine e a recusa do bind bloquearam o ensaio gerenciado dos arquivos privados e a sessão limpa da candidata no Desktop. Os arquivos de evidência da Fase 4 foram reconferidos pelos 12 hashes do manifesto. Ali constam o estado pendente, os arquivos privados e as chamadas sintéticas no Engine nativo. |
| 6. Reinício do Desktop | Reiniciei somente o serviço Desktop e reli os dois marcadores em novos contêineres sob os respectivos UIDs. O horário de início do gateway nativo foi preservado. A persistência da intenção dos MCPs no Desktop segue pendente. O ensaio nativo de reinício isolado do broker confirmou o caso desativado. |

Ao final, o Desktop voltou ao estado inativo e o contexto ativo voltou a
`default`.

**Encerramento do item 5.2 por decisão do operador.** Os ensaios possíveis neste
host foram concluídos. A homologação do perfil Desktop segue na sessão conjunta
do item 5.3 e da Fase 9 do Plano 19. Ela ainda requer daemon aceito pelo gate,
integração da correspondência canônica de caminhos com as proteções do broker,
validação das ACLs do backend, chamadas gerenciadas com a configuração do
Plano 20 e persistência dos dados e das escolhas de ativação após reinício.

#### Diagnóstico de caminho e ACL no Desktop Linux

- A API de inspeção do daemon exibiu o caminho do cliente em `/home/bill`. O
  `mountinfo` do contêiner mostrou os destinos dos aliases como os diretórios
  resolvidos no filesystem `fakeowner`. A VM expôs `/home` via VirtioFS em
  `/run/host_virtiofs/home` e apresentou a visão `fakeowner` em `/host_mnt/home`.
  No inventário somente leitura, as origens foram encontradas sob
  `/inventory/host_mnt/home/bill`. Os dois aliases resolveram para seus destinos.
- Num teste direto do cálculo da política, usando origens e raiz de estado no
  namespace da VM, a origem comum e seu alias passaram. A raiz de estado
  descartável e seu alias foram recusados com `custom mount reopens a protected
  host path`. O teste apenas calculou a decisão, sem montar os caminhos protegidos
  pelo broker. A integração ainda precisa verificar de forma confiável a
  correspondência entre a origem do cliente e a origem canônica e aplicar a mesma
  correspondência aos caminhos protegidos.
- O arquivo de teste pertencia a UID/GID 1000 no host. A concessão de ACL ao UID
  65532 mudou o modo de `0600` para `0640`; a remoção voltou a `0600`. Tanto
  no bind direto quanto pelo diretório pai, o arquivo apareceu como pertencente
  a UID/GID 65532 no contêiner e permaneceu legível nas três medições. A camada
  `fakeowner` observada impede usar este caso como prova de enforcement da ACL
  do host. O resultado é específico do backend Desktop Linux ensaiado.

### Limitações por sistema

- **macOS Apple Silicon:** falta acesso a um host arm64 com Docker Desktop. Medir
  versão, backend, emulação efetiva das seis imagens amd64, aliases e compartilhamento
  da VM, ACLs, socket e persistência após reinício.
- **Windows 11 x64:** a VM indicada ainda não está acessível a partir da sessão
  de trabalho. Confirmar acesso, virtualização aninhada e WSL 2 com containers Linux.
  Medir a versão real do daemon e verificar a tradução de caminhos Windows, ACLs,
  socket e persistência no reinício.
- **Sessão conjunta:** macOS e Windows precisam dos assets e do bundle exatos da
  Fase 9 do Plano 19 e da configuração de teste do Plano 20. A evidência Linux
  acima cobre o Engine nativo e as fixtures já disponíveis.

## Aceite do plano

- [x] A conferência inicial registra a execução e o alinhamento dos quatro planos individuais,
  com os mesmos digests homologados na origem e entregues ao Plano 19.
- [x] Um Engine aceito pelo novo perfil inicia gateway e broker, exercita o protocolo stdio dos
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

### Aceite local no Engine nativo — 2026-12-31

- **Notes pelo loop do agente.** Na revisão `f370e07d`, no Engine 29.10.1
  `linux/amd64`, um turno de `AgentLoop.process_direct()` usou o registro
  compartilhado com `MCPProvider`. O provedor determinístico solicitou a chamada
  `notes_read` para `plan18-synthetic.md` e conferiu o marcador
  `PLAN18-FASE4-SYNTHETIC-1` na mensagem da ferramenta antes de devolvê-lo na
  resposta final. A ferramenta usou o broker descartável com image ID
  `sha256:7e7e6ef5a5c957eb2c7059991c97d5f2b96dad90cde2d979506ce4b81178a680`
  e o Notes no digest da tabela de entrega. O driver executou sem socket
  Docker e com estado de teste montado em leitura. A prova é do loop e do
  transporte MCP, com provedor de linguagem simulado.
- **Pins e evidências.** A inspeção local por `repo@digest` confirmou as quatro
  referências OCI da tabela de entrega, todas `linux/amd64`. Os 15 checksums
  das evidências de broker e integração conferiram. Os gates de origem seguem
  vinculados às quatro fichas e aos respectivos digests. Para AgentMail, a
  autorização de leitura consta no item 4.1 e o resultado sanitizado está
  em [phase2-agentmail.json](evidencias/plan18-fase4/phase2-agentmail.json).
- **Gates do produto e do broker.** Em `f370e07d`, com Python 3.12 e as
  dependências do lockfile, `ruff check .` passou e os 342 testes focados de
  MCP Docker, ferramenta MCP e conexão do agente passaram. A suíte paralela
  sem o módulo separado da CLI teve 8.711 aprovados, 67 ignorados e 9 falhas.
  As mesmas nove falhas foram reproduzidas em `c7fb2c98`, a ponta remota usada
  como base. Na CLI, 163 testes passaram e três esbarraram na permissão de
  `nanobot/web/dist/assets`. Os três passaram no mesmo SHA em uma cópia
  descartável com saída de build gravável. O `basedpyright` reportou 1.606 erros no checkout e 1.350 na base
  no mesmo ambiente, com 42 diagnósticos nos módulos de broker, conjunto
  oficial e serviço do checkout. O critério de gates permanece aberto.
- **Escopo pendente.** A integração da candidata exige o asset e a composição
  exatos de seis imagens e o fluxo de configuração do Plano 20. A homologação
  por sistema permanece na [Fase 9 do Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md#fase-9--homologação-por-sistema).

### Revalidação dos gates locais — 2026-12-31

- **Tipagem.** Instalei as dependências de canal usadas pela CI além das
  dependências do lockfile. Com essa preparação, os diagnósticos de imports
  ausentes desapareceram. Corrigi as fronteiras dos dados recebidos do Docker,
  das respostas do broker e da configuração oficial. O `basedpyright`
  terminou com zero erros e avisos. O código testado tem como base
  `0f5820c0`, com SHA-256
  `f8e8afc971798c07464e9bc342368ffa38f8c9e97db313acd08bf6c703fa31c9`
  do diff dos três módulos em `nanobot/mcp_docker`.
- **Testes do produto.** O Ruff, a checagem de dependências e os 342 testes focados passaram. Os 166 testes
  da CLI passaram em uma cópia descartável com diretório de build gravável.
  A suíte paralela teve 9.443 aprovados, 50 ignorados e oito falhas. Com as dependências de canal instaladas, o teste de contrato dos campos de
  canais passou. As falhas restantes foram reproduzidas em `c7fb2c98` no
  mesmo ambiente. São seis casos de escopo no WebSocket, um de instruções
  de contexto do agente e um de vinculação de contexto na execução de
  ferramenta. A suíte ampla ainda bloqueia o aceite de gates.
- **Imagem local do broker.** O Dockerfile gerou o manifesto
  `sha256:19fe46bb2df97c3195ad22ddc02c72f4ae6c5d9bdf9e3b4306de0580610a1331`
  para `linux/amd64`, com configuração
  `sha256:cdb01b794900c0a26e6a74a3fb4df0821bb2e691d4f6a809a7f3ce4cba597b2e`.
  No Engine 29.10.1, com gateway e token descartáveis, o health respondeu
  HTTP 401 sem token e 200 com token em loopback. O Trivy 0.77.0, com banco
  local de 2026-12-30, registrou 0 CRITICAL, 71 HIGH e zero achados de
  segredo. O SBOM CycloneDX tem 96 componentes. O scan foi feito sobre a
  imagem local e não substitui a triagem da candidata de distribuição.
- **Bundle e sessão por sistema.** O checkout de `positronic-apps` em
  `b17117c` ainda tem `v0.2.5` como release local mais recente. A composição
  inspecionada tem gateway e CLI com a mesma imagem de produto. O asset de
  seis imagens e o fluxo de cliente do Plano 20 seguem pendentes. As
  fichas de origem dos quatro MCPs e a verificação preliminar da IaC
  continuam aplicáveis aos respectivos digests e à revisão `0539aef`.
