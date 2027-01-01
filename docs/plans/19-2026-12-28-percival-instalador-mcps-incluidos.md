# Percival 19 — Instalar o agente e os MCPs em um único fluxo

**Data** 2026-12-28 · **Revisão** 2027-01-01 · **Estado** fases 1 e 2 implementadas no código e na aquisição local; fase 3 implementada no código e verificada por testes automatizados/de integração, mas ainda sem prova runtime DinD; publicação do broker, homologação runtime completa e gates de release pendentes; fases 4 a 9 ainda planejadas · **Alvos** Linux x86-64 primeiro, macOS Apple Silicon e Windows 11 x64 com Docker Desktop

No fluxo pretendido, o comando oficial instala o agente, o broker, Notes, Khan Calendar,
AgentMail e Deep Research; baixa e verifica as seis imagens e provisiona as integrações no
Percival. A execução completa desse fluxo está bloqueada enquanto o broker não for publicado
no Docker Hub. O cliente pode começar sem credenciais de terceiros. Numa instalação nova,
Notes e Khan chegam a **Pronto** em diretórios dedicados. AgentMail e Deep Research ficam
registrados como **Aguardando configuração**, com as imagens verificadas e sem contêiner.
O [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md) cobre a ativação
posterior pela WebUI.

Este plano amplia o instalador do Plano 10 e o Plano 02 da IaC. Os quatro digests dos MCPs
foram homologados na origem para `linux/amd64`. O Plano 18 registra as fichas e as provas
de integração local pelo gestor. A IaC mantém scripts, bundle, Compose e lifecycle do deployment.
O Percival mantém estado e operações dos MCPs. Linux x86-64 é a referência inicial.
A IaC gera os assets e `positronic-apps` hospeda e atesta o bundle. Os assets Bash e PowerShell
seguem o mesmo contrato de preparação de dependências. Os quatro MCPs da release são instalados
pelo conjunto fixado no bundle. A descoberta pelo catálogo segue o fluxo próprio do Plano 3
da IaC. A candidata para macOS e Windows será ensaiada do host limpo até o primeiro acesso e a gestão dos MCPs na
mesma rodada de homologação de cada sistema. Suporte é registrado por perfil comprovado.
[Conferência inicial do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-1--verificar-a-execução-e-o-alinhamento-dos-planos-individuais)
· [Plano 10](closed/10-2026-12-11-percival-user-machine-install.md) · [Plano 02 da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md)
· [Tarefa recorrente do instalador](recurring-tasks/ATUALIZAR_INSTALADOR_PERCIVAL.md)
· [Relatório da implementação atual](../reports/2026-12-28-instalador-percival.md)

## Estado de fechamento

| Fase | Implementação | Evidência ou gate restante |
| --- | --- | --- |
| 1 — Bundle e aquisição | Código e aquisição local concluídos | Bundle schema 3 ainda não publicado nem atestado; o broker ainda não está disponível no Docker Hub. |
| 2 — Ativação | Código da IaC concluído; runtime `nanobot` não foi alterado | Prova ponta a ponta em DinD e homologação por alvo ainda pendentes. |
| 3 — Reexecução, atualização e recuperação | Implementação na IaC concluída; testes automatizados e de integração aprovados | Prova runtime DinD e alinhamento da documentação operacional da IaC ainda pendentes. |
| 4–8 — Experiência e dependências | Não implementadas | Permanecem planejadas. |
| 9 — Homologação | Não iniciada | Depende da candidata exata, dos gates de release e da publicação autorizada. |

As contagens intermediárias registradas nas Fases 1 e 2 documentam checkpoints da implementação.
O resultado consolidado da verificação desta pausa, registrado na Fase 3, é a referência atual.

## Base de evidência e limites do host

- **Linux nativo.** Omarchy 4.6.3 x86-64, Engine 29.10.1 e Compose v5.8.1
  sustentam o desenvolvimento com daemon já disponível. O daemon também atende
  à instalação existente. O Plano 18 reiniciou apenas o broker descartável e
  comprovou a reconciliação ao abrir uma conexão do runtime, com releitura de
  dados e desativação preservada. Reservar o reinício do daemon, a reexecução
  do asset e o preparo por APT para a sessão em Ubuntu 24.04 LTS descartável.
  O ISO disponível era 26.04.1. [Matriz Linux](18-2026-12-28-percival-runtime-mcps-incluidos.md#matriz-de-pré-qualificação--2026-12-31)
  · [Recuperação do broker](18-2026-12-28-percival-runtime-mcps-incluidos.md#recuperação-após-reinício-do-broker-no-linux)
- **Permissões e aquisição na fixture.** Sem elevação para criar grupo, a
  fixture usou o GID do grupo `docker` para o token e as pastas de segredos.
  O vault `0700` do Notes, de UID 65532, ficou inacessível à conta do host
  e foi inspecionado por contêiner auxiliar. O helper `desktop` falhou por timeout
  de GPG em builds e pulls, e a prova anônima usou configuração Docker
  temporária. Verificar o grupo dedicado, a escrita pelos UIDs efetivos e a
  aquisição anônima no contexto selecionado na rodada do instalador.
  [Evidências do gestor](evidencias/plan18-fase4/README.md)
  · [Achados da Fase 4](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-4--provar-o-contrato-de-cada-imagem-pelo-gestor)
- **Desktop.** O Desktop Linux 4.103.0 iniciou com Engine 29.10.2, recusado
  pelo gate. A sondagem descartável do socket exigiu grupo suplementar 0.
  O compartilhamento recusou `/tmp`, e o broker também recusou a origem
  compartilhada sob `/home` por falta de correspondência canônica entre o
  caminho do cliente e o inventário da VM. A remoção de ACL no host
  deixou o arquivo legível no contêiner sob `fakeowner`. Exigir prova do
  mapeamento de caminhos e aliases, da recusa a raízes protegidas e do
  isolamento dos arquivos de segredo no backend efetivo. Falta acesso a
  um Mac arm64. A VM Windows 11 x64 está inacessível nesta sessão e ainda
  requer confirmação de virtualização aninhada e WSL 2 com contêineres Linux.
  Os itens 5.1–5.3 do Plano 18 foram encerrados por decisão de Bill
  com a evidência disponível. A homologação por alvo permanece na Fase 9.
  [Ensaio Desktop Linux](18-2026-12-28-percival-runtime-mcps-incluidos.md#ensaio-do-item-52-no-docker-desktop-para-linux)
  · [Limitações por sistema](18-2026-12-28-percival-runtime-mcps-incluidos.md#limitações-por-sistema)
- **Candidata e gates herdados.** O release local `v0.2.5` contém a composição
  de gateway e CLI. Gerar a candidata de seis imagens, com o core do
  Plano 20 e o broker vinculados à mesma ficha. A última revalidação do
  Plano 18 registrou tipagem, Ruff e testes focados aprovados. Os testes da
  CLI passaram em cópia descartável com saída WebUI gravável. A suíte
  ampla do Plano 18 continuava aberta com oito falhas reproduzidas na base
  daquela revalidação; esse número não é o resultado consolidado desta pausa. SBOM e
  scan do broker local são evidência daquele build. Resolver os gates
  aplicáveis e registrar SBOM, scan e triagem do broker da candidata
  exata para a Fase 9. [Revalidação do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#revalidação-dos-gates-locais--2026-12-31)

## Fase 1 — Bundle e aquisição

- [x] **1.1 · Versionar o contrato da composição.** Estender o bundle atestado com o conjunto
  exato da release. Registrar versão da distribuição, revisões, referência OCI e plataforma do
  core e do broker, e ID estável, repositório, versão, digest OCI e plataforma de cada MCP
  com base nas fichas da fase 1 do Plano 18 e nos
  [pins e perfis entregues](18-2026-12-28-percival-runtime-mcps-incluidos.md#entrega-ao-plano-19--pins-e-perfis-homologados).
  Usar as referências de aquisição
  `repo:tag@sha256:…` das fichas, com digest OCI e plataforma verificados separadamente
  do image ID local. Incluir o perfil operacional exato de cada app e a referência à matriz
  de host/daemon vinculada à release. Provisionar a política do broker a partir dos insumos
  confiáveis da release, independentemente do índice.
  Derivar a identidade da composição completa dos insumos de runtime verificados no manifesto.
  Incluir o documento do conjunto oficial no formato exato de `composition_document()`,
  com o ID da release MCP, IDs públicos e internos, pins e plataforma compatíveis com
  o core e o broker da candidata. No Plano 18, o gestor aceita apenas
  `2026-12-31.plan18` e o hash desse documento vincula a confirmação do gestor.
  Atualizar em conjunto o contrato aceito pelo runtime e o documento do bundle
  quando os pins oficiais mudarem. Validar IDs únicos, conjunto completo,
  referências fixadas, plataformas, arquivos e revisão da receita.
  Manter a leitura e a recuperação de bundles e registros anteriores compatíveis.
  As imagens do gateway e da CLI
  continuam compartilhando a mesma referência de core. [Contrato atual do bundle](../../../positronic-bean-IaC/docs/deployment-bundle-v2.md)
**Execução — 2026-12-31 (código, IaC `f37fb34`).** Contrato na IaC, sem alterar
o contrato do runtime (os pins não mudaram). Detalhes do formato em
[deployment-bundle-v3.md](../../../positronic-bean-IaC/docs/deployment-bundle-v3.md)
e conjunto da release em `scripts/release_composition.py`.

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
- **Tandem.** `tests/test_release_composition.py` (IaC) lê `official_set.py` por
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

- [x] **1.2 · Reusar o bootstrap de confiança.** Conferir o hash do script antes de executá-lo.
  No bootstrap, verificar a atestação com a política externa de repositório, workflow e ref e
  conferir o manifesto e seus arquivos. A fase 5 cobre a preparação do verificador e do host.
  Validar a composição e a compatibilidade do Engine existente ou preparado antes do pull e de
  alterar o estado do Percival. Aplicar a matriz conjunta da fase 2 do Plano 18 ao par
  gateway/broker. Usar `require_broker_distribution_engine` para exigir o servidor
  Engine 29.10.1 com `OSType=linux` no contexto selecionado. O bootstrap também
  exige `docker compose` v2 ou posterior. O mínimo histórico de 28.0.0 segue no
  instalador do core sem broker. O override do broker fica
  restrito à fixture descartável.
  O instalador declara os quatro MCPs incluídos no mesmo fluxo de autorização da
  instalação. O gerador e `--inspect` devem usar esse contrato, com `--inspect` permanecendo
  somente leitura. [Bootstrap](../../../positronic-bean-IaC/scripts/install_bootstrap.py) ·
  [Preflight](../../../positronic-bean-IaC/scripts/preflight.py)
**Execução — 2026-12-31 (código, IaC `f37fb34`).**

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

- [x] **1.3 · Baixar os artefatos no Engine selecionado.** Fixar o endpoint e a identidade
  do daemon da instalação. Aplicar o pull anônimo por digest e plataforma ao core, ao broker
  e aos quatro apps. Conferir identidade e plataforma também se o artefato já estiver presente.
  Mostrar o progresso por imagem. Interromper antes de alterar a geração ativa se houver
  digest divergente, imagem ausente, falha de acesso persistente ou mudança de daemon.
  Entregar os pins locais verificados ao gestor, que inicia os contêineres com `--pull=never`.
  Registrar o erro acionável e permitir que a reexecução reaproveite imagens já conferidas.
  [Aquisição atual](../../../positronic-bean-IaC/scripts/distribution_compose.py:587)

**Execução — 2026-12-31 (código IaC `f37fb34`, evidência na revisão `ea2663c`).**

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
- **Prova no Engine real local** (29.10.1, `linux`, id `3ff6ad9a-7b61-4001-847a-8bffd1742cc7`,
  Compose v5.8.1): [evidência da Fase 1](../../../positronic-bean-IaC/docs/reports/evidence/plan19-fase1/README.md).
  Pull anônimo por digest e plataforma OK para o core `0.2.5-3b15a6f` e os quatro
  MCPs homologados; `acquisition.acquire` das cinco confirmou digest e
  `linux/amd64` e reutilizou todas. Na composição de seis, o core foi verificado
  e o broker recusado antes de ativação.
- **Limites abertos da aquisição real.**
  - `docker.io/pbeanlabs/percival-mcp-broker` não existe no Docker Hub (verificado
    pelo pull anônimo: `pull access denied … repository does not exist`).
    Instalação completa das seis imagens pelo Docker Hub fica bloqueada pela
    publicação e autorização do broker, não pelo código desta fase. O digest de
    broker usado na evidência foi o do build local do Plano 18, só para exercitar
    a recusa.
  - A receita Compose aplicada na Fase 1 continua a do core (gateway e CLI);
    gateway e broker juntos, token e política montada são da 2.1.
  - Suíte da IaC em 2026-12-31: 468 testes, 1 falha pré-existente
    (`test_guided_explanation_comes_before_confirmation`, quebra de linha de um
    caminho longo por `textwrap`, reproduzida antes destas mudanças) e 11
    ignorados. As duas falhas pré-existentes de drift dos assets sumiram.
  - Nenhum bundle schema 3 foi publicado, atestado ou autorizado: o empacotamento
    foi testado localmente (round-trip de pack e unpack e adulterações).

## Fase 2 — Ativação e resultado da instalação

**Andamento — 2026-12-31.** Os itens 2.1, 2.2 e 2.3 foram implementados na IaC;
a Fase 2 está concluída no código, mas isso não equivale à prova runtime ponta a ponta
nem à homologação de release. O runtime `nanobot` não foi alterado: a IaC chama as
operações tipadas do gestor dentro do gateway. Publicação do broker, homologação runtime
completa e gates de release permanecem posteriores.

As seções seguintes separam os contratos herdados, os critérios técnicos implementados
e os registros de execução. As verificações intermediárias são mantidas como histórico;
a verificação consolidada está na Fase 3.

### Contratos herdados do runtime

Verificado no código do runtime, sem alterá-lo: a Fase 2 pode consumir o que o Plano 18
entregou.

- **Operações tipadas do gestor (`nanobot/mcp_docker/service.py`).**
  - `migrate_schema(expected_revision, expected_confirmation)`: confirmação fixa
    `MCP-Docker-v1-to-v2`, CAS por `section.revision` sob `FileLock`, backup
    `mcp-docker/backups/schema-v1-<ts>-<rand>/` (`config-v1.json` + `manifest.json`
    com SHA-256), define `schema_version=2` e `installation_id` (uuid) e incrementa
    a revisão.
  - `register_official_set(expected_revision, expected_confirmation, composition, installation_id)`:
    aceita só `official_set.composition_document()` (`validate_composition` por
    igualdade exata). Em schema 2 exige `installation_id` igual ao do gestor e
    confirmação `registration_confirmation(installation_id, revision)`
    (`official:<installationId>@<revision>:<officialSetSha256>`); em schema 1 exige
    `migration_confirmation(revision)` (`official-migrate:<revision>:<hash>`) e já
    migra com backup na mesma transação. Ordem interna segura: CAS e confirmação,
    `_classify_official` (conflitos antes de escrever), `verify-local` no broker para
    os quatro pins (`repositoryDigest`, `platform` e `pulled == "false"`) e só então
    aplica registros. `change` por servidor: `register`, `unchanged`, `image-replacement`
    ou `conflict` (ID com outro repositório, contêiner `foreign`, ou contêiner `owned`
    sem registro atual no gestor). Se schema 2, `official_release` já igual e todos
    `unchanged`, retorna `status="unchanged"` sem incrementar revisão. Não chama
    `install`, `probe` nem `activate`; registros novos usam `host_for_registration`
    (`mounts: []`, `network` do perfil, `env` e `app_mounts` vazios) e `active=False`.
    O branch `image-replacement` preserva `configurations[sid]`, desativa e zera
    tools/teste, e mantém `intent` se era `disabled` (senão passa para `unset`).
  - `configure_official`: confirmação `expected_confirmation == server_id`; grava
    config tipada sem publicar tools e zera `last_test` para `untested`. Não mexe em
    `life.intent` (ao contrário de `service.act("deactivate")`, que grava
    `intent="disabled"` via `_record_official_shutdown`). Com `data_source` explícito,
    `apply_data_source` substitui `env` pelos `plain_env` default e cria o `app_mount`
    de dados (`kind="data"`, gravável); com `data_source=None` e bind de dados já
    existente, preserva `app_mounts` e `env` do operador e só completa defaults
    ausentes. Se `current.active`, chama `broker.deactivate` direto no cliente do
    broker (exige entrada em `_STORE` do broker, ver abaixo).
  - `test_official`: exige `active=False` e `missing_requirements` vazio. Chama broker
    `probe` com `leave_running=publish`: o broker executa `initialize`, `tools/list` e
    `tools/call` de `probe_tool` (`arguments={"query": "synthetic"}` para
    `research_quick_search`, `{}` para os demais). Sucesso com `publish=True` publica
    `current.tools`, `active=True`, `state="running"`, `life.intent="enabled"`,
    `last_test="passed"` na `server.revision` nova (revisão de `server` é incrementada).
    Falha marca `last_test="failed"` e `problem_code="test-failed"`, salvos em
    `config.json`, o que projeta `status="problem"`, `label="Com problema"`.
  - `project_lifecycle` (`official_set.py`) combina intenção e observação do broker:
    `disabled` quando `intent="disabled"`; `problem` quando `last_test="failed"` ou
    `problem_code`, ou em falha observada de servidor ativo (`container-missing`,
    `image-missing`, `stopped`); senão `awaiting-configuration` quando faltam requisitos,
    `last_test != "passed"`, `needsRetest` ou `intent != "enabled"`; senão `ready`.
    `list()` chama `recover_pending()` (que só devolve journals que **não** conseguiu
    resolver) e inclui `lifecycle` apenas para os IDs oficiais, além de
    `configuration` com `_redact` (redige valores `kind=secret` e `source` de
    `app_mounts` de segredo, mas preserva `source` de `app_mounts` de dados) e
    `dockerObservation`/`mcpConnectivity` observados pelo broker (`_observe`).
  - `service.list()` não devolve `installation_id` no topo; o driver pode ler
    `load_config(config_path).tools.mcp_docker.installation_id` (leitura) ou recebê-lo
    do retorno de `migrate_schema`/`register_official_set`. `export_capabilities()`
    grava `mcp-docker/capabilities.lock` (`schema_version` 1) sob `run_serialized`.

- **Concorrência, canal com o gateway e ciclo dos contêineres.**
  - `WebUISettingsConfig.run_serialized` usa `threading.RLock` **e** `FileLock` em
    `config.json.lock`: serializa entre processos (gateway ativo e driver externo).
    Por isso um driver `DockerMcpService` executado por `docker exec` dentro do
    contêiner do gateway usa a mesma exclusão de arquivo do gateway, mas **não**
    atualiza o `MCPProvider` em memória do gateway na mesma chamada.
  - As rotas WebUI `/api/settings/mcp-docker/*` exigem sessão com senha, WebSocket de
    mutação autenticado, elevação e `local` (peer loopback, Host loopback e
    `X-Forwarded-*` loopback). O instalador nunca conhece a senha, então o caminho dele
    para o gestor é chamar `DockerMcpService` via `docker exec` no contêiner do gateway
    (compartilha mount namespace, netns onde o broker escuta `127.0.0.1:18081` e envs
    `PERCIVAL_MANAGED_SECRET_*` e `PERCIVAL_BROKER_TOKEN_GID`).
  - Recarga do runtime do gateway (`cli/gateway_runtime.py` e `agent/tools/mcp.py`):
    `MCPProvider.connect()` roda no `before_run` de cada turno e em
    `_retry_mcp_readiness` (a cada 30 s). Quando `_managed_specs` está vazio e há
    servidor `active` com `state="running"` em `config.json`, `connect()` chama
    `reload()`, que chama `_reconcile_managed` (`broker.reconcile`) e conecta
    `http://127.0.0.1:18081/mcp/<server_id>` com o token do broker. `reload()` também
    é chamado diretamente na rota WebUI de `test-official` (não na rota de
    `register-official-set`).
  - `probe` no broker (`broker.py`) recusa contêiner existente (`409 probe refuses an
    existing container`) mesmo com `_STORE` vazio, e remove o contêiner em caso de
    exceção interna do probe. `deactivate` no broker chama `_remove` (remove o
    contêiner), mas com `server_id` ausente de `_STORE` cai em `404 unknown server_id`
    (apenas `exclude` age nesse caso, e `exclude` apaga o registro no gestor). Para
    limpar contêiner próprio remanescente antes de um reteste sem gravar
    `intent="disabled"`: garantir `_STORE` via `broker.action("hydrate", ...)` quando
    `status.registered` for falso e chamar `broker.action("deactivate", ...)` direto
    (não altera `intent` em `config.json`), depois `configure_official` e
    `test_official`. `BrokerClient` aceita `hydrate` em `_OPERATIONS`. Contêineres dos
    quatro apps são criados/removidos exclusivamente pelo gestor/broker — a IaC nunca
    usa `docker run`/`docker rm` direto nesses quatro.

- **Token, política, mounts e pré-requisitos do broker (`broker.py`, `client.py`, `mount_policy.py`, `acquisition_policy.py`).**
  - Token (`BrokerClient.token()` no gateway): `len >= 32`, `0o400` (leitura do dono),
    proibido `0o027` (escrita/exec grupo, qualquer acesso alheio); se `0o040`
    (leitura de grupo), `st_gid` precisa ser igual a `PERCIVAL_BROKER_TOKEN_GID`
    (default `65532`); `st_uid` em `{uid do processo gateway, 0}`. No HTTP do broker:
    `token_file.stat().st_mode & 0o037 == 0` e `Bearer` comparado com `hmac.compare_digest`
    (`401` antes de qualquer rota sem token). Modo `0640`, dono `uid` do gateway e
    grupo `token_gid` satisfaz ambos; broker com `group_add` contendo `token_gid`
    (rodando `user: "65532:65532"`) lê o token por grupo.
  - Política do broker (`PERCIVAL_BROKER_POLICY_FILE`): `load_acquisition_policy`
    exige arquivo regular, não symlink, `st_mode & 0o222 == 0` (`0444`) e tamanho
    1..64 KiB. **Também `_verify_local` carrega a política**: sem
    `PERCIVAL_BROKER_POLICY_FILE` montada e válida, o `verify-local` que
    `register_official_set` executa falha com 403 no broker. Montar a política do
    bundle (`broker/policy.json`, cujos 4 repositórios e `linux/amd64` batem com os
    pins) é pré-requisito obrigatório do 2.1, não opcional.
  - `MountPolicy`: `protected` inclui `DockerRootDir` resolvido, `state_root`
    (`PERCIVAL_STATE_HOST_PATH`), caminho do token e diretório do socket
    (`/run/docker.sock` -> protege `/run`). Token precisa estar dentro de `state_root`.
    Origens de `app_mounts` não podem sobrepor `protected` nem `_SKIP`
    (`/proc`, `/sys`, `/dev`, `/run`). Para todo bind o broker faz `lstat` de **cada
    componente** do caminho sob `/host-inventory` (`resolve_host_path`) e `exists()`:
    logo todos os ancestrais precisam permitir atravessia (`--x`) para o UID/grupos do
    broker, mas não é preciso dar leitura no diretório de dados final. `mounts: []`
    (lista vazia, diferente de `None`) gera zero binds `/host` — só os `app_mounts`
    declarados, mais covers apenas se houver bind sob `/host`.
  - `official_set.managed_secret_paths` lê `PERCIVAL_MANAGED_SECRET_ROOT` (**caminho
    host**, usado para `mount.source` no broker) e `PERCIVAL_MANAGED_SECRET_PATH`
    (**caminho no contêiner do gateway**, onde o arquivo é escrito). No broker só
    `PERCIVAL_MANAGED_SECRET_ROOT` é usado (comparado com `mount.source` e lido via
    `/host-inventory`); no gateway ambos são necessários e precisam apontar para a
    mesma raiz física. `provision_secret_directory` no gateway cria/chown `0710` com
    grupo `PERCIVAL_BROKER_TOKEN_GID` (gateway não-root só consegue `chown` para GID do
    qual ele próprio faz parte — por isso `token_gid` deve estar em `os.getgroups()`/
    `os.getgid()` do gateway). Arquivos de segredo gerenciados são `0444` (o app lê
    pelo modo; binds de segredo são individuais e `read_only` pelo `MountPolicy` e por
    `authorize_official_secrets`).
  - `broker.ready()` exige `DOCKER_HOST` ausente ou `unix:///var/run/docker.sock` /
    `unix:///run/docker.sock` e `DOCKER_BIN` igual a `/usr/bin/docker`, Engine rootful,
    servidor 27.x ou exatamente 29.10.1 (outro 29.x só com
    `PERCIVAL_DISPOSABLE_ENGINE29=1`), cliente 27.x/29.x, e confere por `docker inspect`
    em `PERCIVAL_GATEWAY_CONTAINER_NAME` (precisa ser o **nome real** do contêiner do
    gateway — usar `container_name` explícito ou `<projeto>-nanobot-gateway-1` — e não
    o nome de serviço genérico) que o bind de `/home/nanobot/.percival` tem `Source`
    igual a `PERCIVAL_STATE_HOST_PATH`. O overlay `docker-compose.mcp-broker.yml`
    usa `network_mode: service:nanobot-gateway` (broker em `127.0.0.1:18081` no
    namespace do gateway, sem portas publicadas — o Plano 18 Fase 4 mostrou que publicar
    a porta do broker não entrega conexões externas a ele), `/` RO em `/host-inventory`,
    `/proc/1/mountinfo` RO em `/run/host-mountinfo`, token RO em
    `/run/secrets/percival-broker-token`, healthcheck `python3 -m nanobot.mcp_docker.probe`
    e `user: 65532:65532`.
  - Perfil de runtime do broker (`runtime_profile.py`) já fixa tetos default de 1024 MiB
    (`PERCIVAL_MCP_MEMORY_LIMIT_MB`) e 256 processos (`PERCIVAL_MCP_PIDS_LIMIT`), `--user`
    por app (`65532:65532` Notes, `1000:1000` demais), prazos de `initialize` (18 s
    Notes/Khan/DR, 120 s AgentMail), `stop_timeout_s` de Khan = 15 s com SIGTERM (o
    fechamento por EOF do Khan no perfil gerenciado foi encerrado no Plano 18 Fase 4: o
    attach sem `--attach stdin` não entrega EOF e o broker usa SIGTERM com 15 s de
    graça — compatível com o texto do item 2.2). Broker cancela chamadas em curso antes
    de desativar (Plano 18 Fase 4). Envs obrigatórias e defaults de Khan já estão em
    `OfficialServer.plain_env` (`KHAN_WORKSPACE_DIR=/data`, `KHAN_ENABLE_LOCK=true`,
    `KHAN_DEFAULT_CALENDAR=nanobot`, `KHAN_TIMEZONE=America/Sao_Paulo`).

- **Adaptações necessárias na IaC existente para o sidecar não quebrar gates.**
  - `lifecycle.divergences`/`core_containers`: exigem serviço em
    `CORE_SERVICES = (nanobot-gateway, nanobot-cli)` e `binds_state` para todo
    contêiner do projeto Compose — com o broker no projeto isso recusaria o sidecar.
    Precisam aceitar `percival-mcp-broker` com label e projeto desta instalação, sem
    bind do diretório de estado e com os binds esperados do broker, e parar o broker
    antes do gateway em `stop_containers`/`stop_writers`. Serviços desconhecidos no
    projeto continuam recusados. `core_service.py` delega a `core_containers`.
  - `activation.verify` (`_writers`): exige `running == [gateway]` entre contêineres
    com `INSTALLATION_LABEL` — precisa receber os IDs verificados dos sidecars
    permitidos (`allowed_sidecars`) para não confundir o broker com segundo writer.
  - `recovery.py`: `reactivate` usa `activate_gateway_argv` (só sobe gateway). Para
    receita preservada com broker precisa subir gateway+broker e checar antes de parar
    writers que a imagem do broker da receita preservada está presente localmente
    (recuperação nunca puxa).
  - `deployment.lock` (`pblabs-deployment-lock/v1`) e `deployment.attempt.json` podem
    permanecer no schema atual (o launcher `installed_client` e `LAUNCHER_MODULES`
    não mudam; composição/identidade de release na seleção de geração é item 3.1).
    `prune_generations` apaga diretórios de geração antigos: política do broker e
    entrada somente leitura para o gestor devem ficar fora de `compose/<geração>/`
    (ex. em `deployment_lock.private_directory()`) para não sumirem em recuperação.
  - `survey`/`foreign_writer` ignora contêineres com `INSTALLATION_LABEL` e projeto
    iguais aos desta instalação; os quatro apps criados pelo broker usam `docker run`
    sem label de projeto Compose e sem publicar portas e só montam `/vault`/`/data`/
    segredos — não são writers. `health_gate.correlate` verifica portas publicadas e
    binds de estado/`Work` do gateway por subconjunto, não pela lista exata de mounts
    do gateway.

*Estado do host e probes descartáveis executados em 2026-12-31 (todos limpos ao fim):*

- **Instalação viva no daemon do host (não tocar).** Está rodando
  `percival-nanobot-gateway-1` (projeto `percival`, label de instalação `host-percival`,
  portas 18790/8765, estado em `/home/bill/.percival` e registros em
  `~/.config/pblabs/percival/`), um contêiner `percival-mcp-broker` ativo sem labels
  Compose e contêineres MCP do Positronic e do gestor (`khan-calendar`, `agentmail`,
  `weather`, `osm`, `deep-research` — IDs diferentes dos IDs oficiais). Nada disso foi
  parado, reiniciado ou alterado.
- **Três contêineres oficiais parados do Plano 18 Fase 4 no Engine do host.**
  `percival-mcp-pblabs-percival-{notes,khan-calendar,deep-research}` (`Exited 143` há
  ~4 h, labels `owner=percival` e `instance-id` UUID válido — `inspect-owner` do
  broker os classifica como `owned`). Para um estado novo (`current is None`), o
  `register_official_set` os trata como `conflict`. Para não apagar contêineres que
  não foram criados nesta sessão, o ensaio real limpo da Fase 2 deve rodar num **DinD
  29.10.1 isolado** (e não no Engine do host).
- **Sem `sudo` sem senha.** `sudo -n true` exige senha (`groupadd` sem senha não
  funciona). Conta `bill`: `uid=1000`, `gid=1000`, grupos suplementares `966(docker)`
  e `998(wheel)`. `/` é `0755`, `/home` `0755` e `/home/bill` `0755` (`bill:bill`).
  O grupo privado do usuário (`gid=1000`, nome `bill`, `gr_mem` ⊆ `{bill}`) atende
  como grupo dedicado do par sem elevação e sem cair no grupo `docker` (966) nem em
  root (0). Para pastas de dados com dono `65532:65532` (Notes), usar contêiner
  auxiliar root sobre o bind do caminho dedicado (`chown`/`chmod` dentro do helper,
  `--network none`, `--pull never`), como no Plano 18 — `chown` para outro UID falha
  sem `CAP_CHOWN`. Em hosts onde `/home/<user>` seja `0700` sem acesso de grupo para
  `token_gid`, verificar a travessia a partir do contêiner do broker e recusar com
  orientação, sem `chmod` silencioso no `HOME`.
- **Compose v5.8.1 `config --format json` (testado offline em tmpdir).**
  `network_mode: service:nanobot-gateway` permanece `"service:nanobot-gateway"`;
  `depends_on: [x]` vira objeto `{"x": {"condition": "service_started", "required": true}}`;
  `group_add` é lista de strings; `ports` tem `published` como string (`"28790"`) e
  `host_ip`; `read_only: false` é omitido no JSON e `create_host_path: false`
  permanece; `image: "sha256:<64hex>"` também é aceito pelo Compose, mas a receita de
  release deve manter a referência OCI imutável `repo:tag@sha256:…`.
- **DinD 29.10.1 descartável (probes removidos com `docker rm -f` e `rm -rf`).**
  Socket dockerd nasce `0660` grupo `2375` (grupo `docker` interno do dind). Com
  `docker run --privileged -v <host_dir>:/run/dockersock docker:29.10.1-dind dockerd
  -G 1000 --host=unix:///var/run/docker.sock --host=unix:///run/dockersock/docker.sock`,
  o socket `<host_dir>/docker.sock` aparece no host `0660 0:1000` e o usuário `bill`
  (`gid` 1000) usa normalmente (`docker info` retorna ServerVersion `29.10.1`,
  `OSType=linux`, `Driver=overlayfs`, `SecurityOptions` sem `rootless`). Como
  `engine_selection.prove_local` aceita qualquer socket Unix local existente e
  `Path.home()` respeita `HOME` (base também de `deployment_lock.private_directory`
  e `distribution_compose.default_state_source`/`default_work_source`), dá para rodar
  a etapa protegida real com `HOME` temporário e `DOCKER_HOST` apontando para esse
  socket sem tocar em `~/.percival` nem em `~/.config/pblabs/percival` do host. Bind
  do diretório de trabalho do host dentro do dind **no mesmo caminho absoluto**
  (`-v <dir>:<dir>`) mantém as strings de caminho iguais para host, daemon interno,
  gateway e broker. `docker save <repo>@sha256:…` seguido de `docker load` **não**
  preserva `RepoDigests`; `docker pull` anônimo real dentro do dind foi testado para
  Khan `0.4.4` e baixou e registrou `RepoDigests` e `linux/amd64` corretos.

### Critérios técnicos consolidados da implementação IaC

O bloco abaixo registra os critérios técnicos que orientaram a implementação dos itens
2.1–2.3. Eles estão refletidos nos registros de execução logo adiante; não são uma
pendência separada.

- **2.1 — Compose e provisão de base (IaC).**
  - `distribution_compose.py`: manter `render`/`materialize`/`prepare`/`validate_rendered`
    core-only com saída padrão idêntica e adicionar modo par (broker em `BROKER =
    "percival-mcp-broker"`, `container_name` explícito no gateway e
    `PERCIVAL_GATEWAY_CONTAINER_NAME` correspondente, `ports` do host parametrizável
    a partir de `--health-endpoint`/`--webui-endpoint` mantendo container 18790/8765 e
    host loopback padrão 18790/8765). Broker com referência OCI imutável de
    `composition.broker.reference` (estrita, validada por `release_composition`), mesma
    `platform` `linux/amd64`, `user 65532:65532`, `network_mode: service:nanobot-gateway`,
    `depends_on` em gateway, sem `ports`, socket `/var/run/docker.sock` montado só no
    broker (`DOCKER_HOST=unix:///var/run/docker.sock`), `/` RO, mountinfo RO, token RO,
    política RO (`PERCIVAL_BROKER_POLICY_FILE=/run/secrets/percival-mcp-acquisition-policy.json`),
    `PERCIVAL_STATE_HOST_PATH`, `PERCIVAL_TOKEN_HOST_PATH`, `PERCIVAL_HOST_MOUNTINFO`,
    `PERCIVAL_HOST_INVENTORY=/host-inventory`, `PERCIVAL_MANAGED_SECRET_ROOT` (path host),
    tetos `PERCIVAL_MCP_MEMORY_LIMIT_MB=1024` e `PERCIVAL_MCP_PIDS_LIMIT=256`, `init`,
    `read_only`, tmpfs `/tmp`, `cap_drop ALL`, `no-new-privileges`, healthcheck do broker,
    `mem_limit`/`memswap_limit` 512m, `stop_grace_period 30s`, `restart unless-stopped`,
    `group_add` com `socket_gid` e `token_gid` e label `INSTALLATION_LABEL` nos três
    serviços. Gateway com `PERCIVAL_BROKER_EXPECTATION=sidecar`, `group_add` com
    `token_gid`, envs de token/GID/segredo e binds de estado, `Work`, raiz de segredos
    e entrada RO do gestor (`create_host_path: false` em todos). Validar tudo no
    `config --quiet` e `config --format json` e verificar em runtime (via exec nos
    contêineres) UIDs/GIDs/grupos efetivos e ausência de socket no gateway. Nunca
    definir `PERCIVAL_DISPOSABLE_ENGINE29`.
  - Grupo `token_gid`: `resolve_token_gid` escolhe grupo privado do usuário (ex.
    `gid` primário quando `gr_name == pw_name` e `gr_mem` ⊆ `{username}`), nunca `0`
    nem `socket_gid`; recusa com orientação acionável se não houver (sem fallback
    para grupo `docker`). `socket_gid` lido por `os.stat` real do socket.
  - Arquivos no host sob a exclusão da etapa protegida: token `<state>/mcp-docker/broker-token`
    `0640` dono UID gateway e grupo `token_gid` (gera `secrets.token_hex(32)` se ausente;
    se existente e válido, preserva o valor e só ajusta grupo/modo para o par, validando
    sempre com `check-token` do produto == `ok`); política derivada do bundle em arquivo
    `0444` fora de `compose/<geração>` endereçado por `brokerPolicySha256` (não symlink,
    conferido `validate_policy`); raiz de segredos fora de `state`/`Work` com `0710` e
    grupo `token_gid` (ancestrais que criarmos `0710`, ancestrais pré-existentes só
    verificados) e prova com arquivo sintético `0444` de travessia pelo broker e leitura
    com bind individual RO para o UID do app (escrita recusada), removendo o probe
    depois. Dados novos de Notes/Khan em caminhos dedicados fora das raízes protegidas
    (ex. sob `<profile>/.local/share/pblabs/percival/...`) só para servidores elegíveis
    (sem bind de dados ainda), com dono/UID do app preparado por helper root descartável.
  - Ajustes de suporte ao sidecar em `lifecycle.py`, `activation.py` (`allowed_sidecars`)
    e `recovery.py` (reativar par e conferir imagem do broker local antes de parar writers).
    Novos módulos de stage/assets precisam ser ASCII-only, sem `'''` e sem `Path(__file__)`
    no topo, e entrar em `STAGE_MODULES` e `build_install_assets.MODULES` na ordem de
    dependência, com `bootstrap/install-percival.{sh,ps1}` regenerados e `--check` verde.

- **2.2 — Integração do gestor (IaC consumindo as operações tipadas do Plano 18, sem mudar `nanobot`).**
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
  - Política por servidor (com `apply` idempotente e CAS relido do `load_config` antes
    de cada chamada): `intent == "disabled"` nunca é reconfigurado, retestado nem
    reativado. Novo `register` de Notes/Khan: preparar bind de dados dedicado, chamar
    `configure_official(data_source=..., environment={})` (aplica `mounts: []`,
    `app_mounts` em `/vault` ou `/data` graváveis e defaults de `plain_env` do Khan) e
    `test_official(publish=True)`. `unchanged` com `ready` ativo e rodando: preservar
    tudo sem retestar. `unchanged` ainda não pronto (ou `problem`/`untested` de
    instalação incompleta) com `intent != "disabled"`: retestar com `data_source=None`
    quando já houver bind de dados (preserva caminho e env escolhidos; se faltar bind
    de dados elegível usar o dedicado), garantindo antes que não sobrou contêiner
    próprio que faria `probe` dar 409 (limpeza via `hydrate` + `deactivate` do broker).
    `image-replacement`: respeitar `intent=disabled` preservado; nos demais com
    requisitos presentes, testar/publicar mantendo config existente. Falha de
    `test_official` capturada por app (o próprio método grava `problem`/`test-failed`)
    para não abortar o loop antes de colher os quatro resultados. AgentMail e Deep
    Research sem configuração ficam apenas registrados (sem `configure_official`), em
    `bridge` e `mounts: []` com `app_mounts` só de segredos quando configurados
    depois; a ativação posterior publica tools pelo mesmo `test_official(publish=True)`
    (coberto em teste de modelo do gestor e reaproveitando evidência do Plano 18).
    Chamar `export_capabilities()` ao final.

- **2.3 — Consolidação, estados e saída (IaC).**
  - Exigir antes de `write_deployment_record`: gateway saudável e correlacionado
    (`health_gate.wait_ready`), broker operacional (contêiner único com labels
    corretos, rodando a imagem do pin, `health` `ready=True` via `BrokerClient` a partir
    do gateway com deadline e sem acionar pull, HTTP 401 sem token comprovado do
    namespace do gateway, `catalogAcquisitionSupported` confirmando política válida
    montada, grupos efetivos nos dois contêineres), as quatro imagens MCP revalidadas
    (recibo + `verify-local`) e entrada do gestor para cada um dos 4 IDs com `status` e
    `label` consistentes.
  - Instalação limpa: Notes e Khan `Pronto` somente com `lifecycle.status == "ready"`,
    `lastTest == "passed"`, `active` e tools publicadas (> 0); AgentMail e Deep
    Research `awaiting-configuration` (`Aguardando configuração`), `active=False`, sem
    tools e com ausência de contêiner comprovada (`dockerObservation == "container-missing"`
    e `inspect-owner` = `absent`). Na atualização/reexecução, respeitar desativações e
    pendências existentes (Notes/Khan com `intent=disabled` e status `Desativado` não
    bloqueiam a conclusão). Imagem ausente, registro incompleto ou Notes/Khan que
    deveriam iniciar falhando na prontidão impedem concluir a geração: não grava
    `deployment.lock` novo e, se `stop_writers` já ocorreu no swap, aciona o rollback
    existente antes de substituir o último registro saudável (o rollback só preserva a
    falha; o último `deployment.lock` bom nunca é substituído por candidato que não
    passou no gate).
  - Serviço antes `Pronto` que deixa de estar `ready` na troca: registrar `condition`
    real distinguindo regressão do candidato (pin trocado, `network="none"` sem
    dependência externa, `image-missing` ou broker indisponível) de indisponibilidade
    externa (app `bridge` com pin inalterado, broker e contêiner íntegros). Regressão do
    candidato bloqueia e dispara recuperação/rollback antes de substituir o registro
    saudável; indisponibilidade externa mantém o estado `Com problema` com motivo e
    próxima ação sem derrubar o core saudável por terceiro indisponível. Caminhos de
    retomada (`conclude_activation` e `already`) também reportam os estados do gestor.
  - Saída compatível (também usada pela Fase 4 item 4.3): estender `write_status`/
    `read_status` com `mcpResults` opcional (ausente nos caminhos core-only, formato
    antigo inalterado) e gravar `mcp-installation-result.json` (`0600`, privado).
    Em `install_bootstrap.py`, emitir linhas adicionais `percival-install: mcp <json>`
    (um por app, com `serverId`, `name` amigável, `status`, `statusLabel` do gestor,
    `intent`, `lastTest`, `toolsCount`, `missing` (só nomes de requisitos), `containerPresent`,
    `problemCode`, `reason`/`reasonText`, `nextAction`/`nextActionText` e `condition`
    quando aplicável) e `mcp-summary ...` **mantendo intactos** `result=`, `state=`,
    `diagnosis stage=... action=...`, canal stderr e códigos de saída atuais; `--inspect`
    continua read-only e sem linhas `mcp`. Cada resultado de servidor tem motivo e
    próxima ação determinísticos por código (sem valores de env nem caminhos privados).
    Na saída guiada, linha por MCP com o nome amigável e rótulo (`Pronto`,
    `Aguardando configuração`, `Desativado`, `Com problema` no PT), motivo/próxima ação
    quando `Com problema` e indicação de configurar pendentes na área MCP da WebUI
    (fluxo do Plano 20), mesmo sem provedor de modelo configurado.

### Registro de execução da Fase 2

- [x] **2.1 · Renderizar o Compose.** Incluir gateway e broker com referências imutáveis, socket
  exclusivo do broker, canal autenticado em loopback e mounts mínimos. Provisionar e verificar
  o token com grupo dedicado no contexto efetivo de UID/GID dos dois serviços.
  Provisionar a raiz de segredos fora do estado protegido e do workspace, com as
  visões do gateway e do broker apontando para a mesma raiz dedicada. Verificar a
  travessia dos diretórios `0710` pelo grupo dedicado e os binds individuais
  somente leitura para o UID do app. Vincular a identidade do broker,
  o projeto e o Engine ao registro da instalação. Preservar os contratos atuais de WebUI, TUI,
  `Work`, autenticação e KG. Os contêineres dos quatro apps são criados e reconciliados
  exclusivamente pelo gestor.
  [Receita atual](../../../positronic-bean-IaC/scripts/distribution_compose.py) ·
  [Diagnóstico do token](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md)

  **Execução — 2026-12-31 (IaC `9fcb8c5`).** A receita agora materializa o par gateway/broker
  com referências OCI imutáveis, `network_mode: service:nanobot-gateway`, portas somente no
  gateway em loopback e socket Docker exclusivo do broker. O bootstrap resolve o grupo privado
  do usuário, lê o GID real do socket, provisiona token `0640`, política `0444`, raiz de segredos
  e entrada do gestor fora de estado/`Work`, e recusa sobreposições ou permissões divergentes.
  O Compose valida o token e os binds individuais somente leitura, o broker usa `user 65532:65532`,
  `group_add`, `cap_drop ALL`, `no-new-privileges`, limites e healthcheck; o gateway mantém
  WebUI/TUI, `Work`, autenticação e KG. Lifecycle, activation e recovery reconhecem o broker como
  sidecar e param/reiniciam o par sem tratá-lo como escritor adicional. Assets foram regenerados.
  **Checkpoint intermediário:** `build_install_assets.py --check`, `py_compile`, `git diff --check`
  e 52 testes focados de Compose/recovery passaram. A suíte ampla permanecia limitada pelos testes de rede do
  sandbox; a publicação/pull do broker é gate posterior de release.
- [x] **2.2 · Integrar a operação do gestor.** Entregar a composição verificada em entrada somente
  leitura e protegida contra escrita da sessão do agente. Vincular o pedido à instalação e à
  autorização do bootstrap. Reusar a exclusão de escritores da etapa protegida e a operação
  tipada do Plano 18. O gateway permanece escritor da configuração quando ativo. Inicializar
  o schema 2 em instalações novas. Preparar dados novos de Notes e Khan somente para instalações
  elegíveis, em caminhos dedicados fora das raízes protegidas pelo broker. Aplicar
  `mounts: []` e declarar os binds graváveis em
  `app_mounts` para `/vault` (`65532:65532`) e `/data` (`1000:1000`), respectivamente,
  com rede `none`. Usar `KHAN_WORKSPACE_DIR=/data`, lock habilitado e os defaults
  `nanobot` e `America/Sao_Paulo` no caso novo. No broker, a parada gerenciada do
  Khan usa SIGTERM com 15 s de graça.
  AgentMail e Deep Research usam bridge e recebem apenas os binds individuais de segredo
  quando configurados. O broker aplica o modo de rede, e o acesso aos destinos externos
  depende da rede do host. Usar os tetos padrão de 1 GiB e 256 processos verificados com
  a carga sintética gerenciada, com limites superiores sujeitos à política do deployment.
  O Deep Research retorna relatórios como texto. Em upgrade, respeitar
  instâncias e escolhas existentes e apresentar conflitos de ID ou de ownership para
  resolução explícita. Em upgrade de schema 1, consultar o estado. Quando a revisão for conhecida,
  pedir autorização para a migração na confirmação da instalação. Caso só seja conhecida depois, pedir a
  confirmação no passo de migração, antes de alterar o estado. Uma confirmação aplicável pode
  ser reusada na retomada. Sem autorização, preservar a geração anterior.

  **Execução — 2026-12-31 (IaC `f451b26`, assets `94f2cd8`).** O `manager_driver.py` sela
  `official-set.json`, `receipt.json` e `delivery.json` em diretório `0555`, com
  arquivos `0444`, hashes da composição/recibo, identidade da instalação/Engine/projeto,
  autorização do bootstrap e binds dedicados de dados. O Compose monta essa entrada
  como `read_only`; o driver executa dentro do gateway, verifica `ST_RDONLY`, modos,
  hashes, composição, Engine e `imageId` revalidado pelo broker e usa exclusivamente
  `DockerMcpService` para migração, registro, configuração, teste e `export_capabilities`.
  Instalações novas migram para schema 2 com backup; schema 1 existente exige
  `--authorize-mcp-migration` (ou confirmação guiada) e grava autorização `0600` para
  retomada. Notes/Khan recebem diretórios dedicados provisionados por helper root
  descartável com `/vault`/`/data`; o caminho core-only não chama o gestor.
  **Checkpoint intermediário:** `build_install_assets.py --check`, `py_compile`, `git diff --check`,
  69 testes focados (incluindo `test_manager_driver`) passaram. A suíte ampla chegou a
  474 testes; duas fixtures recusam porque criam o socket com o mesmo GID do grupo
  privado, condição que a política de grupo dedicado deve rejeitar. A publicação do
  broker e a prova runtime completa seguem gates posteriores.
- [x] **2.3 · Consolidar a geração e informar o estado.** Exigir gateway e broker operacionais,
  as quatro imagens verificadas e um resultado do gestor para os quatro IDs. Em instalação
  limpa, o registro oficial sozinho deixa os apps pendentes. Configurar os diretórios
  de Notes e Khan pelo gestor, testar `initialize`, `tools/list` e uma chamada segura,
  e publicar as ferramentas pelo gestor antes de reportá-los **Pronto**.
  AgentMail e Deep Research sem configuração devem aparecer **Aguardando configuração**.
  Verificar que o gestor mantém esses dois registros sem contêiner enquanto a configuração
  estiver ausente e disponibiliza as ferramentas depois da ativação bem-sucedida.
  Um servidor instalado que falhe em ativação aparece **Com problema**, com motivo e próxima
  ação. Imagem ausente, registro incompleto ou falha de prontidão de Notes ou Khan quando
  deveriam iniciar impedem marcar a geração como concluída. Reusar a recuperação da fase 3.
  Na atualização, respeitar desativações e pendências existentes. Se um serviço antes pronto
  falhar na troca, distinguir uma regressão do candidato de indisponibilidade externa e
  registrar a condição real. Aplicar a política de recuperação antes de substituir o último
  registro saudável quando a troca falhar. A saída guiada e a saída estruturada mostram o
  resultado da operação e os estados dos MCPs, com acesso à configuração do Plano 20. [Etapa protegida](../../../positronic-bean-IaC/scripts/installation_record.py)

  **Execução — 2026-12-31 (IaC `a0957ac`).** A etapa protegida
  agora só consolida a geração depois de provar gateway correlacionado, sidecar único do
  broker com imagem/digest do recibo, health `healthy`, UID/GID `65532:65532`, grupos
  efetivos, 401 sem token, política de aquisição e os quatro resultados do gestor.
  Notes/Khan precisam estar `ready`, ativos, testados e com tools; AgentMail/Deep Research
  permanecem `awaiting-configuration`, sem tools nem contêiner em instalação limpa.
  Falhas dos apps elegíveis recusam antes de escrever o novo `deployment.lock`, acionando
  o rollback existente em uma troca. O arquivo privado `mcp-installation-result.json`
  (`0600`) registra broker, gate e projeções sem segredos. `write_status` mantém o formato
  antigo e adiciona `mcpResults`; o bootstrap emite linhas `mcp <json>` e `mcp-summary`
  sem alterar `result=`, `state=`, diagnóstico ou códigos de saída.
  **Checkpoint intermediário:** assets sem drift, `py_compile`, `git diff --check`, 86 testes focados
  aprovados. A suíte ampla chegou a 475 testes; 2 fixtures recusam sockets criados com o
  mesmo GID do grupo privado, recusa exigida pela política de grupo dedicado.

## Fase 3 — Reexecução, atualização e recuperação

**Registro de pausa — 2027-01-01 (implementação no código, ainda sem prova runtime DinD).**
A pausa foi solicitada citando "Fase 4", mas todo o trabalho desta sessão foi na **Fase 3**
(itens 3.1–3.3); a Fase 4 não foi alterada e permanece com seus checkboxes originais.
Os três checkboxes da Fase 3 continuam `[ ]` até que a prova runtime em DinD 29.10.1
isolado com gateway, broker e gestor reais seja executada na retomada e os critérios de
fechamento sejam conferidos. Todo o código da Fase 3 está na IaC (`positronic-bean-IaC`);
o pacote Python `nanobot` não foi alterado — a IaC chama `DockerMcpService`, `BrokerClient`
e `load_config` tipados dentro do contêiner do gateway.

### O que está implementado no código da IaC (3.1–3.3)

- **3.1 — Identidade da composição em geração, lock, attempt e decisões.**
  - Identidade de composição: `composition_sha256` de `composition.json` para bundles
    schema 3 (`release_composition.composition_sha256`) e
    `deployment_lock.core_composition_sha256(manifest_digest, platform)` (SHA-256 do
    descritor canônico core-only) para core-only. Helper `composition_id_of(record)`
    deriva a identidade de locks antigos que não têm o campo, mantendo leitura compatível.
  - `deployment.lock` (schema `pblabs-deployment-lock/v1` preservado): campos **opcionais**
    `composition_sha256`, `asset_sha256`, `bundle_sha256` e `broker_reference`, validados
    quando presentes; locks anteriores sem eles seguem `ok` e o launcher `percival`
    instalado continua lendo o formato (campos extras ignorados pelo leitor antigo e
    `LAUNCHER_MODULES` inalterado). Regra de par `state_schema`/`state_contract` separada
    dos novos campos em `OPTIONAL_LOCK_FIELDS`.
  - Origem dos hashes registrados: `asset_sha256` vem de `PERCIVAL_ASSET_SHA256` exportado
    pelos templates Bash/PowerShell (SHA-256 do arquivo do asset quando executado de
    arquivo; do bootstrap Python embutido quando via pipe; fallback para o arquivo
    executado em `asset_sha256()`); `bundle_sha256` é o SHA-256 do manifesto
    `bundle.json` verificado, que cobre o SHA-256 de todos os arquivos do bundle e não
    varia com timestamps de cabeçalho gzip ao reempacotar o mesmo conteúdo.
  - `deployment.attempt.json` (`ATTEMPT_SCHEMA` preservado) ganha campos com leitura
    default `""` em attempts antigas: `composition_sha256`, `previous_composition_sha256`,
    `asset_sha256`, `bundle_sha256`, `broker_reference`, `component_change` e
    `data_scope`. Em retomada (`resumed=True`) preserva esses campos existentes quando
    não informados, junto com `started_at` e `backup_path`.
  - Novo registro privado **`deployment.previous.lock`** (escrito por `write_lock` com
    `previous_lock_path()`, modo `0600`): guarda o último conjunto saudável aceito
    imediatamente anterior a uma mudança de geração/composição. Só rota quando o
    conjunto muda — reaproveitamento de mesma composição ou troca só de bootstrap não
    empurra a mesma geração para `previous`.
  - Geração preservada e chave de backup unificadas em
    `deployment_lock.generation_key(manifest_digest, composition_sha256, with_broker=...)`:
    composições com broker usam `sha256-<composition_sha256>` (Compose em
    `compose/sha256-<composition_sha256>` e backup em `backups/sha256-<composition_sha256>`),
    de modo que **mudança só de broker ou só de MCP com o mesmo digest do core não
    sobrescreve** a receita nem o backup anteriores; core-only mantém os caminhos
    históricos `sha256-<core_digest>`. A pasta da geração com broker guarda também
    `generation.json` (`pblabs-deployment-generation/v1`) com a composição verificada,
    perfil e referências — puro função da composição, determinístico.
  - `preserve_compose` com `generation_meta` é idempotente (reutiliza o diretório
    existente sem tocar inode quando `compose.yml` e `generation.json` são idênticos) e
    recusa sobrescrever geração existente com conteúdo divergente. `prune_generations`
    preserva as pastas de `compose_path` do novo lock, do `previous` e de
    `deployment.previous.lock` (basenames reais, compatível com caminhos legados).
    `state_backup.prune` aceita `str | Sequence[str]` (com `str` mantém comportamento
    anterior) e os backups preservam GID de arquivos compartilhados (`broker-token`
    mantém `token_gid` em backup/restore por `os.chown` best-effort).
  - `lifecycle`: `compare_record`/`compare_resume` comparam `composition_sha256` alvo e
    saudável — attempt de composição diferente é `ambiguous`, e `concluded` exige a
    mesma composição (não basta o mesmo digest de core). Para composição alvo com
    broker, `target_running` exige também o sidecar broker rodando com a imagem alvo
    (`_broker_sidecar_facts`). `expected_compose` usa `compose_path_for` com a mesma
    chave da ativação. Os oito `COMPARED_ITEMS` continuam inalterados.
  - Na etapa protegida, `swap` é decidido por mudança de composição/digest:
    `target_comp != composition_id_of(previous)` mesmo com `manifest_digest` de core
    igual dispara swap completo; mesma composição (`swap=False`) reaproveita geração e
    não para writers. Troca só de bootstrap (`asset_sha256`/`bundle_sha256` diferentes,
    composição igual) emite `composition=reused ... runtime-generation=reused
    asset-changed=yes/no bundle-changed=yes/no`, grava evento `composition-reuse` no
    `install.log` e atualiza os hashes no `deployment.lock` sem recriar contêineres nem
    rotacionar `previous`.
  - O gestor (`manager_driver`, modos `apply` e `reconcile-recovery`) preserva digests
    ativos (`register_official_set` idempotente retorna `unchanged` sem incrementar
    revisão quando nada muda), credenciais, diretórios escolhidos (`data_source=None`
    quando já existe bind `kind="data"` gravável elegível em `data_target`, usando o
    diretório dedicado só quando o bind elegível falta) e `intent="disabled"` (nunca
    retesta, reconfigura nem publica tools em servidor desativado; limpa container
    `owned` residual via broker sem alterar `intent` em `config.json`). Apps já
    `ready` (`status == "ready"`, `active`, `state == "running"`, `lastTest == "passed"`)
    não são reconfigurados nem retestados. Apps `ready` já ativos não duplicam contêineres.

- **3.2 — Coordenação de escritores por componente e contrato de dados.**
  - Classificação por componente e escopo de dados em `classify_swap_components`:
    `componentChange` (`initial`, `core`, `broker`, `mcp` ou combinações com `+`,
    `bootstrap`, `none`) e `dataScope` (`none`, `runtime-only`, `core-state`,
    `mcp-data`, `core-state+mcp-data`); `classification` por contrato de estado do
    core (`state_contract.classify`) continua sendo calculada antes de parar writers e
    recusa `downgrade`/`incompatible` com nada parado. Ambos são emitidos e gravados na
    attempt e no `install.log`.
  - Ordem de escrita em swap: validações de identidade, migração schema 1 autorizada e
    contrato do core antes de parar → pré-verificação de preservação da geração anterior
    (`preserve` stage: Compose anterior presente e imagens anteriores de core, broker
    e pins MCP da composição preservada presentes no Engine com `RepoDigests` e
    plataforma; falha recusa com `reconciliation` exit 11 **sem parar writers**) →
    **quiesce dos MCPs pelo gestor/broker** (`state_backup.quiesce_managed_servers` →
    `manager_driver` modo `quiesce`, antes de `stop_writers`) → IaC para writers do
    Compose (`stop_writers` com sidecar antes do gateway) → backup do state e verificação
    → `mcp-preservation.json` (`0600`) e `backup_app_mounts` verificados → `update_attempt("backup")`
    → bind/token/init/credencial → IaC sobe gateway e broker (`start_gateway` com `pair`
    da receita e `force_recreate` em swap, `--pull never`) → `run_manager` (gestor
    registra/configura/testa/publica) → se `configChanged`, IaC recria o par
    (`start_gateway(force_recreate=True)`) para o processo do gateway carregar as tools
    publicadas no `MCPProvider` e repete `wait_ready` → `consolidate_mcp` →
    `activation.verify` → `write_deployment_record` (lock por último, atomicamente).
  - `manager_driver` modo `quiesce`: reconcilia `recover_pending()` primeiro e falha
    se sobrar journal não resolvido; faz **duas passadas** — primeiro verifica
    `inspect-owner` de todos os IDs oficiais para recusar qualquer `foreign` **antes**
    de parar qualquer MCP e coleta snapshot (`intent`, `active`, `state`,
    `serverRevision`, `dataSources`, `secretPaths` — só caminhos, nunca valores de env
    ou conteúdo de segredos) — depois interrompe via broker (`hydrate` se o `_STORE`
    volátil do broker está vazio, seguido de `deactivate` com SIGTERM e grace do perfil)
    sem reescrever `active`/`intent` em `config.json`. Roda via `docker exec` no gateway
    atual quando ele está rodando ou em contêiner helper no namespace de rede do broker
    (`--network container:<id>`, `--pull never`, imagem core local) quando só o broker
    está vivo; se nenhum está vivo, só passa quando não restam containers com label
    `percival.mcp-docker.managed-by=percival-broker`, senão recusa diagnóstica.
  - Limpeza e CAS no script do gestor: antes de `test_official` ou `configure_official`
    faz `stop_owned` (`hydrate` + `deactivate` do broker para container `owned` ou
    `server.active` residual), eliminando `probe` HTTP 409 por container existente e
    `deactivate` 404 em broker recém-reiniciado. Chamadas com CAS (`configure_official`,
    `test_official`, `register_official_set`, `migrate_schema`) usam wrapper `cas()` que
    relê `load_config` a cada tentativa (até 4) somente em `"revision conflict"` HTTP 409,
    sem mascarar outras recusas 409. AgentMail/Deep Research com requisitos ausentes
    ficam registrados, `active=False` e **sem contêiner** (`inspect-owner` `absent`);
    com requisitos presentes e `intent != "disabled"` são testados/publicados.
    `export_capabilities()` roda ao final e `consolidate_mcp` agora exige
    `capabilitiesSha256` (projeção `capabilities.lock` gerada pelo gestor).
  - Backups de dados por app (`state_backup.backup_app_data`/`verify_app_data`/
    `compare_app_data`/`restore_app_data`): helper root descartável (`docker run --rm
    --pull never --network none --user 0:0 --entrypoint python3 <core local>`) com
    script Python stdlib embutido, lê diretórios `0700` de outro UID (vault do Notes em
    `65532:65532`) sem alargar permissões no host, grava `manifest.json` com SHA-256,
    tamanho, modo, UID e GID por arquivo/diretório e links simbólicos, usa staging
    `.incoming-<pid>` e troca por `rename` para `backups/<gen>/app-data/<server_id>/`.
    Falha ou falha de verificação antes de `update_attempt("backup")` impede a migração
    do gestor e, após `stop_writers`, aciona o rollback existente.
  - Gate `consolidate_mcp`: `statusLabel` amigável além de `label`, `reason`/`nextAction`/
    `condition` determinísticos distinguindo `candidate-regression` (apps locais
    Notes/Khan `network="none"`) de `external-dependency` (AgentMail/Deep Research
    `network="bridge"`). Em upgrades (`freshInstallation=False`), apps oficiais com
    `missing` e `intent != "disabled"` também precisam estar `awaiting-configuration`
    sem contêiner. Último `deployment.lock` saudável nunca é substituído por candidato
    reprovado no gate (escrita só após todos os gates, com rollback automático após
    writers parados).
  - Base do runtime reusada (sem modificar o pacote): executada a suíte focada existente
    `tests/mcp_docker/test_official_set.py`, `test_broker_call_lifecycle.py` e
    `test_broker_shutdown.py` no checkout do Percival (20 testes aprovados — recriação e
    ciclo de Notes/Khan, `restore_backup`/exclusão preservando `official_lifecycle` e
    intenção no schema 2, cancelamento que não bloqueia em lock de chamada e chamada
    seguinte funcionando, timeout/ciclo de chamadas e shutdown do broker). Os casos
    integrados equivalentes na candidata com seis imagens ficam para a prova DinD da
    retomada.

- **3.3 — Recuperação com a geração preservada e retorno ao último conjunto aceito.**
  - Sem novo pull em qualquer caminho (`--pull never` em `reactivate`/`compose up`,
    probes e helpers). `preserved_image` exige imagem local com `RepoDigests` contendo
    o digest pinado; `preserved_generation_images` exige também imagem do broker
    (`broker.reference` da receita preservada) e cada imagem MCP de
    `composition.servers` (`generation.json`) quando o destino tem sidecar. Imagem
    anterior ausente ou divergente recusa antes de parar writers.
  - **Retorno explícito ao último conjunto aceito sem `attempt`**: `--operation recover`
    lê `deployment.previous.lock`; `recovery.plan(..., previous_lock=...)` usa esse
    registro como destino quando `attempt is None` (sem `previous_lock` mantém a recusa
    legada por segurança — comportamento coberto pelos testes anteriores). Recusa se
    `previous_lock` tem identidade de instalação divergente (ambiguidade) ou aponta o
    mesmo deployment já saudável (`nothing to return to`). No retorno explícito, antes
    de sobrescrever o state vivo tira **backup fresco do state de origem** em
    `backups/<chave_do_origin>/` (com writers parados), verifica e grava também
    preservação/dados por app de origem; ao concluir escreve o lock do destino e rota
    `deployment.previous.lock` para a origem — permitindo alternar A↔B entre os dois
    últimos conjuntos aceitos. No caminho com `attempt` mantém a referência de
    `deployment.lock` (deployment saudável que a tentativa substituía), com comparação
    de `previous_digest` e `previous_composition_sha256` em `identity_divergences`.
  - **Destino sem sidecar (perfil público anterior sem sidecar)**: antes de parar o
    broker, reconcilia journals e interrompe/remove containers MCP pelo gestor
    (`quiesce_managed_servers`); depois `lifecycle.stop_writers` (IaC) e
    `lifecycle.remove_broker_sidecar` (só containers do projeto com
    `INSTALLATION_LABEL` e serviço `percival-mcp-broker` verificados, parados e
    removidos com `docker rm`, sem volumes nem imagens). `reactivate` sobe a receita
    preservada sem broker (`pair` lido de `has_broker_service`, `--force-recreate
    --pull never`, somente `nanobot-gateway` nos serviços quando `pair=False`), e não
    executa gestor pós-start nesse perfil.
  - **Legibilidade real da configuração pelo gateway de destino**: `probe_config_readable`
    executa `load_config(Path(.../config.json))` da imagem de destino em contêiner
    descartável (`--network none`, `--read-only`, `--pull never`, bind read-only,
    `--user` do gateway). Motivo de falha nunca inclui stderr do Pydantic (que pode
    trazer `input_value` sensível). Evidência real local obtida na sessão: a imagem
    publicada `pbeanlabs/percival:0.2.5-3b15a6f` declara `mcp-docker-config` com
    `reads: [1, 2]` no `state contract`, mas seu `McpDockerConfig` (`extra="forbid"`)
    **rejeita** `config.json` com `officialLifecycle` e `officialRelease`
    (`ConfigLoadError`: `Unknown setting`). Por isso o contrato declarado sozinho não
    basta na recuperação.
  - Decisão de estado na recuperação: restaura o backup verificado (`state_backup.verify`
    antes de parar writers) quando faltam arquivos duráveis (`missing`),
    `classification == "upgrade"` (regra anterior preservada), destino sem sidecar vindo
    de perfil com sidecar, ou config viva ilegível pelo gateway de destino. Se a config
    viva não é legível e o backup também não for legível, ou no caminho de restore o
    backup não for legível pelo gateway de destino, recusa (`RecoveryError` com
    `reconciliation`) **antes de parar writers**, com `config.json` vivo e lock
    byte-por-byte intactos. No rollback sem backup (falha antes do backup), mantém state
    vivo se legível. `recovery.reactivate` usa `--force-recreate --pull never` para
    subir a receita preservada limpa.
  - **Separação entre retorno de imagem e restauração de dados por app**: para apps com
    `dataSources` no `mcp-preservation.json` do backup do destino,
    `plan_app_data_restore` verifica o backup daquele app e compara com o vivo via helper
    root; só inclui apps que perderam arquivos do manifesto (`missing` durável, ignorando
    sidecars SQLite consolidados) ou cuja pasta viva desapareceu. Apps sem perda mantêm
    seus dados vivos (incluindo arquivos novos criados durante a tentativa). Restauração
    de cada app elegível ocorre com todos os writers e MCPs parados e antes de
    `reactivate`, restaurando conteúdo, UID, GID e modo do manifesto. Arquivos de
    segredo referenciados em `secretPaths` têm presença verificada sem nunca serem
    copiados para backups novos; ausência de segredo referenciado recusa com dados e
    backup preservados. Quando o destino tem sidecar, após `wait_ready` exige
    `health_gate.verify_broker_sidecar` (sem recibo de aquisição, comparando com imagem
    local pinada preservada) e reconcilia pelo gestor do gateway restaurado via
    `manager_driver.reconcile_recovery` (`validate_composition` e `verify-local`
    `--pull never` pelo broker, alinhamento de `register_official_set` só se
    `official_release` divergente, `recover_pending`, preservação de `disabled` e
    prontos, teste/publicação dos demais com requisitos, `export_capabilities()`).
    Gate exige `journalReconciled`, `capabilitiesSha256`, 4 IDs, `disabled` sem
    container e Notes/Khan habilitados `ready`; AgentMail/Deep Research reportam seu
    estado real sem derrubar core saudável por indisponibilidade de terceiro. Projeções
    vão para `write_status` (`mcpResults` opcional, formato antigo intacto).

### Defeitos pré-existentes das Fases 2.1–2.3 descobertos e corrigidos na sessão

A Fase 2 foi implementada sem uma execução ponta a ponta real (a prova DinD planejada para
o fechamento da fase não existe em `docs/reports/evidence/` do checkout). Ao ligar os caminhos
da Fase 3, encontramos defeitos que impediriam a instalação real de concluir:

1. `consolidate_mcp` usava `release_composition` sem `import release_composition` em
   `installation_record.py` (`NameError` garantido no primeiro gate com broker); e
   `_mcp_result_path()` chamava `installation_record.record_directory()` dentro do
   próprio módulo `installation_record.py` (`NameError` ao gravar o resultado privado).
   Ambos corrigidos (`import release_composition` e `record_directory()` direto).
2. `start_gateway` chamava `activate_gateway_argv` sem `pair=True`: subia **somente o
   gateway**, sem o sidecar broker, e depois esperava o broker no gate. Agora lê
   `has_broker_service` da receita e passa `pair` (e `force_recreate` em swap).
3. `check_broker_token` omitia `PERCIVAL_BROKER_TOKEN_GID` no contêiner one-shot e o
   `BrokerClient.token()` usava default `65532`; com `provision_broker_base` criando
   token `0640` no grupo privado dedicado (`token_gid != 65532`), a regra real do
   produto recusaria com `token-permissions`. Agora passa a variável lida **somente** do
   `environment` do gateway na receita (`gateway_token_gid`), nunca do shell do host
   (caminho core-only sem a env na receita mantém exatamente o comportamento antigo).
4. `provision_broker_base` rodava no bootstrap fora do writer lock, antes do registro e
   antes da aquisição, criando `~/.percival` com `mcp-docker/broker-token`: o
   `check_installation(register=True)` seguinte recusava a própria instalação nova
   (`state=present` sem vínculo) e uma falha de pull deixava `~/.percival` criada. Além
   disso `write_delivery` e `provision_data_ownership` rodavam **fora** do preflight
   lock, antes mesmo de `probe_cli`. Corrigido em duas camadas:
   - `distribution_compose.broker_base_paths` calcula paths e GIDs sem tocar no
     filesystem; o bootstrap só renderiza a receita para espaço temporário, valida
     Engine/receita, registra `installation.json` (com `state` ainda ausente), faz
     aquisição anônima e `probe_cli`. Falha de pull ou de probe deixa `~/.percival`
     inexistente e `deployment.lock` intocado (dois testes E2E de
     `test_install_composition.py` que estavam vermelhos desde 2.2 passaram).
   - `installation_record.prepare_manager_delivery` materializa token/policy/raízes,
     `manager-input` selado, dados dedicados e `write_delivery` **sob o preflight
     lock**, antes de subir gateway e antes de parar writers. Em schema 1 existente,
     lê e valida `mcp-migration-authorization.json` gravado pelo bootstrap contra
     `installationId`, `revision`, `compositionSha256` e `confirmation`
     `official-migrate:N:<hash>` antes de selar — recusa `reconciliation` sem parar
     writers se revisão/autorização divergir.
5. `provision_broker_base` reescrevia `broker-policy.json` (`0444`) com
   `write_bytes` na reexecução (`PermissionError` em arquivo `0444`) e divergência de
   policy não era tratada idempotentemente. Agora reutiliza arquivo existente com bytes
   idênticos e modo `0444` sem abrir para escrita e recusa bytes ou modo divergentes.
6. Script do `manager_driver` passava sempre o diretório dedicado em `data_source`
   (sobrescrevendo caminho escolhido pelo operador), não limpava containers `owned`
   antes de `probe` e não usava `data_source=None` nem `stop_owned` no broker
   reidratado — corrigido nos modos do script (ver 3.1/3.2 acima).
7. `distribution_compose.projects_source` fazia `gateway["volumes"]` direto e levantava
   `KeyError: 'volumes'` em receita sem `volumes` no gateway, derrubando o rollback com
   traceback antes de gravar `status` estruturado. Tornado defensivo para JSON e YAML
   legado. `rollback_deployment` passou a capturar `Exception` do `recovery.rollback`
   para garantir `write_status` e `outcome=reconciliation` em vez de traceback sem
   status file.

### Verificação executada até a pausa

Esta é a verificação consolidada e substitui as contagens intermediárias dos registros
da Fase 2 para fins de estado atual. Ela não substitui a prova runtime DinD pendente.

- Ambiente: Python `3.12.14` do venv `/home/bill/.venvs/percival-main`, Engine do host
  `29.10.1` (`3ff6ad9a-7b61-4001-847a-8bffd1742cc7`) apenas para leituras e contêineres
  descartáveis `--rm --pull never`; nenhum contêiner do Percival vivo (`host-percival`),
  broker ou MCPs do host/Positronic foi parado ou alterado. `deployment.lock` e
  `installation.json` reais do host (`~/.config/pblabs/percival/`) não foram alterados
  (verificado por `mtime`).
- Assets regenerados com `python3 scripts/build_install_assets.py`,
  `build_install_assets.py --check` OK, `bash -n bootstrap/install-percival.sh` OK,
  `python -m py_compile` nos scripts e testes OK, `git diff --check` OK.
- Testes novos e ampliados na IaC:
  - `tests/test_manager_driver_script.py` (executa o `_manager_script()` real com
    `nanobot.*` dublês em `sys.modules`): quiesce (journal, ownership, snapshot,
    `hydrate` antes de `deactivate`, preservação de `config.json`), migração schema 1
    exige autorização, fresh install, preservação de diretório escolhido com
    `data_source=None`, `disabled` preservado sem container residual, `ready` não
    retestado, interrupção por exceção entre commits de apps e retomada sem repetir apps
    prontos.
  - `tests/test_phase3_composition.py`: identidade da composição, hashes no lock e
    rejeição de formato inválido, mesma core com broker/MCP diferente mudando identidade,
    `lifecycle.compare_record` por composição, `preserve_compose` sem colisão nem
    sobrescrita, `classify_swap_components`, ordem de orquestração (quiesce → stop →
    backup verificado → manager), falha de backup de app impedindo migração, troca só
    de bootstrap reaproveitando runtime, gate `consolidate_mcp` exigindo export e apps
    pendentes sem contêiner.
  - `tests/test_phase3_recovery.py`: retorno explícito B→A para perfil sem sidecar
    (ordem quiesce → stop → remove sidecar → compose up `--pull never` só do gateway,
    restore de state ilegível a partir de backup legível, backup fresco do state de B
    antes de sobrescrever, `previous.lock` rotacionado para B), segunda volta A→B com
    reconciliação pelo gestor (alternância), recusa antes de parar quando vivo e backup
    ilegíveis (bytes vivos preservados), recusa por imagem broker/MCP anterior ausente
    sem pull, separação de restore por app usando o script Python real do helper
    (Notes restaurado com perda, Khan mantido com evento novo), segredo ausente recusado,
    ambiguidade preservando lock, e `probe_config_readable` sem vazar `stderr` e com
    flags de isolamento.
  - `tests/test_phase3_stage.py` (subprocesso `stage.py` gerado real, `HOME` isolado no
    processo e no subprocesso): ativação limpa de par selando arquivos `0444` em diretório
    `0555` e gravando hashes/composição/`mcpResults`; recusa sem autorização de migração
    schema 1 antes de parar writers; **SIGKILL real do processo `stage.py`** durante o
    `exec` do gestor após quiesce e backup verificados — lock anterior byte-por-byte
    idêntico, `attempt` com `composition_sha256` e `backup_path`, `mcp-preservation.json`
    e `app-data/<sid>/manifest.json` presentes, reexecução do mesmo comando retomando
    (`verdict=resumable`, `reused=yes`, `manifest.json` do backup byte-idêntico, dados do
    vault preservados, lock final com composição nova e `attempt` limpa); reexecução
    só de bootstrap sem parar writers; `--operation recover` sem `attempt` usando
    `deployment.previous.lock`.
  - Ajustes em testes existentes da IaC: fixture do socket fake de
    `test_install_composition.py` com GID de grupo suplementar (como o socket real do
    grupo `docker`, evitando o GID privado do usuário); duplo de
    `test_installation_record.py` reconhecendo o probe `load_config` e validando que
    `PERCIVAL_BROKER_TOKEN_GID` quando passado é o da receita do gateway (não o do shell);
    testes de rollback tardio simulando perda de `RepoDigest` **depois** de `docker stop`
    (mantendo a cobertura original de rollback pós-stop que falha e preservando
    artefatos) e o teste de Compose anterior ausente atualizado para a recusa mais
    segura **antes** de parar writers (`stage=preserve`, sem arquivo de stop); teste
    `test_a_resume_concludes_the_record_when_the_target_is_already_running` corrigido
    para gravar backup em `self.private()` (ele escrevia em
    `~/.config/pblabs/percival/backups` sem patch de `os.environ["HOME"]` — defeito
    pré-existente de isolamento que deixava um diretório `sha256-cdcd…` sintético no
    HOME real; os resíduos foram removidos e conferidos).
- Resultados de `pytest`:
  - Suíte completa da IaC (`python -m pytest tests/ -q -p no:cacheprovider`, executada em
    133,69 s sobre os arquivos commitados nesta pausa): **498 passed, 11 skipped,
    112 subtests passed, 1 failed**. A única falha é a pré-existente
    `test_install_assets.py::InstallModeTests::test_guided_explanation_comes_before_confirmation`
    (`textwrap` quebra o caminho `/tmp/.../home/.percival` em terminal de 40 colunas,
    reproduzida na linha de base antes destas mudanças e pertencente à Fase 4.1). Na
    linha de base medida nesta sessão havia 3 falhas e 461 aprovados; as outras duas
    (`SchemaThreeAssetTests` por GID do socket) e os dois testes E2E que falhavam por
    causa dos defeitos da Fase 2 passaram a ser aprovados.
  - Suíte focada do runtime Percival (sem alteração de código no pacote):
    `tests/mcp_docker/test_official_set.py`, `test_broker_call_lifecycle.py` e
    `test_broker_shutdown.py`: **20 passed**.
  - A diretoria real `~/.config/pblabs/percival/` do host teve o último backup sintético
    `sha256-cdcd…` removido após a correção do isolamento de teste; o `deployment.lock`,
    `installation.json` e backups reais do Bill permaneceram intactos.

### Pendências para retomar a Fase 3 (não concluídas nesta pausa)

1. **Prova runtime real em DinD 29.10.1 isolado** (próximo passo ao retomar): subir um
   `docker:29.10.1-dind` descartável sem publicar nada no Docker Hub, servir core local
   candidato (imagem do checkout com `official_set.py`/`service.py` atuais — a imagem
   local `pbeanlabs/percival:0.2.5-3b15a6f` não contém `official_set.py`) e o broker
   local (`percival-mcp-broker:plan18-local-gates`/`plan18-fase4-cancel`, ambos com
   `officialSetSha256` `3c677402…` verificado nesta sessão) via registry mirror OCI
   local isolado para obter `RepoDigests` reais, carregar as 4 imagens MCP oficiais com
   seus `RepoDigests` homologados via `docker save`/`load` (já presentes no host) e
   rodar com o grupo dedicado de token real (ou contexto/config de socket simulado só
   no host auxiliar, mantendo dentro do DinD o contrato `resolve_token_gid`). Exercitar:
   - instalação limpa (`Notes`/`Khan` `Pronto`, `AgentMail`/`Deep Research`
     `Aguardando configuração` sem contêiner e `capabilities.lock` gerado);
   - composição mudando só broker ou só um MCP/perfil com core digest idêntico;
   - troca só de bootstrap reutilizando contêineres (IDs inalterados);
   - preservação de vault/calendário, diretório customizado e desativação de um app
     (`disabled` mantido após reexecução e upgrade);
   - interrupção real entre commits do gestor e consolidação + retomada;
   - upgrade a partir de perfil público sem sidecar e retorno `--operation recover` ao
     último conjunto aceito (prova real de `load_config` falhando no config com
     `officialLifecycle` e restaurando o backup verificado) e volta A↔B;
   - casos na candidata inspirados nas provas do Plano 18 (recriação de Notes e Khan,
     backup/restore no schema 2 com intenção preservada e timeout/cancelamento do Deep
     Research sintético).

   A evidência deve ser registrada em `docs/reports/evidence/plan19-fase2/` e incluir,
   sem alegar publicação no Docker Hub: pull anônimo real das cinco imagens publicadas
   dentro do DinD; broker local servido por registry OCI local com TLS/CA própria para
   obter um `RepoDigest` real; par gateway/broker iniciado pelo Compose renderizado e
   validado; Notes/Khan `Pronto` com tools e `MCPProvider` conectado a uma chamada segura;
   AgentMail/Deep Research sem contêiner; recusa de migração schema 1 sem autorização
   preservando `config.json`; migração autorizada com backup; reexecução preservando dados
   e desativação de Notes; e prova de que a instalação viva `host-percival` e os
   contêineres parados do Plano 18 no Engine do host não foram tocados. Os validadores
   de release permanecem inalterados. Essa evidência não existe ainda no checkout.
2. **Alinhar a documentação operacional da IaC** (`docs/deployment-lock.md`,
   `docs/recovery.md`, `docs/installation-record.md`, `docs/state-backup.md`) com os
   novos campos e estados antes de marcar os checkboxes da Fase 3. Nesta pausa o commit
   registra o trabalho em andamento da Fase 3 na IaC e este plano em Percival; push
   remoto e publicação não foram solicitados nem executados.
3. Limites externos inalterados: `docker.io/pbeanlabs/percival-mcp-broker` continua
   ausente do Docker Hub (gate de publicação/release); homologação por alvo segue na
   Fase 9; a única falha de pytest conhecida é a pré-existente da Fase 4.1.

- [ ] **3.1 · Reconciliar pela composição completa.** Adotar a identidade da composição em
  seleção da geração, registro saudável, tentativa e decisões de atualização e recuperação.
  Reconhecer uma composição que muda apenas o broker ou um MCP, mesmo com o digest do core
  idêntico. Registrar também os hashes do asset e do bundle usados na operação. Uma troca
  apenas de bootstrap deve ser rastreável e reaproveitar uma geração de runtime idêntica.
  A reexecução do mesmo comando retoma uma falha parcial sem duplicar contêineres ou apagar
  dados. Uma composição já aplicada preserva digests ativos, credenciais,
  diretórios escolhidos e desativações. O `deployment.lock` identifica a composição de release;
  o gestor mantém a configuração ativa de cada MCP e gera sua projeção de capacidades.
  [Registro de deployment](../../../positronic-bean-IaC/scripts/deployment_lock.py) ·
  [Reconciliação atual](../../../positronic-bean-IaC/scripts/installation_record.py:1757)
- [ ] **3.2 · Coordenar os escritores no upgrade.** Classificar a troca por componente e por
  contrato de dados. Usar o gestor para interromper e retomar seus MCPs e a IaC para a troca do
  gateway e do broker. Se houver mudança de dados, parar os escritores envolvidos e verificar
  o backup correspondente antes da migração. Exercitar interrupção entre o commit de um app e
  a consolidação da geração. Reconciliar o journal antes de retomar. Exigir preservação do vault,
  do calendário, dos arquivos privados e de outros dados persistentes já configurados em
  cada ação aplicável. Reusar as provas de recriação de Notes e Khan,
  recuperação do AgentMail via backup no schema 2 com a intenção preservada e
  timeout e cancelamento do Deep Research como base dos casos na candidata.
  [Evidências do gestor](evidencias/plan18-fase4/README.md)
- [ ] **3.3 · Recuperar com a geração preservada.** Manter receita, composição e imagens anteriores
  para recuperação sem novo pull. Separar retorno de imagem e restauração de dados por app.
  Exercitar retorno ao último conjunto aceito, incluindo o upgrade a partir do perfil público
  anterior sem sidecar. Reconciliar o estado dos MCPs pelo gestor antes de remover o broker
  quando o destino for o perfil sem sidecar. Conferir se o schema de configuração e os dados
  continuam legíveis pelo gateway de destino, usando o backup verificado quando a restauração
  for necessária e aplicável. Tratar estado incompatível, imagem anterior ausente ou identidade
  ambígua como recusa diagnosticável com os dados preservados.
  [Recuperação atual](../../../positronic-bean-IaC/scripts/recovery.py)

## Fase 4 — Experiência guiada no terminal e primeiro acesso

### O que a sessão atual mostrou

A sessão da `v0.2.5` fornecida por Bill é uma **retomada**, identificada por `outcome=resume`
e `verdict=resumable`. O instalador confirmou a operação, encontrou os dados, configurou a senha
e iniciou o gateway. Na apresentação, `stage=state` aparece duas vezes e os eventos da reconciliação
ocupam mais espaço que a informação de que a instalação foi retomada. O bootstrap imprime a
narrativa e os eventos `percival-install:` no mesmo fluxo, e a etapa protegida e o launcher
também emitem suas próprias linhas. O cabeçalho mostra a versão de distribuição `0.2.5`, enquanto
`product_version=0.2.3` vem do contrato da imagem da sessão. Os dois números respondem a perguntas
diferentes e aparecem sem essa explicação. [Asset v0.2.5](../../../positronic-apps/releases/v0.2.5/install-percival.sh)
· [Bootstrap](../../../positronic-bean-IaC/scripts/install_bootstrap.py:407)
· [Reconciliação](../../../positronic-bean-IaC/scripts/installation_record.py:1795)

A senha muda para inglês porque o produto conduz `auth init`. A orientação de `PATH` aparece em
inglês no launcher e em português no resumo. A quebra automática de texto do resumo divide o
próprio caminho que o usuário deve copiar. A mensagem final do cliente para reconectar e usar
`/sessions` é emitida ao sair ou se desconectar da TUI instalada. A sessão fornecida mostra essa
mensagem e a volta ao shell. O trecho disponível é insuficiente para determinar como a TUI foi
encerrada ou comprovar uma falha de inicialização. [Senha](../../nanobot/cli/auth.py:54)
· [Launcher](../../../positronic-bean-IaC/scripts/installed_client.py:265)
· [Quebra de linhas](../../../positronic-bean-IaC/scripts/install_bootstrap.py:318)
· [Saída da TUI](../../tui/src/index.ts:92)

### Implementação

- [ ] **4.1 · Mostrar o que será instalado em uma confirmação.** Abrir com o nome Percival,
  operação em linguagem natural, versão da distribuição e caminhos efetivos de dados e projetos
  em linhas próprias. Acrescentar o resumo das dependências detectadas na fase 5. Nomear as
  quatro integrações e explicar que a instalação baixa o agente,
  o serviço auxiliar do Docker e as quatro imagens pelo Docker Hub. Avisar que a senha da instância
  pode ser solicitada no terminal e que credenciais dos serviços externos serão configuradas
  depois, pela WebUI. Manter uma única confirmação guiada, com Enter para cancelar, sem prompts
  por MCP. Mostrar **Retomando instalação** só após confirmar a reconciliação. Usar a identidade
  da composição e as versões internas para diagnóstico. [Confirmação atual](../../../positronic-bean-IaC/scripts/install_bootstrap.py:454)
- [ ] **4.2 · Dar ritmo e hierarquia à saída.** Usar um cabeçalho, espaço entre blocos e quatro
  etapas com nome e resultado visível. A ordem de leitura é **Preparar dependências e verificar o pacote**,
  **Obter imagens do Docker Hub**, **Preparar dados e acesso** e **Iniciar e verificar o Percival**.
  Mostrar uma linha por imagem, com nome e resultado do download ou do reaproveitamento verificado.
  Durante operações longas, indicar o item em andamento e o tempo decorrido ou a contagem de
  imagens verificadas. Usar animação discreta apenas em terminal compatível e pausá-la durante
  a leitura da senha. Manter linhas estáticas e marcadores textuais em `TERM=dumb`, sem cor em
  `NO_COLOR` e apresentação legível em terminal estreito, sem depender de Unicode. Marcar etapas
  concluídas a partir do resultado real, inclusive quando uma etapa foi retomada. Reusar o
  bootstrap Python dos dois assets e a biblioteca padrão para as etapas após selecionar o
  interpretador. A apresentação anterior ao Python fica nos pontos de entrada da fase 5,
  com idioma, confirmação e formato compartilhados. [Bootstrap compartilhado](../../../positronic-bean-IaC/docs/install-entry-assets.md)
  · [Aquisição por digest](../../../positronic-bean-IaC/scripts/distribution_compose.py:587)
- [ ] **4.3 · Apresentar retomadas e falhas pelo que o usuário pode fazer.** Alimentar a saída
  guiada com eventos tipados da aquisição, da etapa protegida e do launcher. Resumir a decisão da
  reconciliação uma vez, com o ponto de retomada e os dados preservados quando comprovados. Em
  falha, informar a etapa, o componente afetado, o que chegou a ser ativado e a ação aplicável.
  Quando a retomada for segura, mostrar o comando do asset de entrada, com argumentos públicos
  reusáveis e escapados para o shell. Expor os detalhes por uma opção explícita de diagnóstico
  e reusar o log privado onde já existir. Aplicar redação em ambas as saídas. Conservar o contrato
  de campos, canais e códigos de saída de `--non-interactive` e `--inspect`, testar consumidores
  de saída estruturada e manter a inspeção somente leitura. Publicar os resultados dos MCPs pela extensão compatível
  definida na fase 2, com cobertura dos consumidores atuais. [Resultados atuais](../../../positronic-bean-IaC/scripts/install_bootstrap.py:411)
  · [Log privado](../../../positronic-bean-IaC/scripts/deployment_lock.py:675)
- [ ] **4.4 · Manter a senha e o primeiro acesso no mesmo idioma.** Propagar o idioma selecionado
  pelo instalador à apresentação de `auth init` e do cliente instalado, cobrindo português,
  inglês e espanhol. Explicar no momento do prompt que é a senha usada no navegador e no terminal
  e que a digitação fica oculta. Manter a leitura no componente de autenticação com TTY, sem
  transferir a senha ao bootstrap. Se o verificador estiver utilizável, informar que a senha existente
  foi mantida e seguir sem pedi-la nessa etapa. Se faltar TTY ou a credencial estiver inutilizável,
  apresentar a ação correspondente à condição. Na abertura da TUI, distinguir erro de login, conexão
  indisponível, falha de inicialização e saída normal. Mencionar `/sessions` como orientação para
  retomar uma conversa ao reabrir a TUI. [Etapa de credencial](../../../positronic-bean-IaC/scripts/credential.py)
  · [Login da TUI](../../tui/src/client/instance-login.ts:54)
- [ ] **4.5 · Encerrar com um resumo acionável.** Exibir o estado do Percival e uma linha por MCP,
  a partir do resultado do gestor na fase 2. Informar que os serviços pendentes podem ser configurados
  no gerenciador da WebUI mesmo antes de escolher um provedor de modelo. Apresentar o comando de
  terminal e o endereço do navegador em linhas copiáveis. Oferecer `percival` quando o `PATH`
  resolver o launcher desta instalação, e o caminho integral escapado quando estiver fora do `PATH`
  ou houver outro executável com o mesmo nome. Dar a orientação de `PATH` uma vez, sem editar
  o perfil do shell. Em Linux x86-64, verificar o cliente e o launcher da distribuição.
  Em macOS e Windows, mostrar somente o acesso pela WebUI enquanto não houver cliente publicado
  para o alvo. Se um launcher previsto falhar, apontar o acesso pela WebUI e como retomar a
  instalação do cliente. Explicar que o endereço abre na máquina que executa o serviço
  e orientar túnel SSH quando o navegador estiver em outra máquina. Vincular o próximo passo ao
  [Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md#fase-1--estado-e-configuração-na-webui).

Rodapé de uma instalação limpa em Linux com o launcher fora do `PATH`.

```text
[OK] Percival em execução

Integrações incluídas
  Notes            Pronto
  Khan Calendar    Pronto
  AgentMail        Aguardando configuração
  Deep Research    Aguardando configuração

Abrir no navegador da máquina onde o Percival foi instalado
  http://127.0.0.1:8765
  Para configurar as integrações pendentes, abra a área MCP na WebUI.

Abrir no terminal
  "$HOME/.local/bin/percival"
  Para usar só percival, adicione "$HOME/.local/bin" ao PATH do seu shell.
```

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

A rodada de cada alvo usa o roteiro de captura, fixtures de runtime e casos de
recusa preparados no [item 5.3 do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#preparação-da-rodada-do-item-53).
Linux x86-64 abre a rodada. As sessões bloqueadas por ambiente ou backend
seguem pendentes na ficha do respectivo alvo. Usar a mesma sessão para o
runtime gerenciado do Plano 18, o instalador e o aceite integrado do Plano 20.

- [ ] Gerar os instaladores pelos scripts da IaC. Validar o manifesto do bundle, `--inspect`,
  a receita e a identidade das seis imagens. Exercitar bundle alterado, falha de pull parcial,
  Engine incompatível e ausência de broker válido. Confirmar que a instalação pode ser retomada
  e que o estado anterior permanece utilizável quando a falha ocorre antes da ativação.
  Para o parecer da candidata, vincular os checks do Percival, da IaC e das imagens aos SHAs,
  digests e hashes efetivamente testados. Registrar o alcance da verificação de procedência na
  candidata. O workflow de `positronic-apps` gera a atestação oficial na tag autorizada.
  [Workflow de atestação](../../../positronic-apps/.github/workflows/attest-bundle.yml)
- [ ] **Percurso de host limpo por alvo.** Na mesma rodada por alvo, registrar o hash
  do asset daquela plataforma e o hash do bundle da candidata usados desde o download até o
  primeiro acesso. Identificar as duas gerações usadas na atualização e recuperação. Começar fora dos
  checkouts, com conta comum, sem Docker Desktop ou Engine preparado e com Python e `gh`
  ausentes ou incompatíveis segundo as condições da plataforma. Exercitar a ação nativa e a
  retomada se houver troca de sessão ou reinício. Confirmar que uma reexecução reaproveita as
  dependências sem reinstalá-las. Registrar a fronteira entre a preparação nativa do Docker
  e a primeira operação de pull do Percival para comprovar que o bundle já estava verificado.
  Para macOS e Windows, exigir Docker Desktop local do perfil
  ensaiado. Usar fixtures de CI para recusas e caminhos que elas conseguem reproduzir, mantendo
  o aceite de Desktop ligado à sessão real do host.
  [Matriz de referência da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#matriz-de-qualificação-e-acesso)
- [ ] **Percurso de uso na mesma candidata.** Verificar a procedência antes do preparo do Docker,
  conferir os seis pins e iniciar gateway e broker. Na rodada pré-publicação, usar os artefatos
  da candidata verificados por identidade e registrar quais já permitem pull anônimo. Fazer login,
  usar a WebUI sem provedor de modelo e abrir o launcher quando a candidata fornecer cliente
  para o alvo. Confirmar Notes e Khan prontos, AgentMail e Deep Research pendentes sem credenciais
  e a skill disponível.
  Usar as fixtures dos Planos 18 e 20 para verificar configuração, chamadas seguras, desativação
  e reativação. No Desktop, confirmar o mapeamento canônico dos binds e o acesso efetivo aos
  dados e aos arquivos de segredo antes de considerar o perfil apto. Reusar a leitura real
  do AgentMail nas condições da ficha e registrar validação complementar se o perfil
  integrado mudar essas condições. A prova do Deep Research usa serviços sintéticos.
  Reiniciar o daemon ou Desktop, reexecutar o instalador e provar
  persistência e a desativação mantida após reexecução/upgrade. Exercitar atualização e
  recuperação na mesma rodada, com a última geração compatível disponível para o alvo.
  Cobrir também uma alteração isolada de digest MCP para demonstrar a identidade da
  composição. Reusar essa prova em outros alvos quando ela independer do host e as
  revisões e o contrato forem os mesmos. No primeiro suporte sem
  release anterior daquele perfil, usar duas gerações compatíveis identificadas para o ensaio
  de troca e recuperação. [Runtime do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-5--qualificar-o-runtime-em-docker-desktop)
  · [Aceite do Plano 20](20-2026-12-28-percival-skill-configuracao-mcps.md#fase-3--aceite-pelo-fluxo-real-do-cliente)
- [ ] Após a aprovação B13 da candidata exata e a publicação autorizada por Bill, verificar os
  assets públicos, a atestação oficial e o pull anônimo dos digests publicados. Exercitar
  o comando público e reusar a prova da sessão quando a
  identidade dos bytes e do perfil estiver preservada. Registrar na ficha canônica da IaC os
  resultados por sistema, versão do SO, shell, arquitetura, dependências, Engine, Compose,
  versão e backend do Desktop, digests, transcrição redigida e limites observados. Compartilhar
  a evidência com os Planos 18 e 20. Atualizar README, instruções geradas e tarefa recorrente
  conforme o estado de cada alvo. [Governança B13](../percival-governance.md#b13-release-authority)
  · [Ficha da IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#aceite-e-registro-por-release)
