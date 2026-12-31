# Percival 19 — Instalar o agente e os MCPs em um único fluxo

**Data** 2026-12-28 · **Revisão** 2026-12-31 · **Estado** fase 1 concluída no código e na aquisição local; instalação completa bloqueada pela publicação do broker; demais fases planejadas · **Alvos** Linux x86-64 primeiro, macOS Apple Silicon e Windows 11 x64 com Docker Desktop

O comando oficial instala o agente, o broker, Notes, Khan Calendar, AgentMail e Deep Research.
A mesma operação baixa e verifica as seis imagens no Docker Hub e provisiona as integrações
no Percival. O cliente pode começar sem credenciais de terceiros. Numa instalação nova,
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

## Evidência herdada e limites do host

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
- **Candidata e gates.** O release local `v0.2.5` contém a composição
  de gateway e CLI. Gerar a candidata de seis imagens, com o core do
  Plano 20 e o broker vinculados à mesma ficha. A última revalidação do
  Plano 18 registrou tipagem, Ruff e testes focados aprovados. Os testes da
  CLI passaram em cópia descartável com saída WebUI gravável. A suíte
  ampla continua aberta com oito falhas reproduzidas na base. SBOM e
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

- [ ] **2.1 · Renderizar o Compose.** Incluir gateway e broker com referências imutáveis, socket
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
- [ ] **2.2 · Integrar a operação do gestor.** Entregar a composição verificada em entrada somente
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
- [ ] **2.3 · Consolidar a geração e informar o estado.** Exigir gateway e broker operacionais,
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

## Fase 3 — Reexecução, atualização e recuperação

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
