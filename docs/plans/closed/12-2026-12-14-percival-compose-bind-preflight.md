# Percival 12 — Corrigir a validação dos bind mounts no instalador

**Data** 2026-12-14 · **Estado** fechado em 2026-12-26. A correção das Fases 1 a 3 está no código atual da IaC. A publicação da candidata 0.2.3 está na ficha da IaC, não como pendência deste plano. Este fechamento não qualifica o instalador da `v0.2.4` nem o commit local `e8cb46d`. macOS, Windows e a dispensa de `CVE-2026-60002` não foram declarados. **Arquivado em 2026-12-26.**

O instalador deve aceitar o pacote `docker-compose-v2` do Ubuntu 24.04
x86-64 na combinação qualificada com Docker Engine Linux 28.0.0 ou
superior. O preflight deve aceitar a omissão observada de um booleano no
JSON normalizado quando a receita declara a proteção e os binds conferem.
A qualificação precisa provar que o Compose recusa a montagem se a origem
estiver ausente e deixa o caminho intacto. A instalação e a retomada devem
funcionar com essa combinação. [Sintaxe longa de volumes no Compose](https://docs.docker.com/reference/compose-file/container-spec/#volumes)

## Incidente e evidência disponível

| Evidência | Resultado |
| --- | --- |
| Artefato afetado | `install-percival.sh` da tag `v0.2.2` em `p-bean-labs/positronic-apps`, SHA-256 `c85c6c8679a5d1dd9635ee745c1ac1c0abb9e445e714ae67ab9e6a558b4e208b`. O hash confere com a cópia local. |
| Tentativa de instalação | Após corrigir o `gh` e o acesso ao Docker, o instalador gravou `installation.json` e encerrou com `result=refused state=refused` e `diagnosis stage=compose`. O erro foi emitido para os dois binds de cada serviço, `nanobot-gateway` e `nanobot-cli`. |
| Reprodução no Ubuntu 24.04 | Com `docker-compose-v2` `2.40.3+ds1-0ubuntu1~24.04.1`, uma receita mínima com `bind.create_host_path: false` produziu `"bind": {}` em `docker compose config --format json`. A reprodução só renderizou a receita. |
| Comparação local | O Compose v5.8.1 manteve `"create_host_path": false` no JSON do mesmo exemplo. A comparação cobre somente a renderização. |
| Evidência anterior | A ficha da `v0.2.2` registra instalação e retomada em Engine descartável 29.10.1. O ensaio ponta a ponta com o plugin do Ubuntu 24.04 está registrado na Fase 3. [Ficha da release](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v022--2026-12-14) |

Antes da correção, o renderer da IaC já escrevia o booleano explícito.
`validate_rendered()` executava `config --quiet` e `config --format json`.
`_assess_bind()` exigia o booleano também no JSON normalizado, e essa
exigência dependia da serialização do plugin. A checagem precisava comprovar
a declaração de cada bind na receita entregue ao Compose. O smoke do produto
usa uma receita própria de um bind e demonstra a ausência da origem de estado
no gateway; não é a receita de distribuição de dois binds. Na conferência de
2026-12-26 a função é `_assess_mounts()`: a fonte ainda exige `false`, e a
saída normalizada aceita a omissão isolada.
[Declaração](../../../../positronic-bean-IaC/scripts/distribution_compose.py#L217) ·
[Validador](../../../../positronic-bean-IaC/scripts/distribution_compose.py#L533) ·
[Smoke de instalação](../../../scripts/percival-install-smoke.py#L344)

O outro ponto era a ordem das operações. `run_protected()` chamava
`guard_installation()` antes de `distribution_compose.prepare()`.
`installation_record.evaluate()` já decidia a identidade em leitura.
`installation_record.persist()` cria o registro da instalação nova ou adotada.
A correção reaproveitou essas operações para gravar depois da validação.
`prepare()` também rodava antes de `--operation recover`, embora a
recuperação ative a receita preservada. Na conferência de 2026-12-26 a
leitura e a gravação estão em `check_installation()`, e `recover` não chama
`prepare()`. [Bootstrap](../../../../positronic-bean-IaC/scripts/install_bootstrap.py#L729) ·
[Registro](../../../../positronic-bean-IaC/scripts/installation_record.py#L178)

## Responsabilidades e escopo

| Repositório | Entrega |
| --- | --- |
| `positronic-bean-IaC` | Corrigir a validação compartilhada, a ordem do preflight e os testes. Gerar as entradas Bash e PowerShell a partir dessa fonte e ensaiar a receita de distribuição. |
| `percival` | Fornecer o padrão do smoke de origem ausente e atualizar o README conforme a combinação qualificada. |
| `positronic-apps` | Preparar os artefatos da nova versão em commit local. Publicar após a qualificação e a decisão de Bill para a candidata exata. |

O fluxo de distribuição segue o [Plano 10](10-2026-12-11-percival-user-machine-install.md).
O contrato dos binds de estado e projetos vem do
[Plano 11](11-2026-12-13-percival-broker-token-install.md#fase-4--preparar-montar-e-preservar-work-na-instalação)
e do [contrato de runtime](../../agent-runtime-contract.md#2-config-filesystem-and-credentials).
A qualificação usa um Docker descartável e dados sintéticos. Operações na VPS
real, cutover, publicação e alterações de produção exigem a decisão própria de
Bill conforme o [Stage-2 §8.1](01-2026-10-27-stage-2-remediation-plan.md#81-regras-de-execução-e-fronteiras).

As bases consultadas em 2026-12-14 foram Percival `3e29cfb4`, IaC
`c9bc995c` e `positronic-apps` `58de9f9`. A `v0.2.2` publicada foi gerada
da IaC `0a329ecb`. Usar seus assets para reproduzir o incidente e registrar
os SHAs exatos da candidata quando ela for produzida.

## Fase 1 — Validar a declaração e a configuração efetiva

- [x] **1.1 · Validar a fonte que o Compose recebe.** Representar a receita
  gerada de forma estruturada e usar uma única fonte de verdade para conferir e
  materializar os binds do gateway e do perfil CLI. Uma opção é serializar
  essa estrutura como JSON usando a biblioteca padrão do Python e verificar
  seu uso pelo Compose alvo e pelos consumidores da receita persistida. Se a
  saída continuar em YAML, vincular a validação estrutural aos bytes que o
  instalador autônomo entrega ao Compose. Preservar a instalação com Python
  padrão em Bash e PowerShell. Validar pelos campos de cada montagem.
- [x] **1.2 · Exigir o booleano no bind correspondente.** Para cada serviço,
  conferir exatamente duas montagens, um bind de estado em
  `/home/nanobot/.percival` e um de projetos em `/home/nanobot/Work`.
  Exigir origem absoluta esperada, destino correto, montagem de leitura e
  escrita, sintaxe longa e `bind.create_host_path` booleano com valor `false`.
  Recusar campo
  ausente na fonte, valor textual, `true`, destino duplicado e bind divergente.
  Manter a proteção contra montagem do socket do Docker.
- [x] **1.3 · Admitir a omissão no JSON apenas com a declaração comprovada.**
  Continuar executando `config --quiet` e `config --format json` com os
  mesmos `--file`, `--project-name`, `--project-directory`, `--env-file`,
  endpoint fixado e isolamento de ambiente usados nas operações do Compose.
  Incluir o perfil `cli` na validação para conferir os dois serviços. A
  ativação do gateway continua direcionada ao serviço `nanobot-gateway`.
  Associar cada montagem pelo serviço e destino e conferir tipo, origem,
  destino e modo no resultado normalizado. Aceitar `false` explícito e, quando
  a fonte já tiver sido validada, a ausência isolada de `create_host_path`
  dentro de um objeto `bind` válido, incluindo `"bind": {}`. Recusar `true`,
  valor inválido, estrutura inválida ou outra divergência. Usar um
  diagnóstico por bind, identificando serviço, destino e origem da falha
  na receita ou na saída do Compose. Preservar o código de saída 2 e os
  campos `result=refused state=refused` e `diagnosis stage=compose`.
- [x] **1.4 · Manter as proteções de ativação e recuperação.** Trabalhar sobre
  os mesmos bytes validados e passados à ativação. Auditar consumidores do
  Compose persistido e gerações anteriores antes de mudar sua representação,
  incluindo a leitura da origem de `Work` em `projects_source()`. Preservar
  digest, plataforma, UID:GID, perfil CLI, portas em loopback, limites,
  isolamento do ambiente e política de pull/build. Provar recuperação com
  as receitas legadas já suportadas, com um ou dois binds, se a leitura das
  gerações mudar. Usar os bytes da geração anterior durante rollback e
  `recover`, com a validação própria de identidade e saúde. Remover do
  caminho de `recover` a dependência da renderização de uma nova candidata,
  preservando a verificação do bundle, do Engine e da exclusão de escritor.

**Evidência da Fase 1.** Implementada na IaC em
`2ed96eb6ccf5fb59ef2e7eb972f5a5b96d574cf8`. O instalador valida e conserva
a receita JSON produzida pela biblioteca padrão do Python em `compose.yml`.
As fixtures exercitam a recuperação da geração preservada, incluindo YAML
legado com um ou dois binds e rollback da geração em JSON.

O binário amd64 de `docker-compose-v2` `2.40.3+ds1-0ubuntu1~24.04.1`
foi extraído do pacote oficial de `noble-updates/universe` com SHA-256
`192f3df16d0c832e1cbf2362889da56522267835cfb19541241b3dd0ed964039`,
conferido no índice do Ubuntu. No host Omarchy, os comandos
`config --quiet` e `config --format json` validaram os quatro binds com
`"bind": {}`. O Compose v5.8.1 conservou o campo explícito. Ambos aceitaram
os caminhos de teste POSIX e Windows com espaços.
[Pacote do Ubuntu](https://packages.ubuntu.com/en/noble-updates/docker-compose-v2)

A suíte da IaC rodou 355 testes, com 10 ignorados e zero falhas.
`build_install_assets.py --check`, `bash -n` e `git diff --check` passaram.
O PowerShell não estava disponível. A confirmação da proteção dos binds
em execução e a instalação no Ubuntu descartável seguem na Fase 3.

## Fase 2 — Validar antes de registrar ou alterar a instalação

- [x] **2.1 · Adiar a gravação.** Para instalação guiada, instalação
  `--non-interactive` e atualização, resolver uma vez o Engine, o projeto,
  o UID:GID e os caminhos de estado e `Work`. Usar esses valores tanto na
  renderização quanto na operação protegida. Avaliar o registro existente
  em leitura. Validar o Compose em diretório temporário e verificar a
  compatibilidade do Engine fixado antes de gravar `installation.json`.
  Reconfirmar a identidade do Engine e a decisão de registro na fronteira
  de gravação. Preservar a criação exclusiva do registro antes do claim
  durável do daemon e manter a exclusão de escritor nas etapas que alteram
  o deployment. Uma recusa em `stage=compose` durante esse preflight deve
  ocorrer antes de gravar `installation.json`, `deployment.lock`, tentativa
  ou geração, puxar imagens, inicializar estado, criar `Work`, reservar o
  daemon ou parar o gateway. O diagnóstico pode acrescentar uma linha ao
  log operacional de uma instalação existente.
- [x] **2.2 · Preservar a retomada.** Reexecutar com o mesmo ID, Engine,
  projeto, UID:GID e perfil do host para retomar uma tentativa que já gravou
  o registro, inclusive a falha de preflight da `v0.2.2`. O registro
  existente vincula o caminho de estado. A origem de `Work` vem do perfil
  e continua sujeita à validação própria. Usar a operação original para
  uma tentativa interrompida no preflight. A identidade divergente continua
  exigindo reconciliação. Exercitar a criação concorrente por identidades
  iguais e divergentes, preservando o registro vencedor e um único escritor
  por vez. Manter `--inspect` somente leitura e o contrato atual do modo
  legado de execução do payload.

**Evidência da Fase 2.** Implementada na IaC em
`9bcf55402c42b420e29c07d3c59965374684fe64`. O instalador avalia a
identidade em leitura, valida a receita e a compatibilidade do Engine
e reconfirma o Engine e a decisão de registro antes da publicação.
O registro completo é publicado em operação exclusiva, por hard link no
POSIX e por renomeação sem sobrescrita no Windows. O claim e a exclusão
de escritor continuam no preflight protegido. As entradas Bash e
PowerShell foram regeneradas.

Os testes cobrem a recusa antes de criar o registro em instalação guiada,
instalação não interativa e atualização, a troca de Engine ou de registro
durante o preflight, a retomada com um registro pré-existente sem claim,
a corrida de registros iguais e divergentes e a exclusão do escritor.
`python -m unittest discover -s tests` registrou 356 testes, 10 ignorados
e zero falhas no checkout da IaC, com cobertura de `--inspect` e do
payload legado. Passaram
`python scripts/build_install_assets.py --check`, `bash -n`, os checks
Ruff `E4,E7,E9,F` e `git diff --check`. A Fase 3 registra a execução
em PowerShell e a qualificação ponta a ponta no Ubuntu.

## Fase 3 — Impedir a regressão

| Caso | Resultado exigido | Onde exercitar |
| --- | --- | --- |
| Fonte válida, JSON com `false` ou `"bind": {}` | As duas formas passam pelo validador com os mesmos binds e as demais proteções. | Fixture do validador com JSON reduzido da reprodução real. |
| Declaração inválida ou ausente na fonte, JSON contraditório ou bind divergente | Recusa se uma das etapas falhar. Diagnóstico aponta serviço, destino e etapa. | Fixture do validador com mutação de um bind a partir da receita normal. |
| Compose ou Engine recusado em instalação nova ou atualização | A nova instalação mantém ausentes o registro, os caminhos de estado e `Work` e as reservas. A atualização preserva os registros, os dados e o gateway anteriores. Nenhuma das operações chama o pull. | Fluxo do instalador com os dublês existentes. |
| Tentativa `v0.2.2` recusada no preflight após gravar o registro | A identidade original retoma com o instalador corrigido e alcança `result=activated state=healthy`, com o registro original preservado. Identidade divergente conserva o registro e recusa a operação. | Fixtures do registro. Reproduzir com o asset `v0.2.2` e retomar com o candidato no mesmo perfil descartável. |
| Recuperação de instalação anterior | `recover` usa a geração preservada e comprova sua saúde, inclusive quando o Compose atual omite o campo no JSON. Se a representação mudar, verificar também rollback e a leitura da origem de `Work` nas gerações afetadas. | Fluxo do instalador e fixtures de recuperação. |
| Origem de bind ausente no Docker real | Cada serviço falha pela origem ausente e o caminho continua ausente no host do daemon. Um controle com as duas origens presentes confirma que imagem, Engine e receita estão operacionais. | Ubuntu 24.04 x86-64 descartável com o plugin da distribuição. |
| Instalação integral com plugin da distribuição | Verifica atestado, puxa por digest, ativa, aceita login e preserva marcadores sintéticos no estado e em `Work` após reinício. A reexecução mantém a identidade e os dados. | Ubuntu 24.04 x86-64 descartável. Usar o bundle assinado disponível no ensaio pré-publicação e confirmar os assets da nova release na homologação. |

- [x] **3.1 · Automatizar as regressões.** Ampliar
  [`test_distribution_compose.py`](../../../../positronic-bean-IaC/tests/test_distribution_compose.py),
  [`test_install_assets.py`](../../../../positronic-bean-IaC/tests/test_install_assets.py) e
  [`test_installation_record.py`](../../../../positronic-bean-IaC/tests/test_installation_record.py)
  conforme a responsabilidade de cada teste. Usar também
  [`test_recovery.py`](../../../../positronic-bean-IaC/tests/test_recovery.py)
  se a leitura das gerações mudar. Exercitar a ordem real do preflight nos
  testes de recusa com dublês de Docker e `gh`, mantendo a validação do
  Compose em execução. Conferir os dois entrypoints gerados com
  [`build_install_assets.py --check`](../../../../positronic-bean-IaC/scripts/build_install_assets.py)
  e rodar as fixtures com Bash e PowerShell onde o interpretador estiver
  disponível. Registrar separadamente a execução de cada entrada e as
  verificações de geração.
- [x] **3.2 · Provar o comportamento com o plugin real.** Reaproveitar
  [o smoke de origem ausente](../../../scripts/percival-install-smoke.py#L344)
  como padrão para exercitar a receita da IaC. Em ambiente descartável, usar
  `compose up` para o gateway e `compose run` para o CLI, com a imagem já
  disponível e os argumentos do instalador. Invocar o Compose diretamente
  para isolar o comportamento do bind da etapa do instalador que prepara as
  origens. Para cada serviço, testar a falta de cada origem com a outra
  presente e depois provar o controle com ambas presentes. Identificar a
  falha pela origem ausente e verificar a inexistência do caminho no
  filesystem visto pelo daemon. Se a execução criar a origem ou aceitar a
  montagem, bloquear a qualificação da combinação. Registrar as versões
  completas do Engine e do plugin, a versão e origem do pacote efetivamente
  executado, os hashes dos assets, o digest da imagem e os resultados
  sanitizados. Usar a fixture para o JSON com `false` explícito. Repetir o
  ensaio integral com outro plugin somente se houver diferença material.
- [x] **3.3 · Ensaiar os assets antes da publicação.** Exercitar os scripts
  candidatos fora do checkout. Para testar a verificação com `gh` real e o
  percurso integral antes de existir a nova tag, usar via `--bundle-file`
  o bundle `v0.2.2` publicado com seu sidecar e `--version 0.2.2`.
  Registrar quais bytes cada ensaio cobre. A qualificação de Docker Desktop
  continua dependente de execução em macOS e Windows.

**Evidência da Fase 3.** Fixtures registradas na IaC em
`1440e211e7f557fb6eb54fa67154debc2556bb4f`. O ambiente foi uma VM QEMU descartável com
Ubuntu 24.04.5 LTS x86-64. A imagem cloud de origem teve SHA-256
`ce8aacfc51dca2628edf87901336f21d0443bb9961d8523e727f33d76c2c77e2`.
A VM usou o socket local `unix:///var/run/docker.sock` e perfil de
usuário descartável. O Engine e o cliente vieram do pacote Ubuntu
`docker.io 29.1.3-0ubuntu3~24.04.2` (API 1.52, Go 1.24.4,
`linux/amd64`, backend `overlayfs`, containerd 2.2.1).
O pacote executado foi `docker-compose-v2 2.40.3+ds1-0ubuntu1~24.04.1`,
de `noble-updates/universe` do arquivo Ubuntu. O SHA-256 do pacote é
`192f3df16d0c832e1cbf2362889da56522267835cfb19541241b3dd0ed964039`
e o do binário instalado em `/usr/libexec/docker/cli-plugins/docker-compose` é
`d87a11e944c990dc9f2186115b1136c1cbffffc870845caff0cbdcce0780f41d`.
[Imagem cloud Ubuntu](https://cloud-images.ubuntu.com/releases/noble/release/) ·
[Pacote Compose no Ubuntu](https://packages.ubuntu.com/noble-updates/docker-compose-v2)

| Artefato | SHA-256 |
| --- | --- |
| Bash publicado, `v0.2.2` | `c85c6c8679a5d1dd9635ee745c1ac1c0abb9e445e714ae67ab9e6a558b4e208b` |
| Bundle publicado, `v0.2.2` | `c543996b97267220a3a91568f40e4162a81d7030d7e2ab51aad95637d48cee04` |
| Sidecar publicado, `v0.2.2` | `adcb888c2c6d24644813c8c1bc0f3b0e9cca3a235ae3f62f3a351f603b1e3103` |
| Bash candidato da IaC `9bcf554` | `49e55c9b7dc9ea351f0abae271f77cdac372288810898f5ac187c20211314bfb` |
| PowerShell candidato da IaC `9bcf554` | `4bf97973eb0da96582785cc9816f142e2341dcce0c002aaba2e0ac6520ed3ebe` |

O bundle atestado aponta para
`docker.io/pbeanlabs/percival:0.2.2-4fd3fbf@sha256:0cf3c326969e4981d5daffcf8faf6eddf7fe44f87927620212030d5f4e21f6d3`.
A execução usou `--bundle-file`, `--version 0.2.2`, o sidecar publicado
e `gh 2.106.0` com perfil vazio para verificar o atestado. O Bash
publicado retornou 2 em `stage=compose` com quatro diagnósticos de bind
após gravar o registro. Estado, `Work` e reservas permaneciam ausentes.
A tentativa com outro ID no candidato retornou 11 na reconciliação. O
Bash candidato retomou com o ID original, puxou a imagem anônima por
digest no Engine inicialmente vazio e chegou a
`result=activated state=healthy`. O registro permaneceu idêntico byte
a byte. Depois do reinício do gateway, o login e o bootstrap WebSocket
responderam HTTP 200. Os marcadores sintéticos de estado e `Work`
foram lidos no host e dentro do gateway. A reexecução não interativa
voltou a `healthy` e preservou o registro e os dados. O asset candidato
PowerShell 7.7.1 no Ubuntu passou por `--inspect` e retomou com
`--non-interactive` usando o mesmo bundle e `gh` real. O resultado foi
`activated/healthy` com o registro e os dois marcadores preservados.
A validação em Docker Desktop depende de macOS e Windows. A homologação
dos assets da próxima release pertence à Fase 4.

A prova direta usou a receita gerada pela IaC e a imagem já disponível
no daemon. `config --quiet` e `config --format json` passaram. Os
quatro mounts no JSON tinham `"bind": {}` em todos os cenários. O
subcomando `up --detach --no-build --pull never nanobot-gateway`
e o subcomando `run --rm --pull never nanobot-cli`, com o perfil
`cli`, receberam o endpoint, os arquivos e a pasta de projeto
explícitos do instalador.

| Serviço | Estado ausente, `Work` presente | `Work` ausente, estado presente | Duas origens presentes |
| --- | --- | --- | --- |
| Gateway | Código 1, origem de estado permaneceu ausente | Código 1, origem de `Work` permaneceu ausente | Código 0, `/health` respondeu `ready` |
| CLI | Código 1, origem de estado permaneceu ausente | Código 1, origem de `Work` permaneceu ausente | Código 0, `status` confirmou o caminho da configuração |

Em cada recusa o daemon emitiu `bind source path does not exist` com o
caminho esperado. A ausência foi verificada no filesystem da VM
imediatamente após o erro e antes de encerrar o projeto do teste.

A suíte no checkout da IaC passou com 360 testes, sem falhas ou saltos.
`python -m unittest discover -v -s tests -p test_install_assets.py`
passou com 56 testes. Os casos de recusa rodaram separadamente pela
fonte Python, pelo asset Bash e pelo asset PowerShell 7.7.1 em Linux.
As fixtures exercitam diagnóstico de bind inválido, recusa do Engine
após validar o Compose, ausência de pull e de reserva, retomada de
registro antigo, recuperação de receita legada e recuperação e rollback
de receita atual com ambos os binds. Passaram também
`python scripts/build_install_assets.py --check`, `bash -n`,
Ruff `E4,E7,E9,F` nos testes tocados e `git diff --cached --check`.

## Fase 4 — Preparar e homologar a distribuição

- [x] **4.1 · Definir e empacotar a nova candidata.** Classificar o delta
  do instalador e conferir o contrato de estado da imagem escolhida.
  O empacotador e o verificador exigem uma tag OCI igual à versão do bundle
  ou com o prefixo `<versão>-`. Uma nova versão de distribuição precisa de
  uma referência compatível com essa regra. Se for considerado reutilizar
  o mesmo digest sob outra tag, validar a versão reportada pelo produto e
  provar a atualização a partir da `v0.2.2`, incluindo recuperação se houver
  mudança de receita ou referência. Hoje `swap` depende de mudança do
  digest e `preserve_compose()` pode substituir a receita no mesmo caminho
  antes de gravar o novo `deployment.lock`. Provar que uma falha nesse
  intervalo preserva uma geração utilizável pelo lock anterior, ou usar
  uma candidata com novo digest e qualificar a troca pelo Plano 10.
  Verificar a integridade e a coerência do bundle novo antes da publicação.
  Registrar a decisão, o SHA limpo da IaC, o SHA do produto, a referência
  por digest e os hashes dos assets e do bundle. Preservar a tag e os
  assets publicados de `v0.2.2`.
  [Validação OCI](../../../../positronic-bean-IaC/scripts/bundle.py#L1064) ·
  [Geração de Compose](../../../../positronic-bean-IaC/scripts/deployment_lock.py#L461) ·
  [Decisão de troca](../../../../positronic-bean-IaC/scripts/installation_record.py#L1643)
- [x] **4.2 · Homologar a publicação autorizada.** Submeter a candidata
  exata à decisão B13 de Bill. O workflow vigente atesta o bundle e
  publica a release quando recebe a tag. Após a publicação, conferir
  URLs, hashes, identidade do atestado e pull anônimo aplicável, e
  comprovar o percurso do instalador com o bundle publicado no ambiente
  qualificado. Reusar evidências por hash, digest e ambiente quando o
  contrato exercitado for o mesmo. [Promoção no Plano 10](10-2026-12-11-percival-user-machine-install.md#promoção) ·
  [Workflow](../../../../positronic-apps/.github/workflows/attest-bundle.yml)
- [x] **4.3 · Corrigir os requisitos no README.** Documentar a combinação
  qualificada e os pré-requisitos observados de Docker e `gh attestation verify`,
  incluindo os argumentos usados pelo verificador. Fazer as instruções
  públicas apontarem para a nova release após a homologação. Se o contorno
  de instalar outro plugin for documentado para a `v0.2.2`, indicar a
  evidência disponível para aquela versão. Descrever a retomada pelo mesmo
  ID no preflight e distinguir validação da receita, recusa do Engine e
  falha de montagem na ativação.

O fechamento técnico local exige a matriz aplicável executada, incluindo a
instalação em Ubuntu 24.04 com Compose de repositório e a proteção de cada
bind em execução. A homologação exige a evidência dos bytes distribuídos e
segue a decisão de Bill sobre a publicação da candidata exata.

### Fase 4 · Candidata local 0.2.3

O delta de distribuição muda a ordem do preflight e a validação dos binds.
A imagem altera a versão do produto e preserva o contrato de estado. A candidata usa
nova versão e novo digest para que a atualização de `v0.2.2` siga o fluxo
de troca compatível e preserve a geração Compose anterior. A imagem foi
construída de `git archive`, sem as edições locais do README.

| Item | Identidade |
| --- | --- |
| Produto | `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` |
| IaC | `1440e211e7f557fb6eb54fa67154debc2556bb4f` |
| Imagem candidata | `docker.io/pbeanlabs/percival:0.2.3-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d` |
| Config OCI | `sha256:58b2f178f6565e9299ff15f74ecbbc21fd2ea79e5ba7a051cf25aa5c98d80774` |
| Tar OCI | `d392c32724c41d7a88b22c6fabd059f8ac7d9e7d0595d1df114e5eb92a7878df` |
| Bundle | `c5f69a6758372659f9799257545c3a330bc8ce419582b575d84feedf95e890be` |
| Bash | `49e55c9b7dc9ea351f0abae271f77cdac372288810898f5ac187c20211314bfb` |
| PowerShell | `4bf97973eb0da96582785cc9816f142e2341dcce0c002aaba2e0ac6520ed3ebe` |

Plataforma `linux/amd64`. Conferidos o manifesto OCI, a configuração, os
hashes de todas as camadas, as labels de versão e revisão, a estrutura e
coerência do bundle com `unpack_and_validate`, o gerador dos assets e a
sintaxe Bash e PowerShell. `uv lock --check --offline` e os seis testes
do contrato de estado do produto passaram. A suíte da IaC e o ensaio dos
quatro binds da Fase 3 são aplicáveis à mesma IaC e aos mesmos scripts.

O Trivy 0.77.0 usou a base atualizada em 14/12 às 13:06 UTC e os checks
embutidos. Os 646 registros de vulnerabilidade coincidem integralmente com
o scan de `4fd3fbf` por CVE, pacote, versão instalada, versão corrigida e
severidade. São 4 críticos, 162 altos, 236 médios, 226 baixos e 18 sem
severidade conhecida. Nenhum segredo nem misconfiguration foi reportado.
O SBOM tem 232 componentes, com a versão de `percival-ai` como única diferença de identidade ou versão frente à imagem anterior.
Os quatro registros críticos recaem sobre o mesmo pacote local de OpenSSH
do artefato anterior. A triagem anterior continua aplicável aos registros
idênticos, com disposição de publicação pendente no B13.

- Scan SHA-256 `0043d642d2b54d9e9c11f13929885061d0229c5207f5f317ba230be65316ac5c`.
- SBOM CycloneDX SHA-256 `0daafc1833857e905cc0efb6e7977da3de6b8b26b2c710404ec70379a572ecc2`.
- Evidências e tar OCI em [percival-phase4-0.2.3](/tmp/percival-phase4-0.2.3).

O repositório de distribuição contém os arquivos revisáveis no commit
local `ff3ef46f44ed40fbf6b62a84e70c81b59c91a6e6609297c531dcf5290e2527c6`
de `positronic-apps`. A tag `v0.2.2` continua em
`58de9f901eb6528d5c00e51c9aea0b5ced7a7be8e9bc1cc519eda9c9f5b88bcd`.
O tar OCI, o SBOM, o scan e os hashes foram guardados em
[`.worktrees/artifact-3b15a6fc`](../../../.worktrees/artifact-3b15a6fc).
O `basedpyright` passou com o interpretador do ambiente de desenvolvimento
explicitamente selecionado. O Ruff passou nos três arquivos Python tocados.

A triagem do Plano 10 identifica o crítico sem correção publicada como
`CVE-2026-60002`. Os outros três registros críticos já têm correção na
versão instalada. A decisão B13 precisa cobrir esta candidata exata e a
disposição da triagem. A verificação remota da publicação é posterior
a essa decisão, incluindo o digest servido pelo Docker Hub, os downloads
anônimos da release, a identidade do atestado e o percurso público.

A troca foi ensaiada no Ubuntu 24.04.5 LTS x86-64 da Fase 3, Engine
29.1.3, Compose `2.40.3+ds1-0ubuntu1~24.04.1`, usando um mirror local
da imagem e o bundle local conferido por hash. A atestação do bundle novo
depende do workflow após a tag. A primeira execução parou no pull por erro
de I/O no disco da VM em `/tmp`. O disco foi movido para o workspace e os
hashes voltaram a conferir antes da repetição.

A imagem informou `product_version=0.2.3 state_schema=1` e a troca foi
classificada `compatible`. O ensaio interrompeu a operação após a prova
do backup e dos binds e antes da ativação. O lock saudável e os bytes da
receita anterior permaneceram intactos. A tentativa seguinte recusou o
writer residual. Com o daemon descartável inativo para a instalação, o
procedimento em [preflight.md](../../../../positronic-bean-IaC/docs/preflight.md#runbook----intervening-on-a-residual-writer)
removeu apenas o writer residual por ID e preservou o claim. A recuperação
retomou o digest de `0.2.2` e devolveu `result=recovered state=recovered`
com o registro de instalação e os dados sintéticos preservados.

A atualização repetida ativou o digest novo com `result=activated state=healthy`
e uma geração Compose própria. Após reiniciar o container, o gateway voltou
a responder com `ready=true`. O marcador na área durável, o marcador em
`Work`, os bytes da receita anterior e os bytes de `installation.json`
permaneceram preservados. O README documenta os requisitos, a combinação
ensaiada e a retomada. A troca dos links públicos depende da homologação.

O README foi commitado em `85f96bc5` no Percival. As alterações locais
do operador continuaram fora do commit. Naquela data a documentação
pública ainda apontava para `v0.2.2`. O diretório `docs/plans/` continua
ignorado para arquivo novo, mas este plano já estava versionado. O estado
posterior está na conferência de 2026-12-26.

### Instalação real em VPS Ubuntu Server — 2026-12-15

Bill executou a release `v0.2.3` no VPS Ubuntu Server `srv1855574`, com o
asset Bash cujo SHA-256 é
`49e55c9b7dc9ea351f0abae271f77cdac372288810898f5ac187c20211314bfb`.
O Engine reportou versão `29.1.3`, backend `overlayfs`, e o gateway ficou
saudável usando a imagem `docker.io/pbeanlabs/percival:0.2.3-3b15a6f`, digest
`sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`.
O instalador concluiu com `result=activated state=healthy`, criou o estado,
reportou `Work bind=ok` e gravou o `deployment.lock`.

Esta execução comprova a instalação nova do asset publicado nesse host e
corrobora a ativação com a candidata 0.2.3. O log não identifica versão e
origem do plugin Compose, não registra a configuração normalizada nem os
ensaios negativos de cada origem ausente. Também não demonstra reexecução,
marcadores após reinício, atualização/recuperação ou login WebUI. Esses
critérios não estão neste log. A homologação pública da candidata 0.2.3
foi registrada depois na ficha da IaC; o percurso público usou Compose
5.8.1, não o pacote do Ubuntu. Ver a conferência abaixo e o
[registro principal no Plano 10](10-2026-12-11-percival-user-machine-install.md#instalação-real-em-vps-ubuntu-server--2026-12-15).

### Conferência contra o código — 2026-12-26

A correção pedida por este plano está no checkout da IaC `e8cb46d`.
`distribution_compose.py` não mudou desde `1440e211`. A receita entregue
ao Compose é JSON e declara `create_host_path: false`. A fonte recusa
booleano ausente, textual ou `true` antes de chamar o Compose. A saída
normalizada aceita `false` explícito e `"bind": {}`. `recover` não chama
`prepare()`. O registro só é gravado depois da validação da receita e da
reconfirmação do Engine. Os testes que protegem esses contratos continuam
no checkout. Esta conferência não reexecutou a suíte, a VM Ubuntu, o
Trivy nem os downloads públicos.

A publicação da candidata exata 0.2.3 está na
[ficha da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v023--2026-12-14).
Os SHAs de produto, IaC, manifesto, Bash, PowerShell e bundle coincidem
com os desta Fase 4. O clone local de `positronic-apps` ainda contém
`ff3ef46`. A ficha registra que Bill autorizou a publicação com os achados
informados, inclusive `CVE-2026-60002` sem correção publicada naquele
momento. Essa autorização não dispensa o CVE.

O README atual aponta para a `v0.2.4`, não para a `v0.2.2`. A
[ficha da `v0.2.4`](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v024--2026-12-16)
reutiliza o manifesto `sha256:d890bc5d…` e troca os bytes do instalador.
O Bash publicado dessa release é `b5689bdb…`, não o `49e55c9b…` deste
plano. A IaC dessa release é `760a79b`. O HEAD local de `positronic-apps`
é `140458a`. `swap` continua dependendo de mudança de digest, e
`preserve_compose()` substitui o diretório da geração nomeada por esse
digest. A prova do mesmo digest sob outra tag está na ficha da `v0.2.4`,
não aqui.

Depois de `1440e211`, o instalador mudou sem que este plano registrasse
a mudança: TUI no bundle schema 2, identidade pelo zipapp, recusa de par
de cliente não verificado, explicação antes da confirmação e, em
`e8cb46d`, a recusa de bind divergente de `Work`. O validador de Compose
não entrou nesses commits. `e8cb46d` não está na `v0.2.4` publicada.

| Limite | Registro |
| --- | --- |
| macOS e Windows | Docker Desktop não foi exercitado. A ficha da `v0.2.3` mantém o limite. |
| Pacote Ubuntu | A prova com `2.40.3+ds1-0ubuntu1~24.04.1` continua o ensaio local da Fase 3. O percurso público registrado da `v0.2.3` usou Compose 5.8.1. |
| Evidência local | `/tmp/percival-phase4-0.2.3` não existe mais. [`.worktrees/artifact-3b15a6fc`](../../../.worktrees/artifact-3b15a6fc) existe. |
| CVE | `CVE-2026-60002` segue sem correção publicada e sem dispensa. |
| Instalador posterior | Este fechamento não qualifica os bytes da `v0.2.4` nem `e8cb46d`. |
