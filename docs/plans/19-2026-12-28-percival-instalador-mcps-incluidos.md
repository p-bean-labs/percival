# Percival 19 — Instalar o agente e os MCPs em um único fluxo

**Abertura:** 2026-12-28 · **Estado registrado em:** 2027-01-01

## Objetivo e responsabilidades

O fluxo previsto instala o Percival, o broker e quatro MCPs a partir de seis
imagens fixadas no bundle. Gateway e CLI compartilham a imagem do core.
Uma instalação limpa pode ser usada sem credenciais de terceiros.

| MCP | Estado esperado ao concluir a instalação limpa | Perfil |
| --- | --- | --- |
| Notes | **Pronto** | Rede `none`, vault gravável em `/vault`, UID/GID `65532:65532`. |
| Khan Calendar | **Pronto** | Rede `none`, calendário gravável em `/data`, UID/GID `1000:1000`. |
| AgentMail | **Aguardando configuração**, sem contêiner | Rede `bridge`, com binds individuais de segredo somente leitura após configuração. |
| Deep Research | **Aguardando configuração**, sem contêiner | Mesmo perfil de rede e segredos do AgentMail. Retorna relatórios em texto. |

- **IaC** — gera os assets Bash e PowerShell sob o mesmo contrato, empacota o
  bundle e controla o Compose e o ciclo do deployment. Este plano amplia o
  instalador existente. [Plano 10](closed/10-2026-12-11-percival-user-machine-install.md)
  · [Plano 02 da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md)
  · [Relatório do instalador](../reports/2026-12-28-instalador-percival.md)
  · [Tarefa recorrente](recurring-tasks/ATUALIZAR_INSTALADOR_PERCIVAL.md)
- **Percival** — o gestor mantém o estado e controla os contêineres dos MCPs
  pelo broker. Os quatro MCPs vêm do conjunto oficial identificado no bundle.
  A descoberta por catálogo continua no Plano 3 da IaC. O Plano 18 documenta
  a homologação na origem dos quatro digests `linux/amd64` e a integração pelo
  gestor. O Plano 20 cobre a ativação posterior na WebUI.
  [Conferência do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-1--verificar-a-execução-e-o-alinhamento-dos-planos-individuais)
  · [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md)
- **`positronic-apps`** — hospeda o bundle e gera sua atestação no workflow da
  tag autorizada. [Workflow de atestação](../../../positronic-apps/.github/workflows/attest-bundle.yml)

## Estado e retomada

As caixas abaixo indicam o fechamento de cada fase. As entregas de código
concluídas também estão marcadas nas próprias fases.

- [x] [[#Fase 1 — Bundle e aquisição|Fase 1 · Bundle e aquisição local]].
  Schema 3 validado e cinco imagens verificadas no Engine local. A publicação
  do broker e a publicação e atestação do bundle seguem na Fase 9.
- [x] [[#Fase 2 — Ativação e resultado da instalação|Fase 2 · Ativação]].
  Código entregue na IaC e aceite ponta a ponta concluído em 2027-01-01 na
  rodada DinD da Fase 3, com o roteiro e a evidência versionados.
- [ ] [[#Fase 3 — Reexecução, atualização e recuperação|Fase 3 · Reexecução, atualização e recuperação]].
  Código entregue e verificado por testes automatizados e de integração,
  incluindo interrupção de processo. A ativação da Fase 2 já foi provada em
  DinD; faltam a reexecução, a retomada e a recuperação em runtime real e o
  alinhamento da documentação operacional da IaC.
- [ ] [[#Fase 4 — Experiência guiada no terminal e primeiro acesso|Fase 4 · Terminal e primeiro acesso]].
  Implementar e verificar a experiência guiada a partir do diagnóstico da `v0.2.5`.
- [ ] [[#Fase 5 — Preparação de dependências no instalador|Fase 5 · Preparação de dependências]].
  Implementar o fluxo compartilhado.
- [ ] [[#Fase 6 — Dependências no Linux x86-64|Fase 6 · Linux x86-64]].
  Preparar o perfil Ubuntu por APT.
- [ ] [[#Fase 7 — Dependências no macOS Apple Silicon|Fase 7 · macOS Apple Silicon]].
  Preparar o perfil Bash e Docker Desktop.
- [ ] [[#Fase 8 — Dependências no Windows 11 x64|Fase 8 · Windows 11 x64]].
  Preparar o perfil PowerShell, WSL 2 e Docker Desktop.
- [ ] [[#Fase 9 — Homologação por sistema|Fase 9 · Homologação]].
  Qualificar a candidata por perfil, começando por Linux x86-64, e verificar os
  artefatos públicos após a publicação autorizada.

Próximo passo → [[#Ensaio integrado em DinD]], no item 3.1 (identidade e reexecução).
Consulte também as [[#Referências técnicas e evidências]].

## Fase 1 — Bundle e aquisição

Os três itens foram implementados em 2026-12-31 na IaC (`f37fb34`), com os
pins do Plano 18 preservados. Os checkpoints estão no
[[#Verificação das Fases 1 a 3|registro de verificação]].

### 1.1 · Contrato da composição

- [x] Contrato da composição implementado.

- **Bundle schema 3.** `schema_version: 3` com os mesmos campos de manifesto do
  schema 2 e dois arquivos novos cobertos por hash: `composition.json` e
  `broker/policy.json`. `release.json` mantém seus sete campos e o core
  (gateway e CLI) continua numa única `oci_reference`. Cartão com
  `broker_oci_reference` empacota schema 3; sem ele empacota schema 2.
  Schemas 1 e 2 seguem lidos, e registros anteriores não mudaram.
- **Composição registrada.** Versão da distribuição, `product_revision` e
  `iac_revision`, referência OCI e plataforma do core e do broker, e por MCP
  `serverId`, `stableId`, `mcpName`, `repository`, `version`, `acquisition`
  (`repo:tag@sha256:…`), `digest` (OCI), `configDigest` (configuração), SHA de
  origem, plataforma e o perfil operacional exato (rede, usuário, `dataTarget`,
  `dataRequirement`, segredos, `env`, `optionalEnv`, `probeTool`, orçamentos de
  inicialização e parada). Inclui `mcpReleaseId` `2026-12-31.plan18`,
  `hostMatrix` (Engine 29.10.1, `OSType` linux, Compose maior ou igual a 2,
  `linux/amd64` e referência ao documento da matriz do Plano 18) e `officialSet`
  no formato exato de `composition_document()`.
- **Identidades e hashes.** `officialSetSha256` vale
  `3c677402178c4b702fa0ad0edc3c881264d4db5bca02abf3e14ce28dc333ca0e` e coincide
  com `official_set.composition_sha256()` do runtime; é o hash que vincula a
  confirmação do gestor. A identidade da composição completa é o SHA-256 do JSON
  canônico de `composition.json`, derivado dos arquivos verificados pelo
  manifesto. `digest`, `configDigest` e `imageId` local são campos distintos.
- **Política do broker.** `broker/policy.json` tem o formato de
  `acquisition_policy.py` (`schema_version` 1, `allowed_repositories` com os
  quatro repositórios oficiais e `allowed_platforms` `["linux/amd64"]`), derivado
  só dos insumos da release, nunca do índice. Gravar o arquivo em modo `0444` no
  host e montá-lo no broker é da Fase 2 (2.1), junto com o Compose do broker.
- **Compatibilidade com o runtime.** `tests/test_release_composition.py` (IaC) lê `official_set.py` por
  AST, sem importar o pacote do Percival, e exige igualdade de `releaseId`,
  ordem, `officialSet`, hash e de cada campo de perfil com `OfficialServer`. O
  teste também exige que `hostMatrix.engine` seja igual a
  `distribution_compose.DISTRIBUTION_ENGINE`. Mudança de pin num lado só falha
  essa suíte.
- **Validação.** O unpack confere lista exata de arquivos e SHA-256 de cada um
  pelo manifesto, o acordo manifesto/`release.json`/`compose/core.yml`/`install.py`
  do schema 2 e a composição: IDs únicos (`serverId`, `stableId`, `mcpName`),
  conjunto completo e na ordem oficial, referências `repo:tag@sha256:…` e
  digests bem formados, plataforma `linux/amd64` em core, broker e MCPs, broker
  com tag compatível com a versão, `officialSet` e hashes vinculantes,
  `hostMatrix` e `brokerPolicySha256`. A revisão da receita (`iac_revision`,
  que identifica o código da receita Compose na IaC) é exigida com 40 hex
  minúsculos e igual entre manifesto, `release.json` e composição. A receita em
  si continua sendo renderizada por `distribution_compose.py` a partir de
  `release.json` e presa às mesmas referências (render com o broker na 2.1). O
  `bundle.py` importa
  `release_composition` só ao validar schema 3, para o conjunto de módulos do
  launcher instalado não mudar.

As mudanças de pins oficiais exigem atualização conjunta do bundle e do contrato
aceito pelo runtime. A compatibilidade dos bundles anteriores inclui leitura e
recuperação. O contrato v2 permanece como base do formato.
[Pins e perfis entregues](18-2026-12-28-percival-runtime-mcps-incluidos.md#entrega-ao-plano-19--pins-e-perfis-homologados)
· [Bundle v2](../../../positronic-bean-IaC/docs/deployment-bundle-v2.md)
· [Bundle v3](../../../positronic-bean-IaC/docs/deployment-bundle-v3.md)

### 1.2 · Bootstrap e inspeção

- [x] Bootstrap e inspeção implementados.

- **Confiança reusada.** Os assets continuam conferindo o hash do script antes
  de executar o bootstrap embutido, e o bundle é verificado com `gh attestation
  verify` offline com o repositório `p-bean-labs/positronic-apps` (id
  `1492901350`), o workflow `attest-bundle.yml`, a ref `refs/tags/v<versão>` e a
  raiz confiável fixada, antes de abrir o arquivo. Manifesto e cada arquivo são
  conferidos no unpack. Preparação do verificador e do host continua na Fase 5.
- **Composição e Engine antes do pull e do estado.** A composição é validada no
  unpack e sua política é revalidada ao ler o payload. O bootstrap valida a
  receita Compose e aplica `require_broker_distribution_engine` (exige
  `require_core_engine` mais Engine exatamente `29.10.1` e `OSType=linux`) no
  contexto selecionado antes de `check_installation(register=True)`, do pull e
  da etapa protegida. `hostMatrix` diferente da implementada também recusa.
  Bundles sem composição seguem no caminho do core com o piso 28.0.0
  (`require_core_engine`). O requisito de `docker compose` v2 ou posterior já
  é verificado em `requirement_failures`. O instalador nunca define
  `PERCIVAL_DISPOSABLE_ENGINE29`; o override fica na fixture descartável.
- **Autorização e inspeção.** A confirmação guiada (`explain_guided`) declara os
  quatro MCPs pelos IDs estáveis antes do prompt, no mesmo fluxo da senha e das
  pastas. `--inspect` verifica e descompacta o bundle, imprime a composição
  (hash da composição, matriz, seis linhas de artefato com digest e plataforma,
  hashes do `officialSet` e da política) e `engine-gate=accepted` ou
  `engine-gate=refused (...)`, e termina com `result=inspected`. Segue somente
  leitura: teste de ponta a ponta confere ausência de registro, estado, diretório
  privado, claim no daemon e execução do payload.
- **Gerador.** `bootstrap/install-percival.{sh,ps1}` foram regenerados com
  `release_composition.py` e `acquisition.py` embutidos; os testes de drift dos
  assets voltaram a passar. O conjunto de módulos do launcher `percival` não
  mudou, para um launcher instalado por release anterior continuar reconhecível.

[Bootstrap](../../../positronic-bean-IaC/scripts/install_bootstrap.py)
· [Preflight](../../../positronic-bean-IaC/scripts/preflight.py)

### 1.3 · Aquisição no Engine selecionado

- [x] Aquisição implementada, com cinco pins verificados localmente e recusa do
  broker antes da ativação.

- **Aquisição.** `scripts/acquisition.py` recebe os seis pins na ordem core,
  broker, Notes, Khan, AgentMail e Deep Research. O daemon é fixado por
  `engine_selection` (endpoint e `engine_id` do contexto) e a aquisição confere o
  id do Engine antes da primeira imagem, depois de cada pull e ao final, parando
  com erro acionável se o daemon mudou. O pull é anônimo por construção:
  `docker --host <endpoint> pull --platform linux/amd64 <repo:tag@sha256:…>` com
  `DOCKER_CONFIG` temporário sem credenciais e sem `DOCKER_AUTH_CONFIG`.
- **Verificação e reuso.** A inspeção local usa a referência sem tag
  (`repo@sha256:…`, forma em que o `RepoDigests` aparece). O digest do
  `RepoDigests` e o repositório precisam bater com o pin e `Os/Architecture` com
  a plataforma, também quando a imagem já está presente. Imagem já verificada é
  reutilizada sem pull; numa reexecução as cinco publicadas foram reutilizadas.
- **Progresso e recusas.** Cada imagem emite linhas
  `acquisition image=i/6 role=… id=… state=verifying|pulling|verified`, com
  narração guiada junto. Recusas antes de alterar a geração ativa: digest
  divergente, imagem ausente depois do pull, falha de acesso (mensagem acionável
  dizendo que o artefato precisa estar publicado e legível sem login), falha
  persistente após as tentativas (padrão 2) e mudança de daemon. As recusas de
  digest divergente, plataforma, ausência, falha persistente e troca de daemon
  foram provadas na suíte com um duplo do Docker (`tests/test_acquisition.py`);
  não foram repetidas contra o daemon real para não alterar imagens do host.
- **Entrega dos pins.** Em sucesso o bootstrap grava
  `~/.config/pblabs/percival/acquisition.json` de forma atômica e `0444`, com o id
  do Engine, os hashes da composição e do `officialSet` e os seis `imageId`,
  `digest`, `platform` e `repoDigests`, e passa o caminho à etapa protegida por
  `--acquisition`. A etapa valida o recibo antes de varrer o daemon ou tocar no
  estado (schema, Engine da sessão, hash do `officialSet` e pins oficiais) e
  recusa com `stage=acquisition` um recibo de outro Engine ou de outra release.
  O consumo desse recibo pelo gestor, para subir os contêineres com
  `--pull=never` a partir de entrada somente leitura, é a operação da 2.2.

**Evidência de 2026-12-31 (IaC `ea2663c`).** No Engine local 29.10.1 `linux`
(`3ff6ad9a-7b61-4001-847a-8bffd1742cc7`, Compose v5.8.1), o pull anônimo do
core `0.2.5-3b15a6f` e dos quatro MCPs funcionou. `acquisition.acquire`
confirmou digests e `linux/amd64` e reutilizou as cinco imagens. No ensaio
com seis pins, o core foi verificado e o pull anônimo de
`docker.io/pbeanlabs/percival-mcp-broker` retornou
`pull access denied … repository does not exist` antes da ativação. O digest
do build local do Plano 18 serviu para exercitar essa recusa. A receita do
ensaio era core-only. O teste local do bundle schema 3 cobriu pack, unpack
e adulterações.
[Evidência de aquisição](../../../positronic-bean-IaC/docs/reports/evidence/plan19-fase1/README.md)
· [Código da aquisição](../../../positronic-bean-IaC/scripts/acquisition.py)
· [Aquisição no Compose](../../../positronic-bean-IaC/scripts/distribution_compose.py:587)

## Fase 2 — Ativação e resultado da instalação

**Estado:** implementada na IaC em 2026-12-31, com correções de integração em
2027-01-01 (`93f3982`). A IaC chama o gestor dentro do gateway e usa o contrato
do runtime entregue pelo Plano 18. O aceite ponta a ponta foi concluído em
2027-01-01 na rodada DinD da Fase 3.
[[#Contratos herdados do runtime|Contratos do gestor e do broker]]
· [[#Correções de integração da Fase 2|Correções antes do ensaio integrado]]
· [[#Correções de integração da Fase 3|Correções do ensaio em DinD]]
· [Evidência da ativação](../../../positronic-bean-IaC/docs/reports/evidence/plan19-fase2/README.md)

### 2.1 · Compose e provisionamento

- [x] Compose e provisionamento implementados na IaC (`9fcb8c5`).

Gateway e broker formam um par com referências imutáveis. O gateway mantém
WebUI, TUI, `Work`, autenticação e KG. O broker
compartilha seu namespace de rede, atende em loopback e é o único serviço com
socket Docker. O lifecycle vincula o sidecar à instalação, ao projeto e ao Engine
e o trata separadamente dos escritores de estado.

O bootstrap calcula caminhos e GIDs e valida a receita. A etapa protegida
materializa token, política, segredos, entrada do gestor e dados elegíveis
sob o lock, após aquisição e `probe_cli`. O token fica no estado protegido.
A raiz de segredos fica fora do estado e de `Work`, com visões do gateway e do
broker apontando para a mesma raiz física. Os assets foram regenerados.
[Receita](../../../positronic-bean-IaC/scripts/distribution_compose.py)
· [Diagnóstico do token](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md)

> [!info]- Parâmetros do Compose e verificações de permissões
>
> - `distribution_compose.py`: manter `render`/`materialize`/`prepare`/`validate_rendered`
>   core-only com saída padrão idêntica e adicionar modo par (broker em `BROKER =
>   "percival-mcp-broker"`, `container_name` explícito no gateway e
>   `PERCIVAL_GATEWAY_CONTAINER_NAME` correspondente, `ports` do host parametrizável
>   a partir de `--health-endpoint`/`--webui-endpoint` mantendo container 18790/8765 e
>   host loopback padrão 18790/8765). Broker com referência OCI imutável de
>   `composition.broker.reference` (estrita, validada por `release_composition`), mesma
>   `platform` `linux/amd64`, `user 65532:65532`, `network_mode: service:nanobot-gateway`,
>   `depends_on` em gateway, sem `ports`, socket `/var/run/docker.sock` montado só no
>   broker (`DOCKER_HOST=unix:///var/run/docker.sock`), `/` RO, mountinfo RO, token RO,
>   política RO (`PERCIVAL_BROKER_POLICY_FILE=/run/secrets/percival-mcp-acquisition-policy.json`),
>   `PERCIVAL_STATE_HOST_PATH`, `PERCIVAL_TOKEN_HOST_PATH`, `PERCIVAL_HOST_MOUNTINFO`,
>   `PERCIVAL_HOST_INVENTORY=/host-inventory`, `PERCIVAL_MANAGED_SECRET_ROOT` (path host),
>   tetos `PERCIVAL_MCP_MEMORY_LIMIT_MB=1024` e `PERCIVAL_MCP_PIDS_LIMIT=256`, `init`,
>   `read_only`, tmpfs `/tmp`, `cap_drop ALL`, `no-new-privileges`, healthcheck do broker,
>   `mem_limit`/`memswap_limit` 512m, `stop_grace_period 30s`, `restart unless-stopped`,
>   `group_add` com `socket_gid` e `token_gid` e label `INSTALLATION_LABEL` nos três
>   serviços. Gateway com `PERCIVAL_BROKER_EXPECTATION=sidecar`, `group_add` com
>   `token_gid`, envs de token/GID/segredo e binds de estado, `Work`, raiz de segredos
>   e entrada RO do gestor (`create_host_path: false` em todos). Validar tudo no
>   `config --quiet` e `config --format json` e verificar em runtime (via exec nos
>   contêineres) UIDs/GIDs/grupos efetivos e ausência de socket no gateway. Nunca
>   definir `PERCIVAL_DISPOSABLE_ENGINE29`.
> - Grupo `token_gid`: `resolve_token_gid` escolhe grupo privado do usuário (ex.
>   `gid` primário quando `gr_name == pw_name` e `gr_mem` ⊆ `{username}`), nunca `0`
>   nem `socket_gid`; recusa com orientação acionável se não houver (sem fallback
>   para grupo `docker`). `socket_gid` lido por `os.stat` real do socket.
> - Arquivos no host sob a exclusão da etapa protegida: token `<state>/mcp-docker/broker-token`
>   `0640` dono UID gateway e grupo `token_gid` (gera `secrets.token_hex(32)` se ausente;
>   se existente e válido, preserva o valor e só ajusta grupo/modo para o par, validando
>   sempre com `check-token` do produto == `ok`); política derivada do bundle em arquivo
>   `0444` fora de `compose/<geração>` endereçado por `brokerPolicySha256` (não symlink,
>   conferido `validate_policy`); raiz de segredos fora de `state`/`Work` com `0710` e
>   grupo `token_gid` (ancestrais que criarmos `0710`, ancestrais pré-existentes só
>   verificados) e prova com arquivo sintético `0444` de travessia pelo broker e leitura
>   com bind individual RO para o UID do app (escrita recusada), removendo o probe
>   depois. Dados novos de Notes/Khan em caminhos dedicados fora das raízes protegidas
>   (ex. sob `<profile>/.local/share/pblabs/percival/...`) só para servidores elegíveis
>   (sem bind de dados ainda), com dono/UID do app preparado por helper root descartável.
> - Ajustes de suporte ao sidecar em `lifecycle.py`, `activation.py` (`allowed_sidecars`)
>   e `recovery.py` (reativar par e conferir imagem do broker local antes de parar writers).
>   Novos módulos de stage/assets precisam ser ASCII-only, sem `'''` e sem `Path(__file__)`
>   no topo, e entrar em `STAGE_MODULES` e `build_install_assets.MODULES` na ordem de
>   dependência, com `bootstrap/install-percival.{sh,ps1}` regenerados e `--check` verde.

### 2.2 · Entrega ao gestor e migração

- [x] Entrega ao gestor e migração implementadas na IaC (`f451b26`, assets `94f2cd8`).

O `manager_driver.py` chama `DockerMcpService` no gateway. O gestor e o broker
controlam o ciclo de vida
dos quatro MCPs. O caminho core-only dispensa essa integração.

- Entrada somente leitura fora do estado: `<record_dir>/manager-input` escrito pela
  etapa protegida com diretório `0555` e arquivos `0444` (`official-set.json` com
  `composition["officialSet"]`, `receipt.json` com o recibo validado e
  `delivery.json` com `installationId`, `engineId`, `compositionSha256` da
  composição completa, `officialSetSha256`, `receiptSha256` e autorização do
  bootstrap). Montada no gateway com `read_only: true` e `create_host_path: false`
  em `/run/percival-release` — bind `ro` impede escrita inclusive do próprio UID
  (gateway tem `cap_drop ALL` e `no-new-privileges`, sem `CAP_SYS_ADMIN` para
  remontar), protegendo contra a sessão do agente. O driver verifica dentro do
  gateway que o mount tem `ST_RDONLY`, modos e hashes batem, `validate_composition`
  passa e Engine/receipt batem com a sessão.
- Vínculo e exclusão: roda sob o `preflight` (writer network e claim validados na
  etapa protegida) e só depois da confirmação do bootstrap (`guided` ou
  `--non-interactive`), com `delivery.json` atestando `installationId` do registro e
  `engineId` da sessão; `register_official_set` chama `verify-local` para os 4 pins
  e o driver confere também que o `imageId` revalidado pelo broker bate com o do
  recibo. Config sempre escrita pelos métodos de `DockerMcpService` (`FileLock` +
  CAS + journal + backup), nunca editando `config.json` na mão.
- Schema 2 e migração schema 1:
  - Instalação nova (`config.json` criado nesta execução, sem servidores prévios):
    `migrate_schema` tipada (com backup) + `register_official_set` em schema 2,
    cobertos pela autorização da instalação.
  - Upgrade schema 1 (consulta a `mcpDocker` em `config.json` e `schemaVersion`/
    `revision` no gestor): se `revision` conhecida antes, pedir na confirmação da
    instalação — `explain_guided` mostra migração com backup na revisão N e o `y` único
    de `confirm_guided` autoriza (condicional a o bundle ser schema 3, sem alterar o
    cancelamento antes do download); em `--non-interactive` só com flag explícita
    `--authorize-mcp-migration`. Se `revision` só for conhecida depois ou divergir da
    pré-autorizada, pedir no passo de migração antes de alterar estado (somente com
    TTY, prompt explícito referente à revisão N). Confirmação aplicável gravada em
    `<record_dir>/mcp-migration-authorization.json` (`0600`, não contém segredo:
    revisão, confirmação `official-migrate:N:<hash>` e hash da composição) é reusada
    na retomada quando `installationId`, composição e `revision` ainda batem. Sem
    autorização: recusar com `outcome=reconciliation` (exit 11) **antes** de parar
    writers ou migrar, preservando a geração anterior intacta. O driver repete o
    check de `expectedRevision`/`confirmation` sob CAS antes de chamar `migrate_schema`.

#### Decisões por servidor

O `apply` relê `load_config` para o CAS a cada chamada. Todos os MCPs usam
`mounts: []`. Conflitos de ID ou ownership exigem resolução explícita.

| Situação | Ação do gestor |
| --- | --- |
| Desativado ou `ready` ativo e rodando sem mudança | Preservar configuração e intenção, sem reconfiguração nem reteste. |
| Notes/Khan recém-registrados | Preparar bind dedicado e passar `data_source` e `environment={}` para `configure_official`. Testar e publicar com `test_official(publish=True)`. |
| Habilitável com requisitos presentes, pendência de teste ou troca de imagem | Preservar bind elegível e env com `data_source=None` ou preparar o dedicado quando necessário. Limpar contêiner próprio residual via `hydrate`/`deactivate` antes do `probe`, evitando 409. Testar e publicar preservando a configuração existente. |
| AgentMail/Deep Research sem configuração | Manter apenas o registro. A ativação posterior faz o teste e a publicação pelas mesmas operações tipadas, com cobertura do modelo do gestor e evidência do Plano 18. |

Colher os quatro resultados mesmo se um teste falhar com `problem` e
`test-failed`. Exportar capacidades com `export_capabilities()` ao concluir.

Para instalações novas, usar os perfis da tabela inicial. Khan usa
`KHAN_WORKSPACE_DIR=/data`, `KHAN_ENABLE_LOCK=true`, calendário `nanobot`,
fuso `America/Sao_Paulo` e SIGTERM com 15 s de graça. O acesso externo dos
apps em `bridge` depende da rede do host. Os tetos padrão são 1 GiB e 256
processos, verificados com carga sintética gerenciada. O deployment controla
limites superiores.

### 2.3 · Consolidação e saída

- [x] Consolidação e saída implementadas na IaC (`a0957ac`).

[Etapa protegida](../../../positronic-bean-IaC/scripts/installation_record.py)

#### Critérios de consolidação

`write_deployment_record` exige três verificações em conjunto.

1. **Gateway e broker.** `health_gate.wait_ready` correlaciona o gateway.
   O sidecar deve ser único, identificado por labels, com imagem e digest do
   recibo, health Docker `healthy`, UID/GID `65532:65532` e grupos efetivos
   esperados nos dois contêineres. Do namespace do gateway, o `BrokerClient`
   confere `ready=True` com prazo e sem pull. A chamada sem token recebe 401
   e `catalogAcquisitionSupported` confirma a política válida montada.
2. **Imagens e registros.** Revalidar os quatro pins pelo recibo e pela operação
   `verify-local`. Exigir os quatro resultados do gestor com estado e rótulo
   consistentes.
3. **Resultado dos MCPs.** Na instalação limpa, Notes e Khan exigem teste de
   `initialize`, `tools/list` e chamada segura, com `ready`, `lastTest=passed`,
   `active` e tools publicadas. AgentMail e Deep Research ficam
   `awaiting-configuration`, inativos e sem tools. Para os dois pendentes,
   `dockerObservation=container-missing` e `inspect-owner=absent` comprovam a
   ausência de contêiner. Nas reexecuções e trocas, preservar pendências e aceitar
   a desativação deliberada, inclusive de Notes e Khan.

Imagem ausente, resultado incompleto ou falha de prontidão de Notes/Khan
elegíveis bloqueiam a geração. Para um MCP antes pronto, registrar `condition`
com a classificação da falha. Pin trocado, app isolado em `network="none"`,
imagem ausente ou broker indisponível indicam regressão da candidata. App em
`bridge` com pin inalterado, broker e contêiner íntegros pode indicar falha de
terceiro. A regressão preserva o `deployment.lock` saudável e aciona recuperação
se a troca já parou os escritores. Falha externa mantém o core saudável e mostra
o app **Com problema**, com motivo e próxima ação.

#### Contrato de saída

- **Registro privado.** `mcp-installation-result.json` (`0600`) reúne broker,
  gate e projeções redigidas. `write_status` e `read_status` aceitam
  `mcpResults` opcional, ausente no perfil core-only. A retomada reporta os
  estados também em `conclude_activation` e `already`.
- **Automação.** O bootstrap acrescenta `percival-install: mcp <json>` por app
  e `mcp-summary ...`, preservando `result=`, `state=`,
  `diagnosis stage=... action=...`, stderr e códigos de saída. `--inspect`
  permanece somente leitura e sem linhas MCP. Campos por app: `serverId`,
  `name`, `status`, `statusLabel`, `intent`, `lastTest`, `toolsCount`, `missing`
  (nomes de requisitos), `containerPresent`, `problemCode`, `reason`,
  `reasonText`, `nextAction`, `nextActionText` e `condition` quando aplicável.
  Motivos e próximas ações vêm do código, com omissão de valores de env e
  caminhos privados.
- **Terminal guiado.** Mostrar nome, rótulo do gestor e, em caso de problema,
  motivo e próxima ação. Os rótulos em português são **Pronto**,
  **Aguardando configuração**, **Desativado** e **Com problema**. Orientar a
  configuração dos pendentes na WebUI do Plano 20, disponível sem provedor de
  modelo. A Fase 4 usa este resultado para compor o resumo final.

## Fase 3 — Reexecução, atualização e recuperação

O registro de pausa de 2027-01-01 corresponde a esta fase. A revisão IaC
`93f3982` usa os contratos de `DockerMcpService`, `BrokerClient` e `load_config`
do pacote `nanobot`.

### Código entregue

- [x] **3.1 · Implementar identidade da composição e reexecução.**
- [x] **3.2 · Implementar coordenação dos escritores, backup e retomada.**
- [x] **3.3 · Implementar recuperação com a geração preservada.**

[[#Implementação da Fase 3|Detalhes da implementação]]
· [[#Verificação das Fases 1 a 3|Verificação já executada]]

### Ensaio integrado em DinD

Usar Engine rootful 29.10.1 descartável, com socket local, diretório de trabalho
no mesmo caminho absoluto e perfil isolado da instalação ativa. Validar o grupo
dedicado do token pelo contrato de `resolve_token_gid`. Uma simulação do contexto
ou socket no host auxiliar deve preservar esse contrato no DinD.
[[#Sondagens do host e do DinD|Sondagens e limites do host]]

O core candidato precisa conter `official_set.py` e `service.py` atuais.
A imagem publicada `0.2.5-3b15a6f` serve de origem core-only no teste de
upgrade e recuperação. Ela não contém `official_set.py`. As imagens locais
`percival-mcp-broker:plan18-local-gates` e `plan18-fase4-cancel` tiveram o
`officialSetSha256` conferido em 2027-01-01. Usar registry OCI local isolado,
com TLS/CA própria, para servir os builds locais com `RepoDigests` verificáveis
e manter os validadores de release. Fazer pull anônimo dos quatro MCPs e do
core público usado no ensaio pelos pins, dentro do DinD. A sondagem mostrou
que `docker save`/`docker load` perde `RepoDigests`.

- [x] **Ativação ponta a ponta da Fase 2.** Subir o par pelo Compose renderizado
  e validado. Confirmar os estados da instalação limpa, `capabilities.lock`,
  ferramentas de Notes e Khan publicadas e uma chamada segura via
  `MCPProvider`. Verificar recusa de migração de schema 1 sem autorização,
  preservando os bytes de `config.json`, e migração autorizada com backup.
  Guardar o roteiro reproduzível e a evidência em
  `docs/reports/evidence/plan19-fase2/` da IaC, identificando pulls públicos
  e builds locais. Registrar antes/depois da instalação `host-percival` e
  dos contêineres do Plano 18 para comprovar que a rodada os preservou.

  **Provedo em 2027-01-01** no Engine rootful `29.10.1` descartável, com
  perfil isolado e sem tocar no host: o par sobe pelo Compose renderizado e
  validado, o gestor registra os quatro MCPs, Notes e Khan ficam **Pronto**
  com 12 ferramentas publicadas cada, AgentMail e Deep Research ficam
  **Aguardando configuração** sem contêiner, o `capabilities.lock` é
  exportado e o `deployment.lock` registra a composição. A chamada segura
  pelo `MCPProvider` do gateway vivo respondeu para Notes e Khan. A migração
  de schema 1 é recusada sem autorização no bootstrap (exit 2) e na etapa
  protegida (exit 11), com os bytes de `config.json` preservados, e
  autorizada ela migra com backup verificado dos bytes originais. Os 28
  contêineres relevantes do host foram comparados antes e depois, sem
  nenhuma diferença. O ensaio exigiu três correções da IaC, registradas em
  [[#Correções de integração da Fase 3]].
  [Evidência e roteiro](../../../positronic-bean-IaC/docs/reports/evidence/plan19-fase2/README.md)
- [ ] **3.1 · Validar identidade e reexecução em DinD.** Trocar apenas o broker ou apenas um
  MCP/perfil com digest do core idêntico e verificar a seleção de nova geração.
  Trocar só bootstrap e comprovar reuso pelos IDs dos contêineres e registro
  dos hashes do asset e do bundle. Reexecutar uma composição já aplicada e
  verificar digests ativos, credenciais, diretório escolhido, vault, calendário
  e desativação preservados. [Registro de deployment](../../../positronic-bean-IaC/scripts/deployment_lock.py)
  · [Reconciliação](../../../positronic-bean-IaC/scripts/installation_record.py:1757)
- [ ] **3.2 · Validar escritores e retomada em DinD.** Comprovar a ordem de parada,
  backup verificado, migração e retomada por componente e contrato de dados.
  Interromper a operação entre commits do gestor e consolidação, reconciliar
  o journal e retomar sem duplicar contêineres ou perder dados. Verificar
  preservação de vault, calendário, arquivos privados e outros binds persistentes
  aplicáveis, incluindo a desativação após upgrade. Usar como base os casos de
  recriação de Notes e Khan, backup/restore do AgentMail no schema 2 com
  intenção preservada e timeout/cancelamento do Deep Research sintético.
  [Evidências do gestor](evidencias/plan18-fase4/README.md)
- [ ] **3.3 · Validar recuperação local em DinD.** Fazer upgrade a partir do perfil anterior
  sem sidecar. Usar `--operation recover` para voltar à última geração aceita
  com receita, composição e imagens preservadas, e exercitar a volta A↔B.
  Verificar a reconciliação dos MCPs antes da remoção do broker e a recusa real
  de `load_config` diante de `officialLifecycle` no core de destino, seguida
  de recuperação pelo backup verificado. Distinguir retorno de imagem de
  restauração de dados por app. Verificar a recusa diagnosticável por estado
  incompatível, imagem anterior ausente ou identidade ambígua, preservando os
  dados. [Recuperação](../../../positronic-bean-IaC/scripts/recovery.py)
- [ ] **Documentação operacional da IaC.** Alinhar os novos campos e estados
  em `docs/deployment-lock.md`, `docs/recovery.md`,
  `docs/installation-record.md` e `docs/state-backup.md` antes de fechar a
  fase.

## Fase 4 — Experiência guiada no terminal e primeiro acesso

### Diagnóstico da sessão da v0.2.5

- **Retomada.** `outcome=resume` e `verdict=resumable` confirmam o percurso.
  Após a confirmação, o instalador encontrou os dados, configurou a senha e
  iniciou o gateway. A repetição de `stage=state` e a mistura entre narrativa
  e eventos do bootstrap, da etapa protegida e do launcher obscurecem o ponto
  de retomada. O cabeçalho mostra a versão da distribuição (`0.2.5`) e a
  imagem informa `product_version=0.2.3`, sem explicar os dois campos.
  [Asset v0.2.5](../../../positronic-apps/releases/v0.2.5/install-percival.sh)
  · [Bootstrap](../../../positronic-bean-IaC/scripts/install_bootstrap.py:407)
  · [Reconciliação](../../../positronic-bean-IaC/scripts/installation_record.py:1795)
- **Idioma e cópia.** `auth init` apresenta a senha em inglês. O launcher
  orienta o `PATH` em inglês e o resumo repete a orientação em português.
  O `textwrap` quebra o caminho que o usuário precisa copiar.
  [Senha](../../nanobot/cli/auth.py:54)
  · [Launcher](../../../positronic-bean-IaC/scripts/installed_client.py:265)
  · [Quebra de linhas](../../../positronic-bean-IaC/scripts/install_bootstrap.py:318)
- **TUI.** A sessão enviada mostra a mensagem para reconectar e usar
  `/sessions`, seguida da volta ao shell. A mensagem ocorre na saída ou
  desconexão. O trecho não permite identificar a causa do encerramento.
  [Saída da TUI](../../tui/src/index.ts:92)

### Implementação e aceite

- [ ] **4.1 · Confirmação.** Apresentar Percival, operação em linguagem natural,
  versão da distribuição, caminhos efetivos de dados e projetos em linhas
  próprias e resumo das dependências da Fase 5. Nomear as quatro integrações
  e o download do agente, do broker e das imagens dos MCPs pelo Docker Hub.
  Explicar que a senha da instância pode ser pedida no terminal e que as
  credenciais externas entram pela WebUI. Fazer uma confirmação guiada,
  com Enter para cancelar e sem prompts por MCP. Usar versões internas e
  identidade da composição no diagnóstico.
  [Confirmação atual](../../../positronic-bean-IaC/scripts/install_bootstrap.py:454)
- [ ] **4.2 · Progresso.** Dar cabeçalho, espaço entre blocos e resultado
  explícito a cada etapa, na ordem abaixo. Mostrar uma linha por imagem com
  download ou reaproveitamento verificado. Em tarefas demoradas, mostrar o
  item em andamento e tempo decorrido ou contagem de imagens. Pausar a
  animação compatível durante a senha. Manter linhas estáticas em `TERM=dumb`,
  respeitar `NO_COLOR` e funcionar em terminais estreitos sem exigir Unicode.
  Marcar conclusão a partir do resultado real, inclusive em retomadas.
  Compartilhar idioma, confirmação e formato entre os pontos de entrada da
  Fase 5 e o bootstrap Python de biblioteca padrão dos dois assets.
  [Bootstrap compartilhado](../../../positronic-bean-IaC/docs/install-entry-assets.md)
- [ ] **4.3 · Retomada e falhas.** Usar eventos tipados da aquisição, etapa
  protegida e launcher. Mostrar **Retomando instalação** após a decisão de
  reconciliação e resumir uma vez o ponto de retomada e os dados comprovadamente
  preservados. Em falha, informar etapa, componente, o que foi ativado e a
  próxima ação. Se a retomada for segura, fornecer o comando do asset com
  argumentos públicos reusáveis e escapados. Usar opção explícita de diagnóstico
  e log privado existente, com redação nas duas saídas. Preservar campos,
  canais, códigos de saída e inspeção somente leitura de `--non-interactive`
  e `--inspect`, com testes dos consumidores e da extensão MCP do item 2.3.
  [Resultados atuais](../../../positronic-bean-IaC/scripts/install_bootstrap.py:411)
  · [Log privado](../../../positronic-bean-IaC/scripts/deployment_lock.py:675)

- [ ] **4.4 · Senha e primeiro acesso.** Propagar PT/EN/ES para `auth init` e
  para o cliente. No prompt, explicar a digitação oculta e o uso da senha no
  navegador e terminal. O componente de autenticação lê a senha com TTY e
  mantém a senha fora do bootstrap. Reutilizar e informar quando o verificador
  existente for válido. Dar orientação específica para falta de TTY ou
  credencial inutilizável. Distinguir erro de login, conexão indisponível,
  falha de inicialização e saída normal da TUI. Orientar `/sessions` ao reabrir.
  [Credencial](../../../positronic-bean-IaC/scripts/credential.py)
  · [Login da TUI](../../tui/src/client/instance-login.ts:54)
- [ ] **4.5 · Resumo final.** Mostrar o estado do Percival e uma linha por MCP
  do item 2.3. Exibir o endereço do navegador e, quando houver cliente, o
  comando em linhas copiáveis. Usar `percival` se resolver para este launcher
  e o caminho integral escapado se estiver fora do `PATH` ou em conflito.
  Orientar o `PATH` uma vez, sem editar o perfil. Verificar cliente e launcher
  no Linux x86-64. Em macOS e Windows, exibir apenas a WebUI enquanto não houver
  cliente publicado. Se o launcher previsto falhar, indicar a WebUI e o caminho
  de retomada da instalação do cliente. Informar que a URL abre na máquina do
  serviço, orientar túnel SSH para navegador remoto e indicar a configuração
  dos MCPs pendentes na WebUI, disponível sem configurar provedor de modelo.
  [Configuração na WebUI](20-2026-12-28-percival-skill-configuracao-mcps.md#fase-1--estado-e-configuração-na-webui)
- [ ] **4.6 · Exercitar a experiência no terminal real.** Usar os testes dos assets, da etapa de
  credencial, do launcher e da TUI com PTY. Cobrir instalação limpa, cancelamento antes do download,
  reaproveitamento das imagens, retomada após falha no pull de um MCP, falha de ativação, senha nova
  e preservada, terminal estreito, idioma PT/EN/ES, modo sem cor e execução sem TTY. Verificar que
  comandos com espaços e URLs continuam copiáveis, que a tela não mostra marcadores de diagnóstico
  no modo guiado padrão e que a saída de automação continua consumível. No caso de primeiro acesso,
  verificar a abertura da TUI após o login e o retorno esperado ao shell nos alvos com cliente
  publicado. Em cada alvo, verificar o acesso à área MCP na WebUI sem provedor de modelo. Usar a
  transcrição redigida da sessão da fase 9 como evidência do fluxo completo.
  [Testes da IaC](../../../positronic-bean-IaC/tests/test_install_assets.py)
  · [Testes PTY da TUI](../../nanobot/channels/websocket/tests/test_installed_tui_pty.py)

**Ordem das etapas no terminal**

1. Preparar dependências e verificar o pacote
2. Obter imagens do Docker Hub
3. Preparar dados e acesso
4. Iniciar e verificar o Percival

> [!example]- Exemplo de rodapé no Linux com o launcher fora do PATH
>
> ```text
> [OK] Percival em execução
>
> Integrações incluídas
>   Notes            Pronto
>   Khan Calendar    Pronto
>   AgentMail        Aguardando configuração
>   Deep Research    Aguardando configuração
>
> Abrir no navegador da máquina onde o Percival foi instalado
>   http://127.0.0.1:8765
>   Para configurar as integrações pendentes, abra a área MCP na WebUI.
>
> Abrir no terminal
>   "$HOME/.local/bin/percival"
>   Para usar só percival, adicione "$HOME/.local/bin" ao PATH do seu shell.
> ```

## Fase 5 — Preparação de dependências no instalador

- [ ] **5.1 · Preparar o ponto de entrada que funciona sem Python.** Alterar os templates Bash
  e PowerShell e regenerar os assets pela IaC. Detectar SO, arquitetura, Python utilizável,
  capacidade do `gh` e presença de Docker e Compose antes de propor alterações. Se o script
  tiver sido baixado pelo navegador, aceitar o mesmo fluxo a partir do arquivo local. Documentar
  no guia como baixar e conferir o hash do asset antes de executá-lo, incluindo a alternativa
  ao `curl`. Antes de propor alterações, validar `PERCIVAL_PYTHON` quando definido e orientar
  a correção de um override inválido. Revalidar e selecionar o interpretador depois da
  preparação. O ponto de entrada transfere ao bootstrap a decisão daquela execução e evita
  pedir a mesma confirmação outra vez. [Templates](../../../positronic-bean-IaC/scripts/templates)
  · [Gerador](../../../positronic-bean-IaC/scripts/build_install_assets.py)

- [ ] **5.2 · Apresentar e aplicar a preparação em ordem.** Na confirmação da fase 4, mostrar
  o que já atende, os componentes que serão instalados, a origem dos pacotes e onde pode haver
  elevação. Usar a autorização da execução para o preparo local previsto. A oferta pública de
  instalação automática do Docker depende da decisão de Bill para esse percurso e do aceite
  do perfil na fase 9. Após o consentimento, preparar Python e `gh` para executar o verificador.
  Em seguida, verificar a atestação e a composição da release. Só então instalar ou iniciar o Docker quando
  necessário, usando a matriz do Plano 18, e revalidar acesso com o usuário do Percival. Dividir
  o preflight atual para que a verificação de procedência possa rodar antes da preparação do
  Engine. Usar repositórios de pacotes assinados ou artefatos oficiais de versão fixada com
  assinatura ou digest esperado obtido de fonte confiável. Conferir no `gh` a capacidade de
  executar `gh attestation verify` com `--bundle` e `--signer-workflow`, preservando o
  fluxo atual de verificação do bundle público e a política para repositório e signatário.
  [Decisão de instalação da IaC](../../../positronic-bean-IaC/docs/decisions/2026-12-06-user-machine-install-and-percival-docker-installer.md#instalador-docker-do-percival)
  [Política de procedência](../../../positronic-bean-IaC/docs/decisions/2026-10-30-iac-a011-bundle-provenance.md)
  · [Verificação no GitHub CLI](https://cli.github.com/manual/gh_attestation_verify)

- [ ] **5.3 · Manter a preparação retomável e limitada.** Elevar apenas as operações nativas que
  precisarem de privilégio. Caso o usuário cancele a elevação, haja conflito de pacotes, falte
  permissão ou seja necessário reiniciar ou abrir nova sessão, indicar o que já foi preparado
  e exibir o comando do mesmo asset para retomar. Na reexecução, redetectar o estado do host e
  reaproveitar componentes válidos. Preservar instalações existentes, contextos Docker e dados.
  Manter `--inspect` somente leitura e o contrato de `--non-interactive` sem instalações ou
  solicitações de elevação implícitas. Em ambos os modos, retornar o requisito faltante e a
  orientação de preparo, preservando a saída estruturada aplicável. Em recuperação, manter
  o uso da geração local preservada da fase 3, inclusive quando o registry estiver indisponível.
  Testar essas invariantes com gerenciadores de pacotes simulados antes de ensaiar a mutação
  em hosts descartáveis.

A preparação dos três alvos usa o perfil de entrada do Plano 18 para validar o
daemon e o Compose e identificar a plataforma OCI do bundle. A oferta automática
é habilitada por alvo após o aceite da Fase 9.
[Perfil de entrada para o instalador](18-2026-12-28-percival-runtime-mcps-incluidos.md#perfil-de-entrada-para-o-instalador)

## Fase 6 — Dependências no Linux x86-64

- [ ] **6.1 · Implementar a preparação por APT.** Usar Ubuntu 24.04 LTS x86-64 como primeiro
  candidato para o provisionamento automático. Detectar distribuição e versão por `/etc/os-release`
  e arquitetura pelo host. Instalar Python compatível e `gh` por fontes assinadas aplicáveis.
  Para o Docker ausente, habilitar a fonte oficial com chave vinculada àquela origem e instalar
  Engine, CLI e plugin Compose na combinação qualificada. Resolver conflitos de pacotes e
  versões incompatíveis como diagnóstico antes de executar alterações. Em distribuições fora
  da matriz de provisionamento, preservar a instalação do Percival com dependências já válidas
  ou indicar o preparo manual. [Instalação do Engine por APT](https://docs.docker.com/engine/install/ubuntu/)
  · [Pacotes do GitHub CLI](https://github.com/cli/cli/blob/trunk/docs/install_linux.md)

- [ ] **6.2 · Validar acesso ao daemon como usuário do Percival.** Distinguir serviço parado,
  contexto incompatível e falta de permissão. Obter consentimento explícito se for necessário
  adicionar a conta ao grupo `docker`, que concede privilégios equivalentes a root. Ensaiar a
  retomada em nova sessão quando a associação de grupo exigir. Fazer `docker info`, a validação
  do Compose e a instalação do Percival sob a conta original, incluindo a escrita efetiva em
  `~/.percival`, `~/Work` e nos diretórios dos MCPs. Exercitar host limpo, Engine já válido e
  a recusa de substituir um Engine em uso fora da matriz. [Acesso ao socket no Linux](https://docs.docker.com/engine/install/linux-postinstall/)

## Fase 7 — Dependências no macOS Apple Silicon

- [ ] **7.1 · Implementar a preparação no asset Bash.** Detectar Apple Silicon e a versão do
  macOS, resolver Python compatível e `gh` no host e tratar o caso de `python3` resolver para um
  shim incapaz de rodar. Quando faltarem, preparar o instalador oficial do Python e um artefato
  oficial e verificado do `gh` para o host. Disponibilizar esse percurso em um Mac sem Homebrew.
  Revalidar os executáveis mesmo quando ainda estiverem fora do `PATH` da sessão atual.
  [Python no macOS](https://docs.python.org/3/using/mac.html) · [Distribuição do GitHub CLI](https://github.com/cli/cli#installation)

- [ ] **7.2 · Integrar a instalação e a abertura do Docker Desktop.** Ao detectar que o Desktop
  está ausente, baixar o instalador oficial da arquitetura e versão qualificadas, verificá-lo
  e iniciar a instalação suportada pela Docker. Preservar o aceite de termos e as decisões de
  compartilhamento para o usuário no próprio Docker Desktop. Se já estiver instalado e parado,
  iniciar o aplicativo com o consentimento do fluxo. Aguardar prontidão por tempo limitado ou
  orientar a retomada, sem trocar o contexto global para forçar a seleção. Provar o bind dos
  caminhos reais do perfil do usuário, inclusive com espaços, e o suporte às seis imagens pelo
  perfil de execução escolhido no Plano 18. [Docker Desktop no macOS](https://docs.docker.com/desktop/setup/install/mac-install/)
  · [Runtime em Docker Desktop](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-5--qualificar-o-runtime-em-docker-desktop)

## Fase 8 — Dependências no Windows 11 x64

- [ ] **8.1 · Implementar a preparação no asset PowerShell.** Usar o ponto de entrada nativo
  com as versões de PowerShell declaradas na matriz e preservar as políticas locais de
  execução. Obter Python e `gh` por instaladores oficiais verificados, usando os modos por
  usuário quando o fornecedor os suportar. Redetectar `py` e `python` no perfil original após
  a instalação e distinguir alias da Microsoft Store de um interpretador válido. Exercitar
  o acesso sem gerenciador de pacotes adicional, perfis com espaços no caminho e a orientação
  quando a política do host impedir a execução do asset baixado.
  [Python no Windows](https://docs.python.org/3/using/windows.html) · [Distribuição do GitHub CLI](https://github.com/cli/cli#installation)

- [ ] **8.2 · Preparar o backend e o Docker Desktop.** Detectar disponibilidade de virtualização
  e do WSL 2 no host. Quando o backend precisar de habilitação ou atualização, executar o
  percurso suportado com autorização e indicar eventual reinício. Retomar pelo mesmo asset
  após o login. Baixar, verificar e iniciar o instalador oficial do Docker Desktop quando
  ausente, com o aceite de termos pelo usuário. Aguardar o Engine local com containers Linux
  e distinguir daemon indisponível, backend inadequado e permissão insuficiente. O script
  continua no PowerShell do Windows. Exercitar o named pipe, o compartilhamento dos caminhos
  do host, a ACL dos temporários e o loopback do gateway.
  [WSL 2 no Windows](https://learn.microsoft.com/en-us/windows/wsl/install)
  · [Docker Desktop no Windows](https://docs.docker.com/desktop/setup/install/windows-install/)

## Fase 9 — Homologação por sistema

Linux x86-64 abre a rodada. macOS Apple Silicon e Windows 11 x64 exigem
sessão real com Docker Desktop local. O aceite vai do host limpo ao primeiro
acesso e à gestão dos MCPs na mesma sessão por alvo, compartilhada entre
instalador, runtime do Plano 18 e fluxo integrado do Plano 20. Quando o ambiente
ou backend bloquear a execução, manter o perfil pendente na ficha da IaC.
[Roteiro, fixtures e recusas do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#preparação-da-rodada-do-item-53)

### Antes da publicação

- [ ] **Candidata e recusas.** Gerar os assets pela IaC e vincular o core do
  Plano 20, o broker e os quatro MCPs à mesma ficha. Validar manifesto,
  `--inspect`, receita, procedência e identidade dos seis artefatos.
  Exercitar bundle alterado, falha parcial no pull, Engine incompatível e
  ausência de broker válido. Demonstrar a retomada e a preservação da geração
  anterior nas falhas pré-ativação. Registrar os SHAs, os digests, os hashes
  e o alcance dos checks de Percival, IaC e imagens. Resolver os gates
  aplicáveis e registrar SBOM, scan e triagem do broker da candidata exata.
  Registrar quais artefatos já permitem pull anônimo.
- [ ] **Host limpo.** Começar fora dos checkouts, com conta comum, Docker
  ausente ou despreparado e Python e `gh` ausentes ou incompatíveis segundo
  o perfil. Registrar os hashes do asset e do bundle desde o download até o
  primeiro acesso. Verificar procedência antes do preparo nativo do Docker
  e registrar a fronteira até o primeiro pull. Exercitar ação nativa,
  retomada após troca de sessão ou reinício e reuso das dependências sem
  reinstalação. Usar fixtures de CI para os caminhos e recusas reproduzíveis.
  [Matriz da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#matriz-de-qualificação-e-acesso)
- [ ] **Primeiro uso e MCPs.** Conferir os seis pins, iniciar o par, fazer
  login, usar a WebUI sem provedor de modelo e abrir o launcher quando houver
  cliente para o alvo. Conferir os quatro estados esperados e a disponibilidade
  da skill. Usar as fixtures dos Planos 18 e 20 para configuração, chamadas
  seguras, desativação e reativação. Em Desktop, verificar mapeamento canônico
  de binds, aliases, recusa de raízes protegidas e acesso efetivo aos dados
  e isolamento dos arquivos de segredo. Reusar a leitura real do AgentMail
  quando preservadas as condições da ficha e complementar a prova quando
  houver mudança. Usar serviços sintéticos para Deep Research.
  [Runtime do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-5--qualificar-o-runtime-em-docker-desktop)
  · [Aceite do Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md#fase-3--aceite-pelo-fluxo-real-do-cliente)
- [ ] **Persistência, atualização e recuperação.** Reiniciar daemon ou
  Desktop e reexecutar o instalador. Comprovar persistência, desativação
  mantida após reexecução e upgrade, e retorno à última geração compatível.
  Identificar as duas gerações usadas. Em perfis sem release anterior,
  usar duas gerações compatíveis para o ensaio. Cobrir mudança isolada de
  digest MCP e reusar essa prova entre alvos quando host, revisões e contrato
  não alterarem o resultado.

### Após a publicação autorizada

- [ ] **Homologação pública.** Após aprovação B13 da candidata exata e
  publicação autorizada por Bill, verificar os assets públicos, a atestação
  oficial e o pull anônimo pelos digests publicados. Exercitar o comando
  público e reusar a prova da sessão quando os bytes e o perfil forem os mesmos.
  Registrar na ficha da IaC SO, versão, shell, arquitetura, dependências,
  Engine, Compose, versão e backend do Desktop, digests, transcrição redigida
  e limites por alvo. Compartilhar a evidência com os Planos 18 e 20 e atualizar
  README, instruções geradas e tarefa recorrente conforme o suporte comprovado.
  [Governança B13](../percival-governance.md#b13-release-authority)
  · [Ficha da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#aceite-e-registro-por-release)

## Referências técnicas e evidências

### Ambiente e evidência herdada do Plano 18

> [!info]- Matriz preliminar, permissões e candidata anterior
>
> - **Linux nativo.** Omarchy 4.6.3 x86-64, Engine 29.10.1 e Compose v5.8.1
>   sustentam o desenvolvimento com daemon já disponível. O daemon também atende
>   à instalação existente. O Plano 18 reiniciou apenas o broker descartável e
>   comprovou a reconciliação ao abrir uma conexão do runtime, com releitura de
>   dados e desativação preservada. Reservar o reinício do daemon, a reexecução
>   do asset e o preparo por APT para a sessão em Ubuntu 24.04 LTS descartável.
>   O ISO disponível era 26.04.1. [Matriz Linux](18-2026-12-28-percival-runtime-mcps-incluidos.md#matriz-de-pré-qualificação--2026-12-31)
>   · [Recuperação do broker](18-2026-12-28-percival-runtime-mcps-incluidos.md#recuperação-após-reinício-do-broker-no-linux)
> - **Permissões e aquisição na fixture.** Sem elevação para criar grupo, a
>   fixture usou o GID do grupo `docker` para o token e as pastas de segredos.
>   O vault `0700` do Notes, de UID 65532, ficou inacessível à conta do host
>   e foi inspecionado por contêiner auxiliar. O helper `desktop` falhou por timeout
>   de GPG em builds e pulls, e a prova anônima usou configuração Docker
>   temporária. Verificar o grupo dedicado, a escrita pelos UIDs efetivos e a
>   aquisição anônima no contexto selecionado na rodada do instalador.
>   [Evidências do gestor](evidencias/plan18-fase4/README.md)
>   · [Achados da Fase 4](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-4--provar-o-contrato-de-cada-imagem-pelo-gestor)
> - **Desktop.** O Desktop Linux 4.103.0 iniciou com Engine 29.10.2, recusado
>   pelo gate. A sondagem descartável do socket exigiu grupo suplementar 0.
>   O compartilhamento recusou `/tmp`, e o broker também recusou a origem
>   compartilhada sob `/home` por falta de correspondência canônica entre o
>   caminho do cliente e o inventário da VM. A remoção de ACL no host
>   deixou o arquivo legível no contêiner sob `fakeowner`. Exigir prova do
>   mapeamento de caminhos e aliases, da recusa a raízes protegidas e do
>   isolamento dos arquivos de segredo no backend efetivo. Falta acesso a
>   um Mac arm64. A VM Windows 11 x64 está inacessível nesta sessão e ainda
>   requer confirmação de virtualização aninhada e WSL 2 com contêineres Linux.
>   Bill encerrou os itens 5.1–5.3 do Plano 18 com a evidência disponível.
>   [Ensaio Desktop Linux](18-2026-12-28-percival-runtime-mcps-incluidos.md#ensaio-do-item-52-no-docker-desktop-para-linux)
>   · [Limitações por sistema](18-2026-12-28-percival-runtime-mcps-incluidos.md#limitações-por-sistema)
> - **Candidata e gates herdados.** O release local `v0.2.5` contém a composição
>   de gateway e CLI. A última revalidação do
>   Plano 18 registrou tipagem, Ruff e testes focados aprovados. Os testes da
>   CLI passaram em cópia descartável com saída WebUI gravável. A suíte
>   ampla do Plano 18 continuava aberta com oito falhas reproduzidas na base
>   daquela revalidação. SBOM e scan do broker local são evidência daquele build. [Revalidação do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#revalidação-dos-gates-locais--2026-12-31)

### Sondagens do host e do DinD

> [!info]- Sondagens de 2026-12-31 e isolamento da instalação ativa
>
> - **Instalação ativa identificada no daemon do host.** Na sondagem rodavam
>   `percival-nanobot-gateway-1` (projeto `percival`, label de instalação `host-percival`,
>   portas 18790/8765, estado em `/home/bill/.percival` e registros em
>   `~/.config/pblabs/percival/`), um contêiner `percival-mcp-broker` ativo sem labels
>   Compose e contêineres MCP do Positronic e do gestor (`khan-calendar`, `agentmail`,
>   `weather`, `osm`, `deep-research` — IDs diferentes dos IDs oficiais). Nada disso foi
>   parado, reiniciado ou alterado.
> - **Três contêineres oficiais parados do Plano 18 Fase 4 no Engine do host.**
>   `percival-mcp-pblabs-percival-{notes,khan-calendar,deep-research}` (`Exited 143` há
>   ~4 h, labels `owner=percival` e `instance-id` UUID válido — `inspect-owner` do
>   broker os classifica como `owned`). Para um estado novo (`current is None`), o
>   `register_official_set` os trata como `conflict`. Para não apagar contêineres que
>   não foram criados nesta sessão, o ensaio real limpo da Fase 2 deve rodar num **DinD
>   29.10.1 isolado** (e não no Engine do host).
> - **Sem `sudo` sem senha.** `sudo -n true` exige senha (`groupadd` sem senha não
>   funciona). Conta `bill`: `uid=1000`, `gid=1000`, grupos suplementares `966(docker)`
>   e `998(wheel)`. `/` é `0755`, `/home` `0755` e `/home/bill` `0755` (`bill:bill`).
>   O grupo privado do usuário (`gid=1000`, nome `bill`, `gr_mem` ⊆ `{bill}`) atende
>   como grupo dedicado do par sem elevação e sem cair no grupo `docker` (966) nem em
>   root (0). Para pastas de dados com dono `65532:65532` (Notes), usar contêiner
>   auxiliar root sobre o bind do caminho dedicado (`chown`/`chmod` dentro do helper,
>   `--network none`, `--pull never`), como no Plano 18 — `chown` para outro UID falha
>   sem `CAP_CHOWN`. Em hosts onde `/home/<user>` seja `0700` sem acesso de grupo para
>   `token_gid`, verificar a travessia a partir do contêiner do broker e recusar com
>   orientação, sem `chmod` silencioso no `HOME`.
> - **Compose v5.8.1 `config --format json` (testado offline em tmpdir).**
>   `network_mode: service:nanobot-gateway` permanece `"service:nanobot-gateway"`;
>   `depends_on: [x]` vira objeto `{"x": {"condition": "service_started", "required": true}}`;
>   `group_add` é lista de strings; `ports` tem `published` como string (`"28790"`) e
>   `host_ip`; `read_only: false` é omitido no JSON e `create_host_path: false`
>   permanece; `image: "sha256:<64hex>"` também é aceito pelo Compose, mas a receita de
>   release deve manter a referência OCI imutável `repo:tag@sha256:…`.
> - **DinD 29.10.1 descartável.** Os recursos da sondagem foram removidos ao fim.
>   Socket dockerd nasce `0660` grupo `2375` (grupo `docker` interno do dind). Com
>   `docker run --privileged -v <host_dir>:/run/dockersock docker:29.10.1-dind dockerd
>   -G 1000 --host=unix:///var/run/docker.sock --host=unix:///run/dockersock/docker.sock`,
>   o socket `<host_dir>/docker.sock` aparece no host `0660 0:1000` e o usuário `bill`
>   (`gid` 1000) usa normalmente (`docker info` retorna ServerVersion `29.10.1`,
>   `OSType=linux`, `Driver=overlayfs`, `SecurityOptions` sem `rootless`). Como
>   `engine_selection.prove_local` aceita qualquer socket Unix local existente e
>   `Path.home()` respeita `HOME` (base também de `deployment_lock.private_directory`
>   e `distribution_compose.default_state_source`/`default_work_source`), dá para rodar
>   a etapa protegida real com `HOME` temporário e `DOCKER_HOST` apontando para esse
>   socket sem tocar em `~/.percival` nem em `~/.config/pblabs/percival` do host. Bind
>   do diretório de trabalho do host dentro do dind **no mesmo caminho absoluto**
>   (`-v <dir>:<dir>`) mantém as strings de caminho iguais para host, daemon interno,
>   gateway e broker. `docker save <repo>@sha256:…` seguido de `docker load` **não**
>   preserva `RepoDigests`; `docker pull` anônimo real dentro do dind foi testado para
>   Khan `0.4.4` e baixou e registrou `RepoDigests` e `linux/amd64` corretos.

### Contratos herdados do runtime

> [!info]- Operações tipadas, concorrência, token, mounts e prontidão
>
> - **Operações tipadas do gestor (`nanobot/mcp_docker/service.py`).**
>   - `migrate_schema(expected_revision, expected_confirmation)`: confirmação fixa
>     `MCP-Docker-v1-to-v2`, CAS por `section.revision` sob `FileLock`, backup
>     `mcp-docker/backups/schema-v1-<ts>-<rand>/` (`config-v1.json` + `manifest.json`
>     com SHA-256), define `schema_version=2` e `installation_id` (uuid) e incrementa
>     a revisão.
>   - `register_official_set(expected_revision, expected_confirmation, composition, installation_id)`:
>     aceita só `official_set.composition_document()` (`validate_composition` por
>     igualdade exata). Em schema 2 exige `installation_id` igual ao do gestor e
>     confirmação `registration_confirmation(installation_id, revision)`
>     (`official:<installationId>@<revision>:<officialSetSha256>`); em schema 1 exige
>     `migration_confirmation(revision)` (`official-migrate:<revision>:<hash>`) e já
>     migra com backup na mesma transação. Ordem interna segura: CAS e confirmação,
>     `_classify_official` (conflitos antes de escrever), `verify-local` no broker para
>     os quatro pins (`repositoryDigest`, `platform` e `pulled == "false"`) e só então
>     aplica registros. `change` por servidor: `register`, `unchanged`, `image-replacement`
>     ou `conflict` (ID com outro repositório, contêiner `foreign`, ou contêiner `owned`
>     sem registro atual no gestor). Se schema 2, `official_release` já igual e todos
>     `unchanged`, retorna `status="unchanged"` sem incrementar revisão. Não chama
>     `install`, `probe` nem `activate`; registros novos usam `host_for_registration`
>     (`mounts: []`, `network` do perfil, `env` e `app_mounts` vazios) e `active=False`.
>     O branch `image-replacement` preserva `configurations[sid]`, desativa e zera
>     tools/teste, e mantém `intent` se era `disabled` (senão passa para `unset`).
>   - `configure_official`: confirmação `expected_confirmation == server_id`; grava
>     config tipada sem publicar tools e zera `last_test` para `untested`. Não mexe em
>     `life.intent` (ao contrário de `service.act("deactivate")`, que grava
>     `intent="disabled"` via `_record_official_shutdown`). Com `data_source` explícito,
>     `apply_data_source` substitui `env` pelos `plain_env` default e cria o `app_mount`
>     de dados (`kind="data"`, gravável); com `data_source=None` e bind de dados já
>     existente, preserva `app_mounts` e `env` do operador e só completa defaults
>     ausentes. Se `current.active`, chama `broker.deactivate` direto no cliente do
>     broker (exige entrada em `_STORE` do broker, ver abaixo).
>   - `test_official`: exige `active=False` e `missing_requirements` vazio. Chama broker
>     `probe` com `leave_running=publish`: o broker executa `initialize`, `tools/list` e
>     `tools/call` de `probe_tool` (`arguments={"query": "synthetic"}` para
>     `research_quick_search`, `{}` para os demais). Sucesso com `publish=True` publica
>     `current.tools`, `active=True`, `state="running"`, `life.intent="enabled"`,
>     `last_test="passed"` na `server.revision` nova (revisão de `server` é incrementada).
>     Falha marca `last_test="failed"` e `problem_code="test-failed"`, salvos em
>     `config.json`, o que projeta `status="problem"`, `label="Com problema"`.
>   - `project_lifecycle` (`official_set.py`) combina intenção e observação do broker:
>     `disabled` quando `intent="disabled"`; `problem` quando `last_test="failed"` ou
>     `problem_code`, ou em falha observada de servidor ativo (`container-missing`,
>     `image-missing`, `stopped`); senão `awaiting-configuration` quando faltam requisitos,
>     `last_test != "passed"`, `needsRetest` ou `intent != "enabled"`; senão `ready`.
>     `list()` chama `recover_pending()` (que só devolve journals que **não** conseguiu
>     resolver) e inclui `lifecycle` apenas para os IDs oficiais, além de
>     `configuration` com `_redact` (redige valores `kind=secret` e `source` de
>     `app_mounts` de segredo, mas preserva `source` de `app_mounts` de dados) e
>     `dockerObservation`/`mcpConnectivity` observados pelo broker (`_observe`).
>   - `service.list()` não devolve `installation_id` no topo; o driver pode ler
>     `load_config(config_path).tools.mcp_docker.installation_id` (leitura) ou recebê-lo
>     do retorno de `migrate_schema`/`register_official_set`. `export_capabilities()`
>     grava `mcp-docker/capabilities.lock` (`schema_version` 1) sob `run_serialized`.
>
> - **Concorrência, canal com o gateway e ciclo dos contêineres.**
>   - `WebUISettingsConfig.run_serialized` usa `threading.RLock` **e** `FileLock` em
>     `config.json.lock`: serializa entre processos (gateway ativo e driver externo).
>     Por isso um driver `DockerMcpService` executado por `docker exec` dentro do
>     contêiner do gateway usa a mesma exclusão de arquivo do gateway, mas **não**
>     atualiza o `MCPProvider` em memória do gateway na mesma chamada.
>   - As rotas WebUI `/api/settings/mcp-docker/*` exigem sessão com senha, WebSocket de
>     mutação autenticado, elevação e `local` (peer loopback, Host loopback e
>     `X-Forwarded-*` loopback). O instalador nunca conhece a senha, então o caminho dele
>     para o gestor é chamar `DockerMcpService` via `docker exec` no contêiner do gateway
>     (compartilha mount namespace, netns onde o broker escuta `127.0.0.1:18081` e envs
>     `PERCIVAL_MANAGED_SECRET_*` e `PERCIVAL_BROKER_TOKEN_GID`).
>   - Recarga do runtime do gateway (`cli/gateway_runtime.py` e `agent/tools/mcp.py`):
>     `MCPProvider.connect()` roda no `before_run` de cada turno e em
>     `_retry_mcp_readiness` (a cada 30 s). Quando `_managed_specs` está vazio e há
>     servidor `active` com `state="running"` em `config.json`, `connect()` chama
>     `reload()`, que chama `_reconcile_managed` (`broker.reconcile`) e conecta
>     `http://127.0.0.1:18081/mcp/<server_id>` com o token do broker. `reload()` também
>     é chamado diretamente na rota WebUI de `test-official` (não na rota de
>     `register-official-set`).
>   - `probe` no broker (`broker.py`) recusa contêiner existente (`409 probe refuses an
>     existing container`) mesmo com `_STORE` vazio, e remove o contêiner em caso de
>     exceção interna do probe. `deactivate` no broker chama `_remove` (remove o
>     contêiner), mas com `server_id` ausente de `_STORE` cai em `404 unknown server_id`
>     (apenas `exclude` age nesse caso, e `exclude` apaga o registro no gestor). Para
>     limpar contêiner próprio remanescente antes de um reteste sem gravar
>     `intent="disabled"`: garantir `_STORE` via `broker.action("hydrate", ...)` quando
>     `status.registered` for falso e chamar `broker.action("deactivate", ...)` direto
>     (não altera `intent` em `config.json`), depois `configure_official` e
>     `test_official`. `BrokerClient` aceita `hydrate` em `_OPERATIONS`. Contêineres dos
>     quatro apps são criados/removidos exclusivamente pelo gestor/broker — a IaC nunca
>     usa `docker run`/`docker rm` direto nesses quatro.
>
> - **Token, política, mounts e pré-requisitos do broker (`broker.py`, `client.py`, `mount_policy.py`, `acquisition_policy.py`).**
>   - Token (`BrokerClient.token()` no gateway): `len >= 32`, `0o400` (leitura do dono),
>     proibido `0o027` (escrita/exec grupo, qualquer acesso alheio); se `0o040`
>     (leitura de grupo), `st_gid` precisa ser igual a `PERCIVAL_BROKER_TOKEN_GID`
>     (default `65532`); `st_uid` em `{uid do processo gateway, 0}`. No HTTP do broker:
>     `token_file.stat().st_mode & 0o037 == 0` e `Bearer` comparado com `hmac.compare_digest`
>     (`401` antes de qualquer rota sem token). Modo `0640`, dono `uid` do gateway e
>     grupo `token_gid` satisfaz ambos; broker com `group_add` contendo `token_gid`
>     (rodando `user: "65532:65532"`) lê o token por grupo.
>   - Política do broker (`PERCIVAL_BROKER_POLICY_FILE`): `load_acquisition_policy`
>     exige arquivo regular, não symlink, `st_mode & 0o222 == 0` (`0444`) e tamanho
>     1..64 KiB. **Também `_verify_local` carrega a política**: sem
>     `PERCIVAL_BROKER_POLICY_FILE` montada e válida, o `verify-local` que
>     `register_official_set` executa falha com 403 no broker. Montar a política do
>     bundle (`broker/policy.json`, cujos 4 repositórios e `linux/amd64` batem com os
>     pins) é pré-requisito obrigatório do 2.1, não opcional.
>   - `MountPolicy`: `protected` inclui `DockerRootDir` resolvido, `state_root`
>     (`PERCIVAL_STATE_HOST_PATH`), caminho do token e diretório do socket
>     (`/run/docker.sock` -> protege `/run`). Token precisa estar dentro de `state_root`.
>     Origens de `app_mounts` não podem sobrepor `protected` nem `_SKIP`
>     (`/proc`, `/sys`, `/dev`, `/run`). Para todo bind o broker faz `lstat` de **cada
>     componente** do caminho sob `/host-inventory` (`resolve_host_path`) e `exists()`:
>     logo todos os ancestrais precisam permitir atravessia (`--x`) para o UID/grupos do
>     broker, mas não é preciso dar leitura no diretório de dados final. `mounts: []`
>     (lista vazia, diferente de `None`) gera zero binds `/host` — só os `app_mounts`
>     declarados, mais covers apenas se houver bind sob `/host`.
>   - `official_set.managed_secret_paths` lê `PERCIVAL_MANAGED_SECRET_ROOT` (**caminho
>     host**, usado para `mount.source` no broker) e `PERCIVAL_MANAGED_SECRET_PATH`
>     (**caminho no contêiner do gateway**, onde o arquivo é escrito). No broker só
>     `PERCIVAL_MANAGED_SECRET_ROOT` é usado (comparado com `mount.source` e lido via
>     `/host-inventory`); no gateway ambos são necessários e precisam apontar para a
>     mesma raiz física. `provision_secret_directory` no gateway cria/chown `0710` com
>     grupo `PERCIVAL_BROKER_TOKEN_GID` (gateway não-root só consegue `chown` para GID do
>     qual ele próprio faz parte — por isso `token_gid` deve estar em `os.getgroups()`/
>     `os.getgid()` do gateway). Arquivos de segredo gerenciados são `0444` (o app lê
>     pelo modo; binds de segredo são individuais e `read_only` pelo `MountPolicy` e por
>     `authorize_official_secrets`).
>   - `broker.ready()` exige `DOCKER_HOST` ausente ou `unix:///var/run/docker.sock` /
>     `unix:///run/docker.sock` e `DOCKER_BIN` igual a `/usr/bin/docker`, Engine rootful,
>     servidor 27.x ou exatamente 29.10.1 (outro 29.x só com
>     `PERCIVAL_DISPOSABLE_ENGINE29=1`), cliente 27.x/29.x, e confere por `docker inspect`
>     em `PERCIVAL_GATEWAY_CONTAINER_NAME` (precisa ser o **nome real** do contêiner do
>     gateway — usar `container_name` explícito ou `<projeto>-nanobot-gateway-1` — e não
>     o nome de serviço genérico) que o bind de `/home/nanobot/.percival` tem `Source`
>     igual a `PERCIVAL_STATE_HOST_PATH`. O overlay `docker-compose.mcp-broker.yml`
>     usa `network_mode: service:nanobot-gateway` (broker em `127.0.0.1:18081` no
>     namespace do gateway, sem portas publicadas — o Plano 18 Fase 4 mostrou que publicar
>     a porta do broker não entrega conexões externas a ele), `/` RO em `/host-inventory`,
>     `/proc/1/mountinfo` RO em `/run/host-mountinfo`, token RO em
>     `/run/secrets/percival-broker-token`, healthcheck `python3 -m nanobot.mcp_docker.probe`
>     e `user: 65532:65532`.
>   - Perfil de runtime do broker (`runtime_profile.py`) já fixa tetos default de 1024 MiB
>     (`PERCIVAL_MCP_MEMORY_LIMIT_MB`) e 256 processos (`PERCIVAL_MCP_PIDS_LIMIT`), `--user`
>     por app (`65532:65532` Notes, `1000:1000` demais), prazos de `initialize` (18 s
>     Notes/Khan/DR, 120 s AgentMail), `stop_timeout_s` de Khan = 15 s com SIGTERM (o
>     fechamento por EOF do Khan no perfil gerenciado foi encerrado no Plano 18 Fase 4: o
>     attach sem `--attach stdin` não entrega EOF e o broker usa SIGTERM com 15 s de
>     graça — compatível com o texto do item 2.2). Broker cancela chamadas em curso antes
>     de desativar (Plano 18 Fase 4). Envs obrigatórias e defaults de Khan já estão em
>     `OfficialServer.plain_env` (`KHAN_WORKSPACE_DIR=/data`, `KHAN_ENABLE_LOCK=true`,
>     `KHAN_DEFAULT_CALENDAR=nanobot`, `KHAN_TIMEZONE=America/Sao_Paulo`).

> [!info]- Diagnóstico da IaC anterior ao sidecar
>
> A inspeção anterior à implementação identificou estes pontos de adaptação.
> As entregas e as correções estão nos itens 2.1 a 2.3 e no registro abaixo.
>
> - **Adaptações necessárias na IaC existente para o sidecar não quebrar gates.**
>   - `lifecycle.divergences`/`core_containers`: exigem serviço em
>     `CORE_SERVICES = (nanobot-gateway, nanobot-cli)` e `binds_state` para todo
>     contêiner do projeto Compose — com o broker no projeto isso recusaria o sidecar.
>     Precisam aceitar `percival-mcp-broker` com label e projeto desta instalação, sem
>     bind do diretório de estado e com os binds esperados do broker, e parar o broker
>     antes do gateway em `stop_containers`/`stop_writers`. Serviços desconhecidos no
>     projeto continuam recusados. `core_service.py` delega a `core_containers`.
>   - `activation.verify` (`_writers`): exige `running == [gateway]` entre contêineres
>     com `INSTALLATION_LABEL` — precisa receber os IDs verificados dos sidecars
>     permitidos (`allowed_sidecars`) para não confundir o broker com segundo writer.
>   - `recovery.py`: `reactivate` usa `activate_gateway_argv` (só sobe gateway). Para
>     receita preservada com broker precisa subir gateway+broker e checar antes de parar
>     writers que a imagem do broker da receita preservada está presente localmente
>     (recuperação nunca puxa).
>   - `deployment.lock` (`pblabs-deployment-lock/v1`) e `deployment.attempt.json` podem
>     permanecer no schema atual (o launcher `installed_client` e `LAUNCHER_MODULES`
>     não mudam; composição/identidade de release na seleção de geração é item 3.1).
>     `prune_generations` apaga diretórios de geração antigos: política do broker e
>     entrada somente leitura para o gestor devem ficar fora de `compose/<geração>/`
>     (ex. em `deployment_lock.private_directory()`) para não sumirem em recuperação.
>   - `survey`/`foreign_writer` ignora contêineres com `INSTALLATION_LABEL` e projeto
>     iguais aos desta instalação; os quatro apps criados pelo broker usam `docker run`
>     sem label de projeto Compose e sem publicar portas e só montam `/vault`/`/data`/
>     segredos — não são writers. `health_gate.correlate` verifica portas publicadas e
>     binds de estado/`Work` do gateway por subconjunto, não pela lista exata de mounts
>     do gateway.

### Implementação da Fase 3

> [!info]- 3.1 — Identidade da composição em geração, lock, attempt e decisões
>
> - Identidade de composição: `composition_sha256` de `composition.json` para bundles
>   schema 3 (`release_composition.composition_sha256`) e
>   `deployment_lock.core_composition_sha256(manifest_digest, platform)` (SHA-256 do
>   descritor canônico core-only) para core-only. Helper `composition_id_of(record)`
>   deriva a identidade de locks antigos que não têm o campo, mantendo leitura compatível.
> - `deployment.lock` (schema `pblabs-deployment-lock/v1` preservado): campos **opcionais**
>   `composition_sha256`, `asset_sha256`, `bundle_sha256` e `broker_reference`, validados
>   quando presentes; locks anteriores sem eles seguem `ok` e o launcher `percival`
>   instalado continua lendo o formato (campos extras ignorados pelo leitor antigo e
>   `LAUNCHER_MODULES` inalterado). Regra de par `state_schema`/`state_contract` separada
>   dos novos campos em `OPTIONAL_LOCK_FIELDS`.
> - Origem dos hashes registrados: `asset_sha256` vem de `PERCIVAL_ASSET_SHA256` exportado
>   pelos templates Bash/PowerShell (SHA-256 do arquivo do asset quando executado de
>   arquivo; do bootstrap Python embutido quando via pipe; fallback para o arquivo
>   executado em `asset_sha256()`); `bundle_sha256` é o SHA-256 do manifesto
>   `bundle.json` verificado, que cobre o SHA-256 de todos os arquivos do bundle e não
>   varia com timestamps de cabeçalho gzip ao reempacotar o mesmo conteúdo.
> - `deployment.attempt.json` (`ATTEMPT_SCHEMA` preservado) ganha campos com leitura
>   default `""` em attempts antigas: `composition_sha256`, `previous_composition_sha256`,
>   `asset_sha256`, `bundle_sha256`, `broker_reference`, `component_change` e
>   `data_scope`. Em retomada (`resumed=True`) preserva esses campos existentes quando
>   não informados, junto com `started_at` e `backup_path`.
> - Novo registro privado **`deployment.previous.lock`** (escrito por `write_lock` com
>   `previous_lock_path()`, modo `0600`): guarda o último conjunto saudável aceito
>   imediatamente anterior a uma mudança de geração/composição. Só rota quando o
>   conjunto muda — reaproveitamento de mesma composição ou troca só de bootstrap não
>   empurra a mesma geração para `previous`.
> - Geração preservada e chave de backup unificadas em
>   `deployment_lock.generation_key(manifest_digest, composition_sha256, with_broker=...)`:
>   composições com broker usam `sha256-<composition_sha256>` (Compose em
>   `compose/sha256-<composition_sha256>` e backup em `backups/sha256-<composition_sha256>`),
>   de modo que **mudança só de broker ou só de MCP com o mesmo digest do core não
>   sobrescreve** a receita nem o backup anteriores; core-only mantém os caminhos
>   históricos `sha256-<core_digest>`. A pasta da geração com broker guarda também
>   `generation.json` (`pblabs-deployment-generation/v1`) com a composição verificada,
>   perfil e referências — função pura da composição, determinístico.
> - `preserve_compose` com `generation_meta` é idempotente (reutiliza o diretório
>   existente sem tocar inode quando `compose.yml` e `generation.json` são idênticos) e
>   recusa sobrescrever geração existente com conteúdo divergente. `prune_generations`
>   preserva as pastas de `compose_path` do novo lock, do `previous` e de
>   `deployment.previous.lock` (basenames reais, compatível com caminhos legados).
>   `state_backup.prune` aceita `str | Sequence[str]` (com `str` mantém comportamento
>   anterior) e os backups preservam GID de arquivos compartilhados (`broker-token`
>   mantém `token_gid` em backup/restore por `os.chown` best-effort).
> - `lifecycle`: `compare_record`/`compare_resume` comparam `composition_sha256` alvo e
>   saudável — attempt de composição diferente é `ambiguous`, e `concluded` exige a
>   mesma composição (não basta o mesmo digest de core). Para composição alvo com
>   broker, `target_running` exige também o sidecar broker rodando com a imagem alvo
>   (`_broker_sidecar_facts`). `expected_compose` usa `compose_path_for` com a mesma
>   chave da ativação. Os oito `COMPARED_ITEMS` continuam inalterados.
> - Na etapa protegida, `swap` é decidido por mudança de composição/digest:
>   `target_comp != composition_id_of(previous)` mesmo com `manifest_digest` de core
>   igual dispara swap completo; mesma composição (`swap=False`) reaproveita geração e
>   não para writers. Troca só de bootstrap (`asset_sha256`/`bundle_sha256` diferentes,
>   composição igual) emite `composition=reused ... runtime-generation=reused
>   asset-changed=yes/no bundle-changed=yes/no`, grava evento `composition-reuse` no
>   `install.log` e atualiza os hashes no `deployment.lock` sem recriar contêineres nem
>   rotacionar `previous`.
> - O gestor (`manager_driver`, modos `apply` e `reconcile-recovery`) preserva digests
>   ativos (`register_official_set` idempotente retorna `unchanged` sem incrementar
>   revisão quando nada muda), credenciais, diretórios escolhidos (`data_source=None`
>   quando já existe bind `kind="data"` gravável elegível em `data_target`, usando o
>   diretório dedicado só quando o bind elegível falta) e `intent="disabled"` (nunca
>   retesta, reconfigura nem publica tools em servidor desativado; limpa container
>   `owned` residual via broker sem alterar `intent` em `config.json`). Apps já
>   `ready` (`status == "ready"`, `active`, `state == "running"`, `lastTest == "passed"`)
>   não são reconfigurados nem retestados. Apps `ready` já ativos não duplicam contêineres.

> [!info]- 3.2 — Coordenação de escritores por componente e contrato de dados
>
> - Classificação por componente e escopo de dados em `classify_swap_components`:
>   `componentChange` (`initial`, `core`, `broker`, `mcp` ou combinações com `+`,
>   `bootstrap`, `none`) e `dataScope` (`none`, `runtime-only`, `core-state`,
>   `mcp-data`, `core-state+mcp-data`); `classification` por contrato de estado do
>   core (`state_contract.classify`) continua sendo calculada antes de parar writers e
>   recusa `downgrade`/`incompatible` com nada parado. Ambos são emitidos e gravados na
>   attempt e no `install.log`.
> - Ordem de escrita em swap: validações de identidade, migração schema 1 autorizada e
>   contrato do core antes de parar → pré-verificação de preservação da geração anterior
>   (`preserve` stage: Compose anterior presente e imagens anteriores de core, broker
>   e pins MCP da composição preservada presentes no Engine com `RepoDigests` e
>   plataforma; falha recusa com `reconciliation` exit 11 **sem parar writers**) →
>   **quiesce dos MCPs pelo gestor/broker** (`state_backup.quiesce_managed_servers` →
>   `manager_driver` modo `quiesce`, antes de `stop_writers`) → IaC para writers do
>   Compose (`stop_writers` com sidecar antes do gateway) → backup do state e verificação
>   → `mcp-preservation.json` (`0600`) e `backup_app_mounts` verificados → `update_attempt("backup")`
>   → bind/token/init/credencial → IaC sobe gateway e broker (`start_gateway` com `pair`
>   da receita e `force_recreate` em swap, `--pull never`) → `run_manager` (gestor
>   registra/configura/testa/publica) → se `configChanged`, IaC recria o par
>   (`start_gateway(force_recreate=True)`) para o processo do gateway carregar as tools
>   publicadas no `MCPProvider` e repete `wait_ready` → `consolidate_mcp` →
>   `activation.verify` → `write_deployment_record` (lock por último, atomicamente).
> - `manager_driver` modo `quiesce`: reconcilia `recover_pending()` primeiro e falha
>   se sobrar journal não resolvido; faz **duas passadas** — primeiro verifica
>   `inspect-owner` de todos os IDs oficiais para recusar qualquer `foreign` **antes**
>   de parar qualquer MCP e coleta snapshot (`intent`, `active`, `state`,
>   `serverRevision`, `dataSources`, `secretPaths` — só caminhos, nunca valores de env
>   ou conteúdo de segredos) — depois interrompe via broker (`hydrate` se o `_STORE`
>   volátil do broker está vazio, seguido de `deactivate` com SIGTERM e grace do perfil)
>   sem reescrever `active`/`intent` em `config.json`. Roda via `docker exec` no gateway
>   atual quando ele está rodando ou em contêiner helper no namespace de rede do broker
>   (`--network container:<id>`, `--pull never`, imagem core local) quando só o broker
>   está vivo; se nenhum está vivo, só passa quando não restam containers com label
>   `percival.mcp-docker.managed-by=percival-broker`, senão recusa diagnóstica.
> - Limpeza e CAS no script do gestor: antes de `test_official` ou `configure_official`
>   faz `stop_owned` (`hydrate` + `deactivate` do broker para container `owned` ou
>   `server.active` residual), eliminando `probe` HTTP 409 por container existente e
>   `deactivate` 404 em broker recém-reiniciado. Chamadas com CAS (`configure_official`,
>   `test_official`, `register_official_set`, `migrate_schema`) usam wrapper `cas()` que
>   relê `load_config` a cada tentativa (até 4) somente em `"revision conflict"` HTTP 409,
>   sem mascarar outras recusas 409. AgentMail/Deep Research com requisitos ausentes
>   ficam registrados, `active=False` e **sem contêiner** (`inspect-owner` `absent`);
>   com requisitos presentes e `intent != "disabled"` são testados/publicados.
>   `export_capabilities()` roda ao final e `consolidate_mcp` agora exige
>   `capabilitiesSha256` (projeção `capabilities.lock` gerada pelo gestor).
> - Backups de dados por app (`state_backup.backup_app_data`/`verify_app_data`/
>   `compare_app_data`/`restore_app_data`): helper root descartável (`docker run --rm
>   --pull never --network none --user 0:0 --entrypoint python3 <core local>`) com
>   script Python stdlib embutido, lê diretórios `0700` de outro UID (vault do Notes em
>   `65532:65532`) sem alargar permissões no host, grava `manifest.json` com SHA-256,
>   tamanho, modo, UID e GID por arquivo/diretório e links simbólicos, usa staging
>   `.incoming-<pid>` e troca por `rename` para `backups/<gen>/app-data/<server_id>/`.
>   Falha ou falha de verificação antes de `update_attempt("backup")` impede a migração
>   do gestor e, após `stop_writers`, aciona o rollback existente.
> - Gate `consolidate_mcp`: `statusLabel` amigável além de `label`, `reason`/`nextAction`/
>   `condition` determinísticos distinguindo `candidate-regression` (apps locais
>   Notes/Khan `network="none"`) de `external-dependency` (AgentMail/Deep Research
>   `network="bridge"`). Em upgrades (`freshInstallation=False`), apps oficiais com
>   `missing` e `intent != "disabled"` também precisam estar `awaiting-configuration`
>   sem contêiner. Último `deployment.lock` saudável nunca é substituído por candidato
>   reprovado no gate (escrita só após todos os gates, com rollback automático após
>   writers parados).
> - Base do runtime reusada (sem modificar o pacote): executada a suíte focada existente
>   `tests/mcp_docker/test_official_set.py`, `test_broker_call_lifecycle.py` e
>   `test_broker_shutdown.py` no checkout do Percival (20 testes aprovados — recriação e
>   ciclo de Notes/Khan, `restore_backup`/exclusão preservando `official_lifecycle` e
>   intenção no schema 2, cancelamento que não bloqueia em lock de chamada e chamada
>   seguinte funcionando, timeout/ciclo de chamadas e shutdown do broker). Os casos
>   integrados equivalentes na candidata com seis imagens ficam para a prova DinD da
>   retomada.

> [!info]- 3.3 — Recuperação com a geração preservada e retorno ao último conjunto aceito
>
> - Sem novo pull em qualquer caminho (`--pull never` em `reactivate`/`compose up`,
>   probes e helpers). `preserved_image` exige imagem local com `RepoDigests` contendo
>   o digest pinado; `preserved_generation_images` exige também imagem do broker
>   (`broker.reference` da receita preservada) e cada imagem MCP de
>   `composition.servers` (`generation.json`) quando o destino tem sidecar. Imagem
>   anterior ausente ou divergente recusa antes de parar writers.
> - **Retorno explícito ao último conjunto aceito sem `attempt`**: `--operation recover`
>   lê `deployment.previous.lock`; `recovery.plan(..., previous_lock=...)` usa esse
>   registro como destino quando `attempt is None` (sem `previous_lock` mantém a recusa
>   legada por segurança — comportamento coberto pelos testes anteriores). Recusa se
>   `previous_lock` tem identidade de instalação divergente (ambiguidade) ou aponta o
>   mesmo deployment já saudável (`nothing to return to`). No retorno explícito, antes
>   de sobrescrever o state vivo tira **backup fresco do state de origem** em
>   `backups/<chave_do_origin>/` (com writers parados), verifica e grava também
>   preservação/dados por app de origem; ao concluir escreve o lock do destino e rota
>   `deployment.previous.lock` para a origem — permitindo alternar A↔B entre os dois
>   últimos conjuntos aceitos. No caminho com `attempt` mantém a referência de
>   `deployment.lock` (deployment saudável que a tentativa substituía), com comparação
>   de `previous_digest` e `previous_composition_sha256` em `identity_divergences`.
> - **Destino sem sidecar (perfil público anterior sem sidecar)**: antes de parar o
>   broker, reconcilia journals e interrompe/remove containers MCP pelo gestor
>   (`quiesce_managed_servers`); depois `lifecycle.stop_writers` (IaC) e
>   `lifecycle.remove_broker_sidecar` (só containers do projeto com
>   `INSTALLATION_LABEL` e serviço `percival-mcp-broker` verificados, parados e
>   removidos com `docker rm`, sem volumes nem imagens). `reactivate` sobe a receita
>   preservada sem broker (`pair` lido de `has_broker_service`, `--force-recreate
>   --pull never`, somente `nanobot-gateway` nos serviços quando `pair=False`), e não
>   executa gestor pós-start nesse perfil.
> - **Legibilidade real da configuração pelo gateway de destino**: `probe_config_readable`
>   executa `load_config(Path(.../config.json))` da imagem de destino em contêiner
>   descartável (`--network none`, `--read-only`, `--pull never`, bind read-only,
>   `--user` do gateway). Motivo de falha nunca inclui stderr do Pydantic (que pode
>   trazer `input_value` sensível). Evidência real local obtida na sessão: a imagem
>   publicada `pbeanlabs/percival:0.2.5-3b15a6f` declara `mcp-docker-config` com
>   `reads: [1, 2]` no `state contract`, mas seu `McpDockerConfig` (`extra="forbid"`)
>   **rejeita** `config.json` com `officialLifecycle` e `officialRelease`
>   (`ConfigLoadError`: `Unknown setting`). Por isso o contrato declarado sozinho não
>   basta na recuperação.
> - Decisão de estado na recuperação: restaura o backup verificado (`state_backup.verify`
>   antes de parar writers) quando faltam arquivos duráveis (`missing`),
>   `classification == "upgrade"` (regra anterior preservada), destino sem sidecar vindo
>   de perfil com sidecar, ou config viva ilegível pelo gateway de destino. Se a config
>   viva não é legível e o backup também não for legível, ou no caminho de restore o
>   backup não for legível pelo gateway de destino, recusa (`RecoveryError` com
>   `reconciliation`) **antes de parar writers**, com `config.json` vivo e lock
>   byte-por-byte intactos. No rollback sem backup (falha antes do backup), mantém state
>   vivo se legível. `recovery.reactivate` usa `--force-recreate --pull never` para
>   subir a receita preservada limpa.
> - **Separação entre retorno de imagem e restauração de dados por app**: para apps com
>   `dataSources` no `mcp-preservation.json` do backup do destino,
>   `plan_app_data_restore` verifica o backup daquele app e compara com o vivo via helper
>   root; só inclui apps que perderam arquivos do manifesto (`missing` durável, ignorando
>   sidecars SQLite consolidados) ou cuja pasta viva desapareceu. Apps sem perda mantêm
>   seus dados vivos (incluindo arquivos novos criados durante a tentativa). Restauração
>   de cada app elegível ocorre com todos os writers e MCPs parados e antes de
>   `reactivate`, restaurando conteúdo, UID, GID e modo do manifesto. Arquivos de
>   segredo referenciados em `secretPaths` têm presença verificada sem nunca serem
>   copiados para backups novos; ausência de segredo referenciado recusa com dados e
>   backup preservados. Quando o destino tem sidecar, após `wait_ready` exige
>   `health_gate.verify_broker_sidecar` (sem recibo de aquisição, comparando com imagem
>   local pinada preservada) e reconcilia pelo gestor do gateway restaurado via
>   `manager_driver.reconcile_recovery` (`validate_composition` e `verify-local`
>   `--pull never` pelo broker, alinhamento de `register_official_set` só se
>   `official_release` divergente, `recover_pending`, preservação de `disabled` e
>   prontos, teste/publicação dos demais com requisitos, `export_capabilities()`).
>   Gate exige `journalReconciled`, `capabilitiesSha256`, 4 IDs, `disabled` sem
>   container e Notes/Khan habilitados `ready`; AgentMail/Deep Research reportam seu
>   estado real sem derrubar core saudável por indisponibilidade de terceiro. Projeções
>   vão para `write_status` (`mcpResults` opcional, formato antigo intacto).

### Correções de integração da Fase 2

> [!info]- Correções registradas na revisão IaC 93f3982
>
> A integração da Fase 3 revelou os defeitos abaixo. A prova DinD ponta a ponta
> permanece pendente.
>
> 1. `consolidate_mcp` usava `release_composition` sem `import release_composition` em
>    `installation_record.py` (`NameError` garantido no primeiro gate com broker); e
>    `_mcp_result_path()` chamava `installation_record.record_directory()` dentro do
>    próprio módulo `installation_record.py` (`NameError` ao gravar o resultado privado).
>    Ambos corrigidos (`import release_composition` e `record_directory()` direto).
> 2. `start_gateway` chamava `activate_gateway_argv` sem `pair=True`: subia **somente o
>    gateway**, sem o sidecar broker, e depois esperava o broker no gate. Agora lê
>    `has_broker_service` da receita e passa `pair` (e `force_recreate` em swap).
> 3. `check_broker_token` omitia `PERCIVAL_BROKER_TOKEN_GID` no contêiner one-shot e o
>    `BrokerClient.token()` usava default `65532`; com `provision_broker_base` criando
>    token `0640` no grupo privado dedicado (`token_gid != 65532`), a regra real do
>    produto recusaria com `token-permissions`. Agora passa a variável lida **somente** do
>    `environment` do gateway na receita (`gateway_token_gid`), nunca do shell do host
>    (caminho core-only sem a env na receita mantém exatamente o comportamento antigo).
> 4. `provision_broker_base` rodava no bootstrap fora do writer lock, antes do registro e
>    antes da aquisição, criando `~/.percival` com `mcp-docker/broker-token`: o
>    `check_installation(register=True)` seguinte recusava a própria instalação nova
>    (`state=present` sem vínculo) e uma falha de pull deixava `~/.percival` criada. Além
>    disso `write_delivery` e `provision_data_ownership` rodavam **fora** do preflight
>    lock, antes mesmo de `probe_cli`. Corrigido em duas camadas:
>    - `distribution_compose.broker_base_paths` calcula paths e GIDs sem tocar no
>      filesystem; o bootstrap só renderiza a receita para espaço temporário, valida
>      Engine/receita, registra `installation.json` (com `state` ainda ausente), faz
>      aquisição anônima e `probe_cli`. Falha de pull ou de probe deixa `~/.percival`
>      inexistente e `deployment.lock` intocado (dois testes E2E de
>      `test_install_composition.py` que estavam vermelhos desde 2.2 passaram).
>    - `installation_record.prepare_manager_delivery` materializa token/policy/raízes,
>      `manager-input` selado, dados dedicados e `write_delivery` **sob o preflight
>      lock**, antes de subir gateway e antes de parar writers. Em schema 1 existente,
>      lê e valida `mcp-migration-authorization.json` gravado pelo bootstrap contra
>      `installationId`, `revision`, `compositionSha256` e `confirmation`
>      `official-migrate:N:<hash>` antes de selar — recusa `reconciliation` sem parar
>      writers se revisão/autorização divergir.
> 5. `provision_broker_base` reescrevia `broker-policy.json` (`0444`) com
>    `write_bytes` na reexecução (`PermissionError` em arquivo `0444`) e divergência de
>    policy não era tratada idempotentemente. Agora reutiliza arquivo existente com bytes
>    idênticos e modo `0444` sem abrir para escrita e recusa bytes ou modo divergentes.
> 6. Script do `manager_driver` passava sempre o diretório dedicado em `data_source`
>    (sobrescrevendo caminho escolhido pelo operador), não limpava containers `owned`
>    antes de `probe` e não usava `data_source=None` nem `stop_owned` no broker
>    reidratado — corrigido nos modos do script (ver 3.1/3.2 acima).
> 7. `distribution_compose.projects_source` fazia `gateway["volumes"]` direto e levantava
>    `KeyError: 'volumes'` em receita sem `volumes` no gateway, derrubando o rollback com
>    traceback antes de gravar `status` estruturado. Tornado defensivo para JSON e YAML
>    legado. `rollback_deployment` passou a capturar `Exception` do `recovery.rollback`
>    para garantir `write_status` e `outcome=reconciliation` em vez de traceback sem
>    status file.

### Correções de integração da Fase 3

> [!info]- Defeitos encontrados pelo ensaio em DinD de 2027-01-01
>
> O ensaio da ativação da Fase 2 rodou o instalador de verdade em um Engine
> rootful `29.10.1` descartável e encontrou três defeitos de integração da
> IaC. Todos foram corrigidos com teste, assets regenerados e commit próprio.
>
> 1. `consolidate_mcp` recusava o broker logo após a recriação do par, enquanto
>    o sidecar ainda estava no `start_period` do próprio healthcheck
>    (`interval 60s`, `start_period 45s`), e abortava a instalação com
>    "the broker sidecar is not healthy". O gate passou a esperar a saúde do
>    contêiner que identificou, como já fazia com o gateway, e nomeia o
>    último estado reportado quando recusa. Commit `1f63af8`.
> 2. A raiz dedicada dos dados dos MCPs era criada com modo `0700`, e o broker
>    — que resolve cada componente do bind source pelo inventário de host
>    somente-leitura — não conseguia atravessá-la: recusava a configuração de
>    Notes e Khan ("host mount policy rejected this configuration") e os dois
>    apps nunca ficavam prontos. A raiz passou a `0710` no grupo dedicado do
>    broker, com o diretório de cada app privado para a conta que o possui.
>    Commit `1f63af8`.
> 3. Uma reexecução do instalador sobre um perfil vivo falhava com
>    "Operation not permitted": o instalador tentava mudar o modo de um
>    diretório que o helper root já havia transferido para a conta do app. O
>    instalador agora preserva o modo quando o diretório já é de outra conta e
>    só recusa quando ele não é privado. Commit `83543d3`.
>
> O ensaio também exigiu um espelho OCI local com TLS e CA próprias para
> servir os builds locais com `RepoDigests` verificáveis sem alterar os
> validadores de release, e um pull anônimo dos quatro MCPs e do core público
> pelos pins dentro do DinD.

### Verificação das Fases 1 a 3

| Revisão IaC | Resultado registrado |
| --- | --- |
| `f37fb34` · 1.1–1.3 | Suíte de 468 testes com uma falha preexistente de quebra do caminho no modo guiado e 11 ignorados. As duas falhas anteriores de drift dos assets passaram. |
| `9fcb8c5` · 2.1 | 52 testes focados de Compose e recuperação passaram. O sandbox limitou a suíte ampla nos testes de rede. |
| `f451b26` · 2.2 | 69 testes focados passaram, incluindo `test_manager_driver`. Na suíte de 474 testes, duas fixtures usaram o GID do grupo privado no socket e foram recusadas pela política de grupo dedicado. |
| `a0957ac` · 2.3 | 86 testes focados passaram. A suíte de 475 testes ainda teve as duas recusas das fixtures de socket. |
| `93f3982` · Fase 3 | **498 aprovados, 11 ignorados, 112 subtestes aprovados e 1 falha preexistente** na IaC. Os 20 testes focados do runtime Percival passaram. |
| `83543d3` · Fase 2 em DinD | **502 aprovados, 11 ignorados, 112 subtestes aprovados e 1 falha preexistente** na IaC, depois das correções do ensaio. No Engine rootful `29.10.1` descartável, a ativação completa da Fase 2, a chamada pelo `MCPProvider` e a migração de schema 1 recusada e autorizada ficaram provadas. |

As verificações dos assets, compilação Python e `git diff --check` passaram nos
checkpoints da Fase 2 e nas correções do ensaio da Fase 2 em DinD
(`build_install_assets.py --check` e `bash -n` do asset Bash). Na Fase 3 também passou `bash -n` do asset Bash. A suíte
completa da IaC levou 133,69 s (`python -m pytest tests/ -q -p no:cacheprovider`).
A falha restante é
`test_install_assets.py::InstallModeTests::test_guided_explanation_comes_before_confirmation`.
O `textwrap` quebra o caminho `/tmp/.../home/.percival` a 40 colunas (item 4.1).
Na linha de base da sessão houve 461 aprovados e três falhas. As duas falhas
de GID em `SchemaThreeAssetTests` e os dois E2E afetados pelos defeitos da
Fase 2 passaram após os ajustes. A suíte focada do Percival cobriu
`tests/mcp_docker/test_official_set.py`, `test_broker_call_lifecycle.py` e
`test_broker_shutdown.py`.

> [!info]- Ambiente de teste e cobertura da Fase 3
>
> - Ambiente: Python `3.12.14` do venv `/home/bill/.venvs/percival-main`, Engine do host
>   `29.10.1` (`3ff6ad9a-7b61-4001-847a-8bffd1742cc7`) apenas para leituras e contêineres
>   descartáveis `--rm --pull never`; nenhum contêiner do Percival vivo (`host-percival`),
>   broker ou MCPs do host/Positronic foi parado ou alterado. `deployment.lock` e
>   `installation.json` reais do host (`~/.config/pblabs/percival/`) não foram alterados
>   (verificado por `mtime`).
> - Assets regenerados com `python3 scripts/build_install_assets.py`,
>   `build_install_assets.py --check` OK, `bash -n bootstrap/install-percival.sh` OK,
>   `python -m py_compile` nos scripts e testes OK, `git diff --check` OK.
> - Testes novos e ampliados na IaC:
>   - `tests/test_manager_driver_script.py` (executa o `_manager_script()` real com
>     `nanobot.*` dublês em `sys.modules`): quiesce (journal, ownership, snapshot,
>     `hydrate` antes de `deactivate`, preservação de `config.json`), migração schema 1
>     exige autorização, fresh install, preservação de diretório escolhido com
>     `data_source=None`, `disabled` preservado sem container residual, `ready` não
>     retestado, interrupção por exceção entre commits de apps e retomada sem repetir apps
>     prontos.
>   - `tests/test_phase3_composition.py`: identidade da composição, hashes no lock e
>     rejeição de formato inválido, mesma core com broker/MCP diferente mudando identidade,
>     `lifecycle.compare_record` por composição, `preserve_compose` sem colisão nem
>     sobrescrita, `classify_swap_components`, ordem de orquestração (quiesce → stop →
>     backup verificado → manager), falha de backup de app impedindo migração, troca só
>     de bootstrap reaproveitando runtime, gate `consolidate_mcp` exigindo export e apps
>     pendentes sem contêiner.
>   - `tests/test_phase3_recovery.py`: retorno explícito B→A para perfil sem sidecar
>     (ordem quiesce → stop → remove sidecar → compose up `--pull never` só do gateway,
>     restore de state ilegível a partir de backup legível, backup fresco do state de B
>     antes de sobrescrever, `previous.lock` rotacionado para B), segunda volta A→B com
>     reconciliação pelo gestor (alternância), recusa antes de parar quando vivo e backup
>     ilegíveis (bytes vivos preservados), recusa por imagem broker/MCP anterior ausente
>     sem pull, separação de restore por app usando o script Python real do helper
>     (Notes restaurado com perda, Khan mantido com evento novo), segredo ausente recusado,
>     ambiguidade preservando lock, e `probe_config_readable` sem vazar `stderr` e com
>     flags de isolamento.
>   - `tests/test_phase3_stage.py` (subprocesso `stage.py` gerado real, `HOME` isolado no
>     processo e no subprocesso): ativação limpa de par selando arquivos `0444` em diretório
>     `0555` e gravando hashes/composição/`mcpResults`; recusa sem autorização de migração
>     schema 1 antes de parar writers; **SIGKILL real do processo `stage.py`** durante o
>     `exec` do gestor após quiesce e backup verificados — lock anterior byte-por-byte
>     idêntico, `attempt` com `composition_sha256` e `backup_path`, `mcp-preservation.json`
>     e `app-data/<sid>/manifest.json` presentes, reexecução do mesmo comando retomando
>     (`verdict=resumable`, `reused=yes`, `manifest.json` do backup byte-idêntico, dados do
>     vault preservados, lock final com composição nova e `attempt` limpa); reexecução
>     só de bootstrap sem parar writers; `--operation recover` sem `attempt` usando
>     `deployment.previous.lock`.
>   - Ajustes em testes existentes da IaC: fixture do socket fake de
>     `test_install_composition.py` com GID de grupo suplementar (como o socket real do
>     grupo `docker`, evitando o GID privado do usuário); duplo de
>     `test_installation_record.py` reconhecendo o probe `load_config` e validando que
>     `PERCIVAL_BROKER_TOKEN_GID` quando passado é o da receita do gateway (não o do shell);
>     testes de rollback tardio simulando perda de `RepoDigest` **depois** de `docker stop`
>     (mantendo a cobertura original de rollback pós-stop que falha e preservando
>     artefatos) e o teste de Compose anterior ausente atualizado para a recusa mais
>     segura **antes** de parar writers (`stage=preserve`, sem arquivo de stop); teste
>     `test_a_resume_concludes_the_record_when_the_target_is_already_running` corrigido
>     para gravar backup em `self.private()` (ele escrevia em
>     `~/.config/pblabs/percival/backups` sem patch de `os.environ["HOME"]` — defeito
>     pré-existente de isolamento que deixava um diretório `sha256-cdcd…` sintético no
>     HOME real; os resíduos foram removidos e conferidos).
