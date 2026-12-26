# Percival 10 — Implementação da instalação na máquina do usuário

**Data** 2026-12-11 · **Estado** aberto em 2026-12-26. Fases 0 a 3 e 3.1 concluídas. A Fase 4 foi executada no Linux; a homologação complementar de Mac Apple Silicon e Windows 11 foi fechada por decisão do operador em 2026-12-26, sem ensaio nesses hosts e sem declará-los homologados. A Fase 5 promoveu os artefatos. A correção do instalador `ff67df1` não moveu a tag `v0.2.1`; ela está contida nas revisões da IaC publicadas em `v0.2.2`, `v0.2.3` e `v0.2.4`. A descrição pública foi trocada no console em 2026-12-26 e a permissão de workflow de `positronic-apps` passou a leitura e escrita, confirmada pelo operador na mesma tela. O ambiente `release` de `positronic-apps` foi criado em 2026-12-26, sem segredo e sem revisor obrigatório. A imutabilidade de release foi marcada. As duas caixas que restavam foram fechadas por decisão do operador em 2026-12-26, sem gravar segredo e sem inventar o parecer prévio da `v0.2.1`. **Arquivado em 2026-12-26.** As tarefas da página saíram deste plano em 13/12 e vivem em [percival-publicar-comando.md](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md). A revisão da classificação e da ativação está no commit da IaC `a7024bd`.

**Revisão técnica** 2026-12-11, a partir dos checkouts locais registrados abaixo

**Revisão de identidade e credenciais** 2026-12-11, após verificar as chaves
SSH, as contas GitHub e as permissões de push: os remotes do produto e da IaC
passaram a usar a conta dona `p-bean-labs`. As lacunas de credencial viraram
tarefas do operador em
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
com o detalhe de execução na
[Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página) e o registro no
[Registro de execução](#registro-de-execução).

**Fase 0** executada em 2026-12-11. Esta revisão incorpora os achados, as
restrições do ambiente e as decisões ainda abertas observadas nessa execução;
o registro está no [Registro de execução](#registro-de-execução).

**Decisões das restrições** 2026-12-11: Bill decidiu as portas do core, a
faixa de Python do bootstrap, a recriação do `.venv`, o uso de ShellCheck em
container e as duas credenciais; as tarefas de credencial ficaram entre as
Fases 1 e 4 e o registro está no
[Registro de execução](#registro-de-execução).

**Fase 1** iniciada em 2026-12-11: a candidata `linux/amd64` do gateway foi
construída numa worktree exclusiva e limpa no SHA `97396ded`, com
`percival-gateway:0.2.0-97396de` e image ID `sha256:04c5eadf…`. O artefato
transportável foi preservado com SHA-256 de arquivo próprio, e a carga e o
pull por digest no Engine descartável confirmam o digest da configuração
`sha256:f2a8fcc674ad…` como identidade estável. O job Docker da CI foi
reproduzido localmente, com manifesto de build, SBOM CycloneDX e os checks da
candidata, e o scan de release rodou com Trivy 0.77.0 sobre o tar preservado,
com a triagem registrada. Os registros estão em
[Registro de execução](#fase-1--candidata-construída--2026-12-11),
[Fase 1 — Artefato transportável e identidades](#fase-1--artefato-transportável-e-identidades--2026-12-11),
[Fase 1 — Job Docker da CI, manifesto de build e checks da candidata](#fase-1--job-docker-da-ci-manifesto-de-build-e-checks-da-candidata--2026-12-11),
[Fase 1 — Scan de release e triagem](#fase-1--scan-de-release-e-triagem--2026-12-11) e
[Fase 1 — Ensaio de instalação no Engine descartável](#fase-1--ensaio-de-instalação-no-engine-descartável--2026-12-11).

**Fase 1 — candidata de lançamento reconstruída em 2026-12-11.** A candidata
`0.2.0-97396de` foi superada pela correção do defeito de porta inválida. A
candidata de lançamento é `percival-gateway:0.2.1-fc0fa46`, no SHA
`fc0fa461`, com a cadeia de evidência da Fase 1 refeita: manifestos de
build, SBOM CycloneDX, scan de release com triagem, ensaio de instalação e
ensaio da WebUI. Registros em
[Candidata 0.2.1 reconstruída](#fase-1--candidata-021-reconstruída-e-manifestos-de-build--2026-12-11),
[Ensaios de instalação e da WebUI](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11) e
[SBOM e scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11) e
[prova do novo bind](#fase-1--prova-do-novo-bind-do-gateway-na-candidata-021--2026-12-11).

**Fases 0 a 2 concluídas em 2026-12-12.** A Fase 2 entregou, na IaC, o
bootstrap gerado das duas entradas, o bundle schema 2 com o empacotador, a
atestação offline, os modos do instalador, o Compose de distribuição, a
seleção do Engine e do endpoint, a exclusão do preflight corrigida, o registro
privado da instalação, a inicialização do estado com retomada, a saída estável
da credencial, o gate da credencial, o gate da saúde e o registro do
deployment. No produto, a candidata `0.2.1-fc0fa46` ganhou
`nanobot workspace sync` e `nanobot auth status --json`. Cada lote tem a
sua entrada no [Registro de execução](#registro-de-execução); o que sobrou
dentro de um item executado está anotado no próprio item. Os pontos em aberto
das [restrições da Fase 0](#restrições-e-decisões-abertas-observadas-na-fase-0)
continuam valendo e não são fechados por esta conclusão.

**Fase 3 concluída.** A segunda, a terceira, a quarta e a quinta task
rodaram pelo instalador, no Engine descartável, com a candidata
`0.2.1-921caf9`: a troca com backup verificado e classificação por contrato,
a ativação com prova de identidade, portas e dados, a injeção das cinco
falhas com a retomada que compara a tentativa com a instalação viva antes de
concluir o registro, e a recuperação de A depois da falha de B, com o digest,
a saúde, o login e a mesma sessão descartável conferidos e a identidade
ambígua recusada com os artefatos preservados. A sexta task — a operação de
parar ou retirar somente os recursos do core de uma instalação identificada —
rodou pelo instalador no mesmo Engine: o stop e o remove, a recusa por label
divergente, o procedimento manual com as mesmas verificações e as falhas
produzidas pelo instalador. O rollback automático da troca foi fechado na
Fase 3.1: a troca que falha depois de parar os escritores volta sozinha ao
deployment anterior, e a recuperação continua sendo a operação explícita do
operador para o que a troca não consegue desfazer. Evidência em
[Registro de execução](#fase-3--operação-do-core--2026-12-12),
[Fase 3 — Quarta task pelo instalador](#fase-3--quarta-task-pelo-instalador--2026-12-13),
[Fase 3 — Quinta task pelo instalador](#fase-3--quinta-task-pelo-instalador--2026-12-13),
[Fase 3 — Sexta task pelo instalador](#fase-3--sexta-task-pelo-instalador--2026-12-13)
e
[Fase 3.1 — T6](#fase-31--t6-o-caminho-seguro-da-operação-update-com-rollback--2026-12-13).

**Dono** Bill Kopp · **Fases** P0-A a P0-C, com recuperação do core em P0-H

**Escopo** produto, instalador e integração de release do core Docker

O usuário baixa um script vinculado à versão, confere seu SHA-256 e o executa no
terminal. O instalador valida o bundle, usa o Docker local, prepara
`~/.percival` e orienta a abertura da WebUI em `http://127.0.0.1:8765`. A
imagem do gateway e do CLI é a mesma nos três hosts. A primeira release inclui scripts para
Linux x86-64, macOS Apple Silicon e Windows x64. Linux prova o fluxo completo.
Publicar também as duas entradas de desktop com os testes que forem possíveis
e com as lacunas de Docker Desktop documentadas, conforme a decisão de Bill
registrada em 11/12 no [Plano 02 da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ordem-de-entrega).

O [Plano 02](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md)
rege o rollout entre repositórios e registra as fichas de publicação. Este
plano detalha os lotes, interfaces e provas de execução. O
[Plano 09](09-2026-12-06-percival-package-and-state.md#gate-de-imagem-da-020)
define o pacote e o estado. O
[contrato de runtime](../../agent-runtime-contract.md) rege os serviços. A
[governança do produto](../../percival-governance.md#b13-release-authority)
rege a aprovação da candidata exata.

| Workspace | Entrega |
|---|---|
| `nanobot` | Imagem, contrato, smoke do gateway/CLI, evidência por SHA e rotina de promoção Docker Hub. |
| `positronic-bean-IaC` | Entradas Bash/PowerShell, bootstrap compartilhado, bundle, Compose de distribuição, instalação e recuperação. |
| `pblabs-landing-pages` | Comandos versionados e limites de validação no diálogo e na FAQ de `/ptbr`. A execução está em [percival-publicar-comando.md](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md) e espera a autorização de Bill para trocar o aviso. |

Fases próprias cobrem broker/MCP, VPS, migração de `~/.nanobot` e
distribuição PyPI ou TUI. O Docker Engine ou Docker Desktop é um pré-requisito
instalado pelo usuário. O README e o guia distinguem a instalação pelo
checkout da distribuição Docker.

## Estado observado e trabalho necessário

| Workspace | Base local da revisão |
|---|---|
| Produto | `257f0b0834a473fa49168089252b95b72884d6dc`, base desta revisão, catorze commits à frente de `origin/main` (`06f705ae…`) antes deste commit e sem push. Remote `origin` em `git@github.com-pblabs:p-bean-labs/percival.git`. A candidata da Fase 3 foi construída em `614298e5…`, que está nessa história. |
| IaC | `0235219ac8087c3d26c80d1fe8ff255fef407827`, árvore limpa, dez commits à frente de `origin/main` (`662616b…`) e sem push. Remote `origin` em `git@github.com-pblabs:p-bean-labs/positronic-bean-IaC.git`. `356b114` era a contenção que recusava troca, retomada e recuperação automáticas; a troca, a retomada e a recuperação existem desde `880df4c`, a operação do core recusa enquanto a exclusão do preflight está segurada desde `6f76a6f`, a prova de identidade é compartilhada com `lifecycle.py` desde `a58c06f`, o registro do deployment nomeia o contrato publicado da imagem em uso desde `4021823`, e a troca que falha depois de parar os escritores volta sozinha ao deployment anterior desde `0235219`; ver [Fase 3.1](#fase-31--implementar-na-iac-o-ciclo-de-vida-que-a-fase-3-exige). |
| Site | `5627f12ae03cf637ac4d012da238498763fea223`, árvore limpa. Remote `origin` em `git@github.com:bill-kopp-ai-dev/pblabs-landing-pages.git`, na conta pessoal; a chave da conta dona não tem acesso a esse repositório. |

| Área | O que o código entrega hoje | Lacuna para este plano |
|---|---|---|
| Imagem e Compose | `percival-ai` 0.2.0, módulo e CLI `nanobot`. O `Dockerfile` constrói gateway, WebUI e CLI numa imagem, com `status` como comando padrão. Os labels OCI apontam para `p-bean-labs/percival`, e a Fase 0 construiu a candidata local `percival-gateway:0.2.0-209f306` (`sha256:6351ebd2…`, `linux/amd64`) em worktree limpa. O Compose do checkout constrói localmente, monta `~/.percival` com `create_host_path: false`, usa UID/GID configurável e inclui o perfil opcional `api`. O overlay IaC D-6 acrescenta limites de memória e depende de uma composição base. [Pacote](../../../pyproject.toml) · [Caminhos](../../../nanobot/product.py) · [Imagem](../../../Dockerfile) · [Compose](../../../docker-compose.yml) · [Overlay D-6](../../../../positronic-bean-IaC/compose/percival.deploy.yml) | Produzir o Compose de distribuição com dois serviços e imagem por digest. Qualificar o novo bind nos bytes candidatos. |
| Saúde e senha | O endpoint da porta `18790` pode devolver 200 com WebSocket desativado ou antes de existir senha. `auth status` termina com 0 nos dois resultados e verifica apenas se `auth/verifier.json` existe. A camada de credenciais já oferece `is_usable()` para verificar a estrutura do arquivo. [Saúde](../../../nanobot/cli/gateway_runtime.py) · [CLI de auth](../../../nanobot/cli/auth.py) · [Credencial](../../../nanobot/access/credential.py) | Disponibilizar ao instalador um resultado estável sobre a credencial e exigir WebSocket ativo no aceite do core. Provar login em ensaio próprio. |
| CI do produto | O job `docker` constrói gateway e broker `linux/amd64`, executa verificações da imagem e guarda manifestos locais, SBOM e resultados. O smoke I2 exige gateway e broker e usa um Engine descartável com overlays de fixture. [CI](../../../.github/workflows/ci.yml) · [Smoke I2](../../../scripts/percival-i2-runtime-smoke.py) | Guardar o artefato promovível e testar a composição de distribuição pelo instalador. O checkout não tem workflow de promoção Docker Hub para o core; por decisão de Bill em 11/12 a rotina vive em `p-bean-labs/positronic-apps`, que está vazio, e publica em `docker.io/pbeanlabs/percival`. |
| Bundle e preflight | `bootstrap/install.sh` exige checkout, invoca `bundle.py` (schema 1, entrada Bash) e delega a `preflight.py`. O preflight lê o Engine do ambiente, valida ou cria o claim antes do writer e remove o writer pelo nome. Fixtures usam dublês de Docker e `gh`. [Bootstrap](../../../../positronic-bean-IaC/bootstrap/install.sh) · [Verificador](../../../../positronic-bean-IaC/scripts/bundle.py) · [Preflight](../../../../positronic-bean-IaC/scripts/preflight.py) · [Fixtures](../../../../positronic-bean-IaC/tests/test_preflight.py) | Criar os dois assets autônomos e o empacotador, estender o verificador e adaptar o preflight compartilhado a um Engine fixado e à exclusão comprovada. Definir o registro e a recuperação do core na IaC. O repositório do bundle está definido, é SHA-256 e o workflow atestador ainda não existe. |
| Ambiente de ensaio | `scripts/percival-disposable-env.sh` cria HOME descartável e Engine `docker:27.5.1-dind` fixado por digest, com socket Unix no host e o HOME montado no mesmo caminho dentro do container; `up`, `status` e `down` falam sempre com o daemon externo. [Fixture](../../../scripts/percival-disposable-env.sh) | Usar o fixture em todo ensaio com mutação, com verificação fail-fast antes da primeira escrita. Por decisão de Bill em 11/12, o Percival vivo desta máquina é removido antes dos ensaios que usam as portas do core, o bootstrap aceita a faixa do produto (`>= 3.11`), o ShellCheck roda em container fixado e o `.venv` do checkout é recriado. |
| Página | `/ptbr` usa `Download.astro` com aviso e contagem regressiva para 15/01/2027. O schema de conteúdo modela a seção de pré-lançamento. [Seção](../../../../pblabs-landing-pages/percival/src/components/sections/Download.astro) · [Schema](../../../../pblabs-landing-pages/percival/src/lib/content-schema.ts) · [FAQ](../../../../pblabs-landing-pages/percival/src/data/percival/faq.ts) | A troca do aviso está em [percival-publicar-comando.md](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md). |

## Fase 0 — Fixar base e preparar os repositórios

- [x] Selecionar os SHAs completos do produto e da IaC e registrar a árvore
  limpa usada para gerar os artefatos. Registrar o SHA do site ao alterar
  `/ptbr`. O build recebe versão de `project.version` e revisão explícita.
  Os scripts do checkout instalam `nanobot-ai` do PyPI upstream por padrão.
  [Bash](../../../scripts/install.sh) · [PowerShell](../../../scripts/install.ps1)
- [x] Confirmar namespace e nome canônico da imagem, repositório que publica o
  bundle, workflow atestador e referência pública de origem/documentação dos
  labels OCI. A governança já registra `pbeanlabs` como namespace pretendido
  e o nome `percival-gateway` aparecia no [AGENTS.md do produto](../../../AGENTS.md)
  antes desta decisão.
  O Plano 02 usa `percival` no exemplo de pull. Unificar o nome no registro de
  release, Compose, bundle e guia após confirmar o alvo e suas permissões.
  Os labels OCI foram resolvidos na Fase 0 e apontam para
  `p-bean-labs/percival`; a candidata construída usa os valores novos.
  Resolver os labels antes de congelar a candidata, pois alterá-los muda sua
  identidade. A migração de owner já aconteceu; antes da primeira publicação
  I3.4 resta a revisão B13 do histórico tornado público. Nome e ID do
  repositório do bundle, workflow, `refs/tags/v<versão>` e onde as
  credenciais protegidas publicam estão registrados em
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry).
  A divulgação de histórico privado segue a governança. A escolha e a
  verificação dos destinos públicos pertencem a P0-A. Fixtures podem usar
  identidades próprias enquanto essa etapa estiver aberta.
  **Resolvido em 11/12.** Namespace, repositório do bundle e referência
  pública dos labels OCI estão confirmados e registrados em
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry);
  o label `org.opencontainers.image.source` e o `documentation` apontam para
  `p-bean-labs/percival` e a candidata construída usa os valores novos. Por
  decisão de Bill em 11/12, o nome canônico do repositório da imagem do gateway
  é `docker.io/pbeanlabs/percival`, o broker permanece
  `docker.io/pbeanlabs/percival-mcp-broker`, e a rotina protegida de promoção
  e o workflow atestador vivem em `p-bean-labs/positronic-apps`, com o atestador
  em `.github/workflows/attest-bundle.yml`. O registro está em
  [Registro de execução](#registro-de-execução). Restam a verificação da
  permissão de push, com `docker login` do operador, agora em
  [Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
  e a criação dos dois workflows nas Fases 2 e 5.
- [x] Inventariar os ambientes disponíveis e registrar arquitetura e versões
  de Engine, Compose, shell e Python. Preparar fixtures, build local e
  documentação de recuperação enquanto os destinos públicos estiverem
  pendentes. Usar HOME e Engine descartáveis para os ensaios com mutação.

## Restrições e decisões abertas observadas na Fase 0

Estas restrições valem para as Fases 1 a 5 e foram medidas no host de ensaio em
2026-12-11. As de identidade e credencial foram revistas no mesmo dia, depois
da verificação das chaves SSH e das contas GitHub.

- [x] **Ensaio com mutação só no ambiente descartável.** Em 11/12 esta máquina
  rodava um Percival vivo: `nanobot-nanobot-gateway-1` publicava
  `127.0.0.1:18790` e `127.0.0.1:8765`, com o broker e seis
  containers `positronic-mcp-*`, e o estado real está em
  `~/.percival` e `~/.nanobot`. Bill autorizou em 11/12 remover essa instância
  em execução para os ensaios: a remoção alcança os containers da instância,
  preserva o estado em `~/.percival` e `~/.nanobot` e é registrada no
  [Registro de execução](#registro-de-execução) quando ocorrer. Restaurar a
  instância depois da campanha é decisão separada do operador. Todo ensaio que
  escreve estado, claim, rede ou container usa
  [percival-disposable-env.sh](../../../scripts/percival-disposable-env.sh), e o
  comando de ensaio confere `HOME`, `DOCKER_HOST` e a versão
  do Engine antes da primeira escrita, abortando se o ambiente descartável não
  estiver ativo. Um ensaio que caia no daemon ou no HOME reais é falha de
  procedimento, não resultado de teste. Em 11/12 a remoção autorizada ocorreu
  e está registrada no
  [Registro de execução](#fase-1--ativação-do-compose-e-webui-pelas-portas-canônicas--2026-12-11);
  o ensaio que a executou conferiu `HOME`, `DOCKER_HOST` e a versão do Engine
  antes da primeira escrita e manteve toda a mutação no ambiente descartável.
  Bill decidiu em 11/12 restaurar a instância **no fim da execução do plano**,
  não durante as Fases 2 e 3, que ainda precisam das portas canônicas.
  **Encerrado em 2026-12-26.** A regra foi seguida nos ensaios da campanha.
  Os containers removidos em 11/12 não foram recriados: em 26/12 o host já
  tinha uma instância posterior, `percival-nanobot-gateway-1`, saudável, na
  imagem `docker.io/pbeanlabs/percival:0.2.4-3b15a6f@sha256:d890bc5d…`, com
  as portas canônicas ocupadas e seis containers `positronic-mcp-*` em
  execução. Recriar os containers de 11/12 colidiria com essa instância. A
  regra de mutação só no ambiente descartável continua valendo para ensaio
  futuro.
- [x] **Portas do host ocupadas.** **Resolvido em 11/12.** O instalador não
  aceita portas de host alternativas: os ensaios usam as portas canônicas
  `127.0.0.1:18790` e `127.0.0.1:8765`, e Bill autorizou remover o Percival
  vivo desta máquina para liberá-las. A recusa por porta ocupada continua
  obrigatória e é exercitada antes da remoção, contra o Percival vivo e sem
  mutação, ou depois dela contra um listener descartável nas mesmas portas.
  Para a verificação de saúde no loopback do host, o fixture precisa expor o
  gateway interno em `127.0.0.1:18790` e `127.0.0.1:8765` do host: o
  `--publish` atual publica portas do container do Engine descartável e não
  alcança um gateway ligado ao loopback interno, então a Fase 2 escolhe o
  mecanismo sem alterar o Compose de distribuição. Em 11/12 a recusa foi
  exercitada antes da remoção, contra o Percival vivo e sem mutação, e o
  alcance pelo fixture ficou validado no
  [ensaio da WebUI](#fase-1--ativação-do-compose-e-webui-pelas-portas-canônicas--2026-12-11).
- [x] **Python do bootstrap.** **Resolvido em 11/12.** O bootstrap aceita a
  faixa do produto (`requires-python >= 3.11`, em
  [pyproject.toml](../../../pyproject.toml)) e valida a versão selecionada; 3.12
  continua a referência testada em todos os alvos e 3.11 é ensaiado antes de
  declarar o piso, porque a versão mínima oferecida reflete os testes
  executados. O host de ensaio tem Python 3.14 e 3.11 e não tem `python3.12`
  no PATH, mas tem um 3.12.14 gerenciado pelo `uv` em
  `~/.local/share/uv/python/`, então o ensaio não altera o sistema.
- [x] **Ferramentas ausentes no host.** **Resolvido em 11/12.** Sem
  `shellcheck` e sem `pwsh` no host. O ShellCheck roda em container fixado por
  digest, sem alterar o host, e a cobertura real de cada alvo é registrada na
  ficha da tag. A matriz Windows continua dependente de runner.
- [x] **Ambiente Python do checkout.** **Resolvido em 11/12.** O `.venv` está
  quebrado (aponta para `/usr/local/bin/python3`, inexistente, e é root), o que
  faz `uv run --no-sync` falhar. Bill autorizou recriá-lo: o ambiente é
  recriado como o usuário do checkout, com `uv`, apontando para um
  interpretador existente, e volta a rodar `pytest`, `basedpyright` e `ruff`.
  O diretório é ignorado pelo git e não é estado do Percival. Até a recriação,
  o ruff isolado (`uv tool run --from ruff==0.16.10 ruff check .`) cobre só o
  lint.
- [x] **Engine do host e Engine descartável.** O host usa Engine 29.10.1 e o
  fixture entrega 27.5.1, a versão do gate do broker.
  **Registrado em 2026-12-26.** O Engine 29.10.1 do host prova o build local
  e a identidade de índice do store `containerd`. O fixture
  `percival-disposable-env.sh` prova a mutação no Engine 27.5.1. O instalador
  recusa 27.5.1 no percurso completo; esse percurso foi provado em Engine
  descartável 29.10.1. A instância viva conferida em 26/12 usa o Engine
  29.10.1 do host.
- [x] **Credenciais de registry.** Não há credencial do Docker Hub na máquina de
  ensaio, e o Docker Hub autentica por token, não por SSH. O nome canônico do
  repositório da imagem foi decidido em 11/12 (`docker.io/pbeanlabs/percival`,
  com `percival-mcp-broker` para o broker); a permissão de push continua em
  P0-A, com `docker login` do próprio operador. Por decisão de Bill em 11/12,
  essa credencial virou tarefa do operador em
  [Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
  executada antes da Fase 5 e sem bloquear as Fases 2 a 4. Até lá, os ensaios
  de pull usam registry descartável com identidade de teste.
  **Encerrado pelo registro posterior.** O login de `pbeanlabs` foi confirmado
  em 12/12 e a tag de prova `probe-discard-20261213` foi publicada e removida
  em 13/12, na Fase 5. Esta caixa não espera mais esse push.
- [x] **Identidade GitHub de escrita.** A máquina tem duas identidades SSH.
  `~/.ssh/id_ed25519` (`SHA256:qA9jaUf…`) autentica como `bill-kopp-ai-dev`
  (id `266513903`), com push sem admin em `p-bean-labs/percival`,
  `p-bean-labs/positronic-bean-IaC` e `p-bean-labs/percival-osm` e apenas
  leitura em `p-bean-labs/positronic-apps`. `~/.ssh/id_ed25519_pblabs`
  (`SHA256:bpNzS973…`) autentica como `p-bean-labs` (id `281259585`, conta
  de usuário, não organização), dona dos quatro repositórios. O `~/.ssh/config`
  separa as duas: `Host github.com` usa a primeira e `Host github.com-pblabs`
  usa a segunda. Por decisão de Bill em 11/12, os remotes `origin` do produto
  e da IaC passaram a `git@github.com-pblabs:p-bean-labs/…`; o site continua
  em `bill-kopp-ai-dev/pblabs-landing-pages`, sem acesso pela chave da conta
  dona. A escrita git foi confirmada por `git push --dry-run` em `percival` e
  na IaC, sem envio e sem branch de prova no remoto.
- [x] **Credenciais de API da conta dona.** O `gh` conhece apenas
  `bill-kopp-ai-dev` (`~/.config/gh/hosts.yml`, sem variável de ambiente com
  token) e o token não tem o escopo `workflow`; a API de permissões de Actions
  de `p-bean-labs/percival` responde 403 para essa conta. Segredos, ambiente
  protegido, permissões de Actions, criação de release e atestação exigem
  token da conta dona, que só o operador fornece. Por decisão de Bill em
  11/12, o token virou tarefa do operador em
  [Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
  com PAT de escopo mínimo usado só no momento da ação; o detalhe de execução
  está na [Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página).
  **Encerrado para o token.** Bill validou o PAT em 12/12 e a tarefa dedicada
  está marcada. O ambiente protegido e a releitura da política de Actions
  continuam na Fase 5: em 26/12 não havia token nesta sessão.
- [x] **Repositório do bundle em SHA-256.** `p-bean-labs/positronic-apps`
  anuncia `object-format=sha256`, enquanto produto e IaC são SHA-1, e um push
  SHA-1 falha com `the receiving end does not support this repository's hash
  algorithm`. O conteúdo do bundle e do workflow atestador precisa ser
  iniciado com `git init --object-format=sha256`. Não é restrição de
  permissão. **Encerrado na Fase 5.** O push de `main` e da tag `v0.2.1`
  usou esse formato; as tags posteriores seguiram o mesmo repositório.
- [x] **Histórico tornado público.** `p-bean-labs/percival` está
  público com o histórico inteiro do repositório privado. A revisão do
  histórico foi executada em 2026-12-26. A descrição pública deixou de ser a
  do upstream no mesmo dia, pelo console da conta dona:
  `A personal, private AI agent from Positronic Bean Labs`. A API pública
  confirmou o texto em 2026-12-26T12:45:02Z. O site gravado foi
  `https://percival.positronicbean.com`. Esta troca não assina publicação
  nova nem dispensa `CVE-2026-60002`.
- [x] **Workflow de promoção.** Por decisão de Bill em 11/12, a rotina
  protegida de promoção da imagem e o workflow atestador do bundle vivem em
  `p-bean-labs/positronic-apps`, que existe e está vazio, com o atestador em
  `.github/workflows/attest-bundle.yml`. A decisão está registrada em
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry).
  Criar os dois workflows é trabalho das Fases 2 e 5.

## Fase 1 — Qualificar a imagem no produto

- [x] Construir a candidata `linux/amd64` em checkout limpo e diretório de saída
  exclusivo, usando [Dockerfile](../../../Dockerfile), `uv.lock`, locks de canais
  e WebUI do mesmo SHA. Passar `VERSION` de `pyproject.toml` e
  `GIT_SHA` completo. Reusar
  [percival-docker-build.py](../../../scripts/percival-docker-build.py), que já
  recusa árvore suja e tag existente, fixa as bases por digest, valida os labels
  e devolve o registro com image ID, plataforma e hashes dos locks.
  **Executado em 11/12.** Worktree exclusiva `.worktrees/97396de` no SHA
  `97396ded`, com registro em `.worktrees/build-97396de.json` fora do
  checkout; candidata `percival-gateway:0.2.0-97396de`, image ID
  `sha256:04c5eadf…`, `linux/amd64`. Evidência no
  [Registro de execução](#fase-1--candidata-construída--2026-12-11).
- [x] Guardar o artefato transportável do build, os labels OCI, a
  plataforma e o image ID. Usar, por exemplo, `docker image save` e
  `docker image load` com SHA-256 do arquivo e conferência do image ID após
  carga. O teste integrado, o scan e a promoção devem apontar para essa
  imagem preservada. Registrar separadamente o SHA-256 do arquivo, o
  image ID da configuração local e o digest do manifesto publicado. Se o
  registry devolver um índice, identificar também o manifesto selecionado
  para `linux/amd64` e conferir a configuração que ele referencia.
  **Executado em 11/12.** Artefato em
  `.worktrees/artifact-97396de/percival-gateway-0.2.0-97396de.tar`
  (260387840 bytes), SHA-256 do arquivo
  `151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2`.
  Carga e pull por digest no Engine descartável 27.5.1 devolvem o mesmo
  image ID `sha256:f2a8fcc674ad…`, igual ao digest da configuração. Evidência
  no [Registro de execução](#fase-1--artefato-transportável-e-identidades--2026-12-11).
  **Refeito em 11/12 para a candidata 0.2.1.** Artefato em
  `.worktrees/artifact-fc0fa46/percival-gateway-0.2.1-fc0fa46.tar`
  (260386816 bytes), SHA-256 do arquivo `08c27c23866a9a46…`; carga e pull por
  digest no Engine descartável 27.5.1 devolvem o image ID
  `sha256:5c7c6ecaf1eb…`, igual ao digest da configuração. Evidência nos
  [ensaios de instalação e da WebUI](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11).
- [x] Reusar o job Docker da CI e `write_docker_ci_manifest.py` para registrar
  o contexto de build, os locks, as bases fixadas, o SBOM
  CycloneDX e os resultados já gerados. O manifestador valida plataforma e
  revisão e lê o rótulo de versão. Conferir também a igualdade do rótulo
  e de `nanobot --version` com a versão escolhida em `pyproject.toml`.
  Vincular os checks aplicáveis ao SHA da candidata (`pytest`, Ruff,
  BasedPyright, WebUI e checks afetados de empacotamento). Para a release
  com KG, registrar o run verde de `kg-platform.yml` no SHA candidato.
  Evidência reaproveitada mantém SHA, identidade do artefato e justificativa
  de aplicabilidade.
  **Executado em 11/12.** O manifestador aceitou a execução (exit 0) com image ID
  `sha256:04c5eadf…`, `linux/amd64`, revisão `97396ded…`, versão `0.2.0`, quatro
  bases por digest e os três hashes de lock; o contexto de build foi auditado
  em 22,24 MB, com 0 canaries vazados de 19; o SBOM CycloneDX 1.6 tem 5125
  componentes; `pyproject.toml`, rótulo OCI e `nanobot --version` dão o mesmo
  `0.2.0`. Checks vinculados ao SHA da candidata: `pytest`, Ruff,
  BasedPyright, WebUI (2655 testes), TUI (275 testes) e empacotamento
  (`uv build` e `twine check`). O gate KG remoto verde `40955054971` em
  `0c303def` foi reaproveitado com justificativa de aplicabilidade — nenhum
  path do gate mudou até a candidata — e o gate também passou localmente no
  SHA da candidata. Evidência no
  [Registro de execução](#fase-1--job-docker-da-ci-manifesto-de-build-e-checks-da-candidata--2026-12-11).
  O manifesto de build foi refeito para a candidata 0.2.1 no SHA
  `fc0fa461`, com os dois manifestos gerados; o SBOM CycloneDX citado acima
  pertence à candidata superada e foi refeito para a 0.2.1, do gateway e do
  broker. Evidência no
  [Registro de execução](#fase-1--candidata-021-reconstruída-e-manifestos-de-build--2026-12-11)
  e no
  [SBOM e scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11).
  [CI](../../../.github/workflows/ci.yml) · [Manifesto de build](../../../scripts/write_docker_ci_manifest.py) · [Gate KG](../../../.github/workflows/kg-platform.yml) · [Checklist de release](../../releasing.md#prepare-a-candidate)
- [x] Fazer o scan de release na imagem exata com versão do scanner, data
  da base e triagem conforme a política vigente. A decisão D-4 mantém a CI
  atual com SBOM.
  **Executado em 11/12.** Trivy 0.77.0 sobre o tar preservado, em modo
  `--offline-scan` e sem socket do Docker, com a base de vulnerabilidades
  `UpdatedAt 2026-12-11T19:05:46Z`: 644 registros de vulnerabilidade, 0
  segredos e 0 misconfigurations. A triagem separou 261 registros herdados da
  base fixada de 348 sem correspondência nela, comparou a versão instalada com
  a versão corrigida de cada achado e apontou 557 registros expostos.
  D-4 mantém a CI só com SBOM: o scan não reprova o build e não aprova VEX,
  release ou promoção. **Este scan cobre a candidata superada
  `0.2.0-97396de`**; o scan da candidata 0.2.1 (`fc0fa461…`) foi refeito sobre
  o tar preservado da candidata, com a mesma base de vulnerabilidades, e a
  exposição resultante saiu byte a byte igual à da candidata superada.
  Evidência no
  [Registro de execução](#fase-1--scan-de-release-e-triagem--2026-12-11) e no
  [SBOM e scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11).
  [Stage-2, decisões do owner](01-2026-10-27-stage-2-remediation-plan.md#83-decisões-registradas-e-ações-do-owner)
- [x] Extrair ou reusar no [smoke do produto](../../../scripts/percival-i2-runtime-smoke.py)
  as provas do core. Carregar a candidata em Engine descartável e usar
  o Compose de instalação da Fase 2 no percurso integrado. Ensaiar o pull
  por digest em registry descartável com identidade de teste, reaproveitando
  o formato do Compose de release. Verificar o único bind de estado em
  `/home/nanobot/.percival`, UID/GID não root, raiz somente leitura,
  portas locais e ausência de socket Docker no gateway. Reusar as
  verificações I2 de processo, init, permissões e
  SIGTERM e os testes existentes da resposta 503 com o WebSocket requerido
  indisponível.
  **Executado em 11/12.** Ensaio novo do produto
  ([percival-install-smoke.py](../../../scripts/percival-install-smoke.py)) que
  herda as provas de core do smoke I2 sem alterá-lo: a candidata preservada
  foi carregada num Engine 27.5.1 descartável, publicada num registry
  descartável com identidade de teste e puxada por digest
  (`sha256:2b9bceb6…`, config `sha256:f2a8fcc674ad…`).
  **Refeito em 11/12 para a candidata 0.2.1**, com o tar `08c27c23866a9a46…`,
  digest `sha256:cd1807958ab6b494…` e config `sha256:5c7c6ecaf1eb…`; ver os
  [ensaios de instalação e da WebUI](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11). O Compose de
  instalação da Fase 2, em cópia de ensaio, foi ativado: um bind de estado,
  usuário `1000:1000`, raiz somente leitura, portas em loopback e nenhum
  socket Docker no gateway; parada graciosa com saída 0. O `/health` respondeu
  503 `degraded` com o WebSocket requerido indisponível e voltou a 200
  depois. Evidência no
  [Registro de execução](#fase-1--ensaio-de-instalação-no-engine-descartável--2026-12-11).
  [Teste de saúde](../../../tests/cli/test_commands.py)
- [x] Rodar a ativação do Compose entregue pela entrada Linux e verificar
  a WebUI pelas portas canônicas do host, liberadas pela remoção autorizada do
  Percival vivo e alcançadas pelo fixture segundo a
  [restrição de portas](#restrições-e-decisões-abertas-observadas-na-fase-0). Exercitar
  `/auth/login`, `/webui/bootstrap` e a conexão WebSocket autenticada,
  reutilizando o padrão de `test_gateway_webui_smoke.py`. Abrir uma sessão
  descartável pela interface e relê-la após restart, com novo login se
  necessário. Usar dados sintéticos e fixture de provedor quando o caminho
  testado precisar de resposta. Conferir se a página e seus assets são os
  empacotados na imagem e registrar prontidão do core independente da
  configuração de provedor.
  [Smoke WebUI](../../../tests/webui/test_gateway_webui_smoke.py)
  **Executado em 11/12.** Ensaio novo do produto
  ([percival-webui-smoke.py](../../../scripts/percival-webui-smoke.py)), com
  fixture sintético de provedor ao lado: a recusa por porta ocupada foi
  exercitada contra o Percival vivo e sem mutação, e só depois a remoção
  autorizada da instância, com o estado em `~/.percival` e `~/.nanobot`
  preservado. A WebUI foi verificada pelas portas canônicas do host,
  alcançadas pelo fixture: `/auth/login`, `/webui/bootstrap`, WebSocket
  autenticada, sessão descartável relida após restart com novo login, turno
  respondido por fixture sintético, página e assets idênticos aos
  empacotados na imagem e core pronto sem configuração de provedor.
  Evidência no
  [Registro de execução](#fase-1--ativação-do-compose-e-webui-pelas-portas-canônicas--2026-12-11).
- [x] Reconstruir a candidata depois da correção da porta inválida e refazer a
  cadeia de evidência da Fase 1. A candidata `0.2.0-97396de` foi superada pela
  correção do `ValueError` de porta inválida
  ([registro](#fase-1--correção-do-defeito-de-porta-inválida--2026-12-11)): novo
  build a partir do SHA atual, versão 0.2.1, novo SBOM, novo scan de release,
  novo ensaio de instalação e novo ensaio da WebUI. Só essa candidata pode ser
  submetida ao B13 e promovida na Fase 5.
  **Executado em 11/12.** A cadeia inteira foi refeita sobre a candidata
  `percival-gateway:0.2.1-fc0fa46`, no SHA `fc0fa461`: bump de versão para
  0.2.1 com os espelhos completos, build das duas imagens em worktree limpa,
  os dois manifestos de metadados, o SBOM CycloneDX do gateway e do broker, o
  scan de release com Trivy 0.77.0 e triagem sobre o tar preservado, o ensaio
  de instalação e o ensaio da WebUI no Engine descartável 27.5.1. A exposição
  do scan saiu byte a byte igual à da candidata superada, porque a base
  fixada e os locks não mudaram. Registros em
  [Candidata 0.2.1 reconstruída](#fase-1--candidata-021-reconstruída-e-manifestos-de-build--2026-12-11),
  [SBOM e scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11) e
  [ensaios de instalação e da WebUI](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11).
  A promoção, a assinatura e a restauração da instância viva continuam
  fora deste item.
- [x] Registrar a prova do novo bind do gateway com a candidata escolhida
  e referenciá-la uma vez no gate do Plano 09. O subensaio do perfil
  com broker do Plano 09 segue junto ao
  [Plano 04 da IaC](../../../../positronic-bean-IaC/docs/plans/04-percival-mcp-agentico.md).
  O bundle do core contém gateway e CLI.
  **Executado em 11/12.** A prova do novo bind do gateway foi feita com a
  candidata `percival-gateway:0.2.1-fc0fa46`, no SHA `fc0fa461`, sobre o tar
  preservado que o scan e os ensaios já cobriram, no Engine descartável
  27.5.1: os bytes da candidata resolvem o estado para
  `/home/nanobot/.percival`, o gateway em execução resolve o próprio config
  para `/home/nanobot/.percival/config.json`, o container tem um único mount —
  o bind de estado, sem socket do Docker —, e o estado criado pelo processo
  chega ao host por esse bind, sem árvore legada ao lado. Onze checks, todos
  aprovados. O gate do Plano 09 referencia a prova uma vez. O subensaio do
  perfil com broker não foi executado e segue no Plano 04 da IaC. Evidência no
  [Registro de execução](#fase-1--prova-do-novo-bind-do-gateway-na-candidata-021--2026-12-11).

## Preparação de credenciais do operador (entre as Fases 1 e 4)

Estas tarefas são de credencial: não publicam imagem, tag nem release. Bill
decidiu em 11/12 que as duas acontecem antes da Fase 5 e ficam registradas
aqui, entre as fases de implementação, para não se perderem. Nenhum segredo
entra em commit, log, plano ou conversa, e o detalhe de execução na promoção
continua na [Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página).

- [x] **Credencial do Docker Hub (operador, antes da Fase 5).** Login de
  `pbeanlabs` confirmado em 12/12 na máquina de ensaio. A frase que deixava o
  push de prova pendente do B13 foi superada em 13/12: a tag
  `probe-discard-20261213` foi publicada e removida. Ver o
  [registro do login](#credencial-do-docker-hub--2026-12-12) e a
  [Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página).
- [x] **Token de API da conta dona `p-bean-labs` (operador).** Bill validou
  o PAT clássico com os escopos `repo` e `workflow` previstos no plano. Usar
  `GH_TOKEN` apenas na ação que exige a conta dona. A sessão salva do `gh`
  continua como `bill-kopp-ai-dev`. Ver o
  [registro da validação](#token-de-api-da-conta-dona--2026-12-12).

## Fase 2 — Implementar a instalação na IaC

### Entradas, bundle e operação comum

- [x] Criar `bootstrap/install-percival.sh` para Linux/macOS e
  `bootstrap/install-percival.ps1` para Windows. Cada script leva uma cópia
  do mesmo bootstrap em Python na faixa do produto (`>= 3.11`, com 3.12 como
  referência testada), gerada na preparação dos assets
  com as rotinas existentes de
  [bundle.py](../../../../positronic-bean-IaC/scripts/bundle.py) e
  [preflight.py](../../../../positronic-bean-IaC/scripts/preflight.py).
  Materializar esse código em arquivo temporário privado antes do download
  do bundle e invocá-lo preservando stdin, stdout, stderr, argumentos e
  código de saída. Remover o temporário em sucesso e falha recuperável.
  Os assets rodam fora do checkout. As fixtures exercitam o fonte e os
  assets gerados. Usar o Bash do macOS no ensaio e PowerShell 7 x64 como
  referência inicial no Windows.
  **Executado em 12/12.** Os dois assets foram gerados e commitados na IaC, e
  as fixtures exercitam o fonte e os assets gerados no host, sob Bash 3.2 e
  sob PowerShell 7 x64. Evidência em
  [Fase 2 — Entradas geradas e ensaiadas](#fase-2--entradas-geradas-e-ensaiadas--2026-12-12).
- [x] Checar Docker, Compose v2, GitHub CLI e Python disponíveis, com
  orientação específica quando faltar um deles. A entrada Windows usa
  Python e Docker CLI do próprio Windows e preserva o terminal para
  `auth init`. Documentar a resolução de `python3` no Unix e
  `py -3.12` no Windows, validar a versão de Python selecionada e testar o
  guia em conta limpa. Por decisão de Bill em 11/12, o bootstrap aceita a
  faixa do produto e não exige exatamente 3.12: `py -3.12` continua a
  referência documentada no Windows e 3.11 só entra no piso depois de
  ensaiado. O exemplo do Plano 02 chama `powershell` no último
  passo. Se a matriz qualificar PowerShell 7, atualizar o exemplo para
  `pwsh` antes de copiá-lo para a página. A versão mínima oferecida reflete
  os testes executados.
  **Executado em 12/12.** As quatro checagens rodam antes de qualquer
  download, claim ou escrita de estado, com orientação específica por
  ferramenta e saída 2, e o terminal fica preservado para `auth init`. O piso
  3.11 passou a refletir os ensaios executados (3.11.18, 3.11.2, 3.12.14 e
  3.14.10), com `py -3.12` como referência documentada no Windows. O exemplo
  do Plano 02 **não** foi trocado para `pwsh`: a matriz ainda não qualificou
  PowerShell 7 em Windows, e a entrada foi ajustada ao `powershell` que o
  exemplo chama. Evidência em
  [Fase 2 — Requisitos de host e resolução do interpretador](#fase-2--requisitos-de-host-e-resolução-do-interpretador--2026-12-12).
- [x] O [bundle v1](../../../../positronic-bean-IaC/docs/deployment-bundle-v1.md)
  exige hoje entrypoint Shell validado com `bash -n`. Implementar suporte
  comum a payload Python por schema 2 com entrypoint fixado, por exemplo
  `install.py`, e preservar a leitura v1 e seus testes. Criar o empacotador
  da IaC e atualizar o contrato no mesmo lote. Definir os arquivos do
  payload no contrato v2. Incluir a entrada, o modelo Compose e os dados
  de versão, referência OCI, plataforma e revisão do produto em arquivos
  cobertos pelo manifesto. Derivar esses dados da ficha da candidata e
  conferir a igualdade entre o manifesto, o Compose renderizado e o que
  será exibido ao usuário. O schema seleciona a entrada e o interpretador
  permitidos. Fazer validação sintática do Python sem executar a entrada.
  Reusar o download HTTPS restrito aos assets esperados, os limites de
  tamanho, a lista exata de arquivos, os hashes e a extração de arquivos
  regulares. Acrescentar fixtures para colisões de caixa, nomes reservados
  e nomes alternativos no Windows, além de conteúdo ou identidade
  divergentes. O bundle é publicado em `p-bean-labs/positronic-apps`, e
  os metadados registram a revisão da IaC e a revisão do produto.
  **Executado em 12/12.** Commit `63b97e7` na IaC, sobre `0d1e0cb`.
  Schema 2 fixa `install.py`, confere a sintaxe com `ast.parse` e mantém a
  leitura v1. O empacotador deriva o manifesto, `release.json`, o modelo
  Compose e o texto da entrada da ficha da candidata. Evidência em
  [Fase 2 — Bundle schema 2 e empacotador](#fase-2--bundle-schema-2-e-empacotador--2026-12-12).
- [x] Fazer download sem token e verificar a atestação conforme
  [A-011](../../../../positronic-bean-IaC/docs/decisions/2026-10-30-iac-a011-bundle-provenance.md)
  antes de abrir o arquivo. O v1 chama `gh attestation verify` com
  `--repo`, `--signer-workflow` e `--source-ref`. Na preparação, verificar
  com `gh` em perfil limpo, sem token no ambiente ou credenciais salvas.
  Se a consulta pela API pedir login, entregar a atestação `.jsonl` como
  asset da tag para o percurso sem conta. Verificar com `--bundle` e
  `--custom-trusted-root`, exigir workflow e ref esperados e comparar o
  ID do repositório extraído do resultado criptograficamente verificado
  com o ID fixado no bootstrap. Os valores de confiança são
  `--repo p-bean-labs/positronic-apps` (id `1492901350`),
  `--signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml`
  e `--source-ref refs/tags/v<versão>`. Fixar também a raiz ou seu hash no
  script.
  Exercitar uma assinatura real e as recusas de arquivo alterado e de
  identidade incorreta.
  [Referência do `gh`](https://cli.github.com/manual/gh_attestation_verify) · [Verificação local da atestação](https://docs.github.com/en/actions/how-tos/secure-your-work/use-artifact-attestations/verify-attestations-offline)
  **Executado em 12/12.** O `gh` em perfil limpo pede login, então a atestação
  vai como asset `<arquivo>.tar.gz.attestation.jsonl`. A verificação usa
  `--bundle` e `--custom-trusted-root`, e o bootstrap compara o id
  `1492901350`. Evidência em
  [Fase 2 — Atestação offline](#fase-2--atestação-offline--2026-12-12).
- [x] Implementar um modo de inspeção sem efeitos, um modo guiado em
  terminal e flags para automação Linux. Usar `--inspect`,
  `--non-interactive` e operações explícitas de atualização e recuperação,
  com parâmetros PowerShell equivalentes.
  `--inspect` pode usar temporários e consultar o Engine. Deve terminar
  sem executar o payload, puxar a imagem, criar claim ou alterar estado.
  A automação Linux precisa distinguir por resultado estável a inspeção,
  a preparação que ainda requer senha, a ativação, a recusa e a
  reconciliação. Fechar nomes e códigos de saída junto às fixtures e aos
  exemplos. Associar o diagnóstico à etapa e à ação de retomada.
  O guia manual usa os mesmos assets e operações protegidas. Reservar
  entradas de fixture para testes e preservar a verificação de seu
  bundle, mesmo usando arquivo local. Exibir etapa antes de download,
  pull e espera de saúde. Distinguir instalação preparada aguardando
  senha, saudável, recusada, recuperada e pendente de reconciliação.
  **Executado em 12/12.** Os nomes, os estados e os códigos ficaram no
  bootstrap e nos exemplos do bundle v1. `--inspect` verifica o arquivo
  local e consulta o Engine sem claim nem payload. Evidência em
  [Fase 2 — Modos do instalador](#fase-2--modos-do-instalador--2026-12-12).

### Compose, Engine e estado

- [x] Entregar um Compose de distribuição derivado de
  [docker-compose.yml](../../../docker-compose.yml) e do
  [overlay D-6](../../../../positronic-bean-IaC/compose/percival.deploy.yml).
  Fixar gateway e CLI à mesma referência `tag@sha256:…` e
  `platform: linux/amd64`. Usar mount bind em formato longo com
  `create_host_path: false`, portas `127.0.0.1:18790` e
  `127.0.0.1:8765`, `init: true`, raiz somente leitura, tmpfs e
  `no-new-privileges`. Preservar o comando `gateway`,
  `PERCIVAL_DOCKER_GATEWAY_HOST=0.0.0.0` para a escuta interna e os 60 s
  de parada graciosa. O CLI fica em perfil explícito, com execução pontual e
  sem portas, healthcheck ou restart. Fixar usuário não root nos dois
  serviços, pois o caminho root de `entrypoint.sh` tenta aplicar `chown`
  recursivo no estado antes de reduzir privilégios. Aplicar no gateway
  `mem_limit: 2048m` e `memswap_limit: 2560m` e conferir os limites efetivos
  no Engine.
  Usar projeto, arquivo e ambiente explícitos. Validar
  `docker compose config --quiet` e a saída JSON antes de pull/up,
  reaproveitando as regras de
  [check_compose_contract.py](../../../scripts/check_compose_contract.py) nos
  testes de integração. Na validação do instalador, exigir os dois serviços
  previstos e conferir digest, plataforma, usuário, portas, mounts,
  privilégios e ausência de `build:` e socket Docker. Depois do pull
  explícito, usar comandos que impeçam build ou pull implícito na ativação.
  Exercitar caminho com espaços, drive e barras no Windows e interferência
  de `.env`, `COMPOSE_*` e `DOCKER_DEFAULT_PLATFORM`.
  A política de Engine do core deve sustentar o acesso exclusivo pelo
  loopback. A Docker documenta alcance a partir do mesmo segmento de rede
  em versões anteriores à 28.0.0. Registrar a versão e o backend aceitos
  para o core e provar o limite de rede no ensaio Linux. O gate 27.x de
  compatibilidade do broker continua no Plano 04.
  [Entrypoint](../../../entrypoint.sh) · [Publicação de portas no Docker](https://docs.docker.com/engine/network/port-publishing/)
  **Executado em 12/12.** A receita fica no bootstrap, validada com
  `docker compose config` antes do pull, e o ensaio Linux provou o limite
  de loopback no Engine 29.10.1. Evidência em
  [Fase 2 — Compose de distribuição](#fase-2--compose-de-distribuição--2026-12-12).
- [x] Resolver e fixar contexto, endpoint local e Engine ID desde a
  primeira leitura até a última operação, inclusive no payload e na
  recuperação. Passar a mesma seleção explícita ao Compose e ao preflight,
  inclusive para a inspeção e liberação do writer. Conferir a identidade
  antes da primeira mutação, na retomada e antes de aceitar prontidão ou
  remover recursos. Resolver o contexto com uma consulta e aceitar apenas
  transportes locais comprovados para o host, como socket Unix e named pipe
  do Windows. Recusar endpoint remoto, troca de Engine, conflitos com
  `DOCKER_HOST`/`DOCKER_CONTEXT` e backend Windows containers. Preservar
  o contexto global. No ensaio, o Engine descartável expõe um socket Unix no
  host e monta o HOME de ensaio no mesmo caminho dentro do container, para que
  o bind resolvido pelo Engine interno seja o mesmo diretório que o host
  enxerga. O mesmo fixture precisa expor o gateway interno nas portas
  canônicas do loopback do host, para que a verificação de saúde seja feita no
  host sem alterar o Compose de distribuição; o mecanismo é escolhido nesta
  fase.
  **Executado em 12/12.** A seleção local fica fixa no bootstrap e no
  preflight. O ensaio usa `--expose-loopback` no fixture descartável.
  Evidência em
  [Fase 2 — Contexto e endpoint do Engine](#fase-2--contexto-e-endpoint-do-engine--2026-12-12).
- [x] Testar os quatro avisos do Plano 02 (CLI ausente, daemon inacessível,
  containers que não são Linux e Compose v2 ausente) em pt-BR, inglês e
  espanhol, incluindo a precedência de `LC_ALL`, `LC_MESSAGES`, `LANG`,
  `$PSUICulture` no Windows e os fallbacks previstos. Conferir ausência de
  pull, claim e escrita em cada recusa.
- [x] Para Apple Silicon, enviar a plataforma OCI explicitamente e
  validar uma execução curta do CLI da imagem, sem bind
  de estado, antes de inicializar dados. Erro de emulação ou de
  compartilhamento orienta o usuário a revisar o Docker Desktop.
- [x] Corrigir o preflight compartilhado que usa a reserva
  `pblabs-installation-claim-v1` e o writer
  `pblabs-installation-writer-v1` do
  [preflight](../../../../positronic-bean-IaC/docs/preflight.md). Serializar
  criação e validação do claim e alterações de estado sob exclusão.
  Usar o ID retornado na criação e validar nome e labels, incluindo
  Engine e instalação, antes do payload. Tratar falha de consulta
  separadamente de ausência e recusar mais de um ID para o mesmo nome.
  A criação de rede por nome, mesmo seguida de inspeção, carece de uma
  garantia de exclusão para essa sequência. Validar um mecanismo de
  aquisição atômica no Engine e ajustar o contrato compartilhado antes
  de liberar o percurso caso a rede sozinha não ofereça essa garantia.
  Manter o bootstrap v1 e os demais consumidores sob a mesma exclusão.
  [Comportamento de nomes de redes no Docker Engine](https://docs.docker.com/reference/cli/docker/network/create/)
  **Executado em 12/12.** A criação de rede por nome é a única etapa atômica
  que o Engine oferece, e ela passou a ser a aquisição do writer: o claim é
  resolvido com a exclusão já tomada, validado pelo ID que o Engine devolveu
  (nome, owner, instalação e Engine ID) e o writer é removido pelo ID que
  este processo criou. O contrato compartilhado foi reescrito. Evidência em
  [Fase 2 — Exclusão do preflight](#fase-2--exclusão-do-preflight--2026-12-12).
- [x] Exercitar duas invocações sincronizadas em Engine descartável, com o
  mesmo ID e com IDs distintos. Exigir que apenas uma alcance o trecho
  protegido. Testar erro de inspeção e interrupção, inclusive com filho
  ativo, e liberar apenas o ID próprio depois que o escritor encerrar.
  Preservar claim e identidade após interrupção. Atualizar o runbook com
  as provas necessárias para intervenção sobre um writer residual.
  **Executado em 12/12.** O comando protegido agora termina antes de o writer
  ser liberado, e o runbook de writer residual está no contrato compartilhado.
  Evidência em
  [Fase 2 — Interrupção, inspeção e runbook](#fase-2--interrupção-inspeção-e-runbook--2026-12-12).
- [x] Fixar o local e o formato do registro privado da instalação na IaC.
  Associar o ID estável ao Engine, projeto e caminho absoluto de estado.
  Persistir a identidade inicial de forma retomável antes de reservar
  permanentemente o daemon. Conferir claim, portas, labels e mounts
  existentes e detectar outro escritor, inclusive instalação via checkout.
  Se já houver estado sem vínculo comprovado, preservar os dados e
  indicar reconciliação. Na instalação nova, criar `~/.percival` sob
  exclusão e provar leitura e escrita por meio do mesmo bind e usuário
  efetivo da composição. No Linux usar o UID/GID da conta e verificar
  permissões. No Docker Desktop testar o bind real, com o caminho nativo
  da conta, e as proteções efetivas do sistema de arquivos. Manter
  `~/.nanobot` fora do fluxo de instalação.
  **Executado em 12/12.** O local e o formato estão fixados em
  [installation-record.md](../../../../positronic-bean-IaC/docs/installation-record.md),
  o registro é criado antes do claim e a preparação do estado roda sob a
  exclusão do preflight. Evidência em
  [Fase 2 — Registro privado e preparação do estado](#fase-2--registro-privado-e-preparação-do-estado--2026-12-12).
- [x] Com os escritores parados, executar `onboard` somente quando faltar
  `config.json` em estado novo ou reconhecido como inicialização incompleta.
  Em configuração existente, a CLI pode oferecer sobrescrita e `--refresh`
  grava o arquivo. Usar a validação do produto para recusar configuração
  inválida e orientar reconciliação, sem chamar o onboard de rotina na
  reexecução. Provar que a preparação cria o workspace no bind esperado e
  que repetir a mesma versão preserva a configuração e o verificador. A
  CLI grava `config.json` antes de sincronizar os templates do workspace.
  Ensaiar a interrupção nesse intervalo e definir uma retomada que conclua
  o workspace incompleto dentro do mesmo estado reconhecido e preserve a
  configuração já gravada.
  [Onboard](../../../nanobot/cli/commands.py) · [Configuração](../../../nanobot/config/loader.py)
  **Executado em 12/12.** O stage protegido roda `onboard` só quando falta
  `config.json` e, com configuração existente, a retomada do produto
  `nanobot workspace sync`, que valida com o loader e nunca reescreve
  `config.json`; configuração recusada vira reconciliação com saída 11.
  Evidência em
  [Fase 2 — Inicialização do estado e retomada](#fase-2--inicialização-do-estado-e-retomada--2026-12-12).
- [x] Acrescentar uma saída estável para automação, por exemplo
  `nanobot auth status --json`, com os resultados ausente, utilizável e
  inutilizável. Reusar `AccessCredential.is_usable()` e manter o texto e
  a saída padrão da CLI para seus consumidores atuais. Testar os três
  estados pelo CLI da imagem, incluindo arquivo corrompido e recusa de
  sobrescrita.
  [CLI de auth](../../../nanobot/cli/auth.py) · [Teste de verificador corrompido](../../../tests/access/test_credential.py)
  **Executado em 12/12.** `nanobot auth status --json` imprime uma linha com
  `state` (`absent`, `usable`, `unusable`) e o caminho do verificador,
  classificado por `AccessCredential.is_usable()`, com saída 0 e sem mudar o
  texto padrão. Evidência em
  [Fase 2 — Saída estável da credencial](#fase-2--saída-estável-da-credencial--2026-12-12).
- [x] Chamar `docker compose run --rm nanobot-cli auth init`
  apenas com ausência confirmada e TTY de ponta a ponta. Exercitar o prompt
  sem eco com entrada sintética e preservar o terminal do usuário em Bash
  e PowerShell. Senhas ficam fora de flags, subprocessos com captura e logs.
  Rodar novamente a inspeção após o init. Com senha ainda ausente e sem
  terminal, devolver a preparação com o comando de retomada pelo instalador
  protegido. Com verificador inutilizável, orientar reconciliação sem
  substituição automática. Iniciar o gateway somente com verificador utilizável.
  **Executado em 12/12.** O gate da credencial roda dentro do stage
  protegido: a inspeção vem primeiro, o prompt só acontece com a ausência
  confirmada e com terminal, a inspeção roda de novo depois do prompt e o
  gateway só sobe com o verificador utilizável. Evidência em
  [Fase 2 — Gate da credencial](#fase-2--gate-da-credencial--2026-12-12).
- [x] Correlacionar projeto, container, image ID/digest, mount e bind
  de porta no Engine escolhido. Consultar `GET /health` diretamente no
  loopback do host, sem proxy, com tempo limite e novas tentativas durante
  o startup. Exigir 200, `ready: true`, `websocket: "running"` e resposta
  da WebUI na porta `8765`. Provar recusa de 503, 200 com WebSocket
  desativado e 200 de um serviço alheio. Ao repetir o mesmo digest, um
  gateway saudável com a identidade esperada segue ativo e o instalador
  devolve a URL. A verificação de login pertence ao ensaio da Fase 1.
  **Executado em 12/12.** O gate da saúde roda dentro do stage protegido,
  depois do `compose up` e antes do payload: a correlação do publicador da
  porta vem antes da leitura da resposta, e a recusa de 503, de 200 sem o
  canal WebSocket e de um serviço alheio foi provada no mesmo Engine.
  Evidência em
  [Fase 2 — Gate da saúde](#fase-2--gate-da-saúde--2026-12-12).
- [x] Definir e versionar a estrutura de `deployment.lock` na IaC e
  gravá-lo por substituição atômica após a prontidão esperada, sob a mesma
  exclusão. Registrar versão, SHA do produto, referência OCI, digest do
  manifesto, image ID, plataforma OCI, SO do host, Engine ID, ID de
  instalação, projeto e caminho de estado. Manter o último registro
  saudável até concluir uma nova ativação. Guardar separadamente, em
  arquivo privado e com atualização atômica, as informações mínimas para
  reconciliar uma tentativa em andamento. Conservar a referência e o
  Compose anterior validado fora da área temporária do bootstrap. Testar
  escrita interrompida no registro e permissão de escrita negada. Logs
  operacionais ficam em local privado e omitem credenciais, conteúdo de
  configuração e sessões. `capabilities.lock` pertence ao MCP Manager.
  **Executado em 12/12.** O schema `pblabs-deployment-lock/v1` está fixado
  em
  [deployment-lock.md](../../../../positronic-bean-IaC/docs/deployment-lock.md);
  o lock é gravado pelo stage protegido depois da prontidão provada, a
  tentativa em andamento fica em arquivo privado e separado, o Compose
  validado sai da área temporária do bootstrap e o log operacional não leva
  credencial, configuração nem sessão. Evidência em
  [Fase 2 — Registro do deployment](#fase-2--registro-do-deployment--2026-12-12).

## Fase 3 — Ensaiar reexecução, falha e recuperação

**Revisão em andamento, 2026-12-13:** os resultados abaixo são históricos,
não comprovam os critérios completos. Em especial, a troca e o backup foram
orquestrados pelo harness, não pelo instalador; a classificação de
compatibilidade comparou apenas major/minor. A retomada não implementava
reconciliação das identidades antes de sobrescrever a tentativa. A recuperação
automática tampouco estava implementada. Ver
[revisão da Fase 3](#fase-3--revisão-dos-ensaios--2026-12-13).

**Primeira task refeita em 13/12** com a candidata `0.2.1-614298e`,
construída e qualificada a partir do `main` por decisão de Bill; ver
[Fase 3 — Candidata do main e primeira task](#fase-3--candidata-do-main-e-primeira-task--2026-12-13).
A segunda, a terceira, a quarta, a quinta e a sexta tasks rodaram pelo
instalador, no Engine descartável, com a candidata `0.2.1-921caf9`: a troca
com backup, a ativação do alvo, a injeção das falhas com a retomada, a
recuperação de A depois da falha de B e a operação do core. As seis tasks da
Fase 3 têm ensaio no Engine descartável.

- [x] Usar duas candidatas identificadas no Linux. Instalar A em estado
  descartável, abrir a WebUI, autenticar, gravar dados de teste, reiniciar e
  repetir A. Usar registro e verificador existentes na reexecução.
  **Executado em 13/12 com a candidata `0.2.1-614298e`.** As duas candidatas
  identificadas por digest são A `0.2.1-614298e` e B `0.2.1-06f705a`. A foi
  instalada em estado descartável, a WebUI foi aberta e autenticada, a sessão
  descartável recebeu a mensagem de teste respondida pelo fixture sintético, o
  gateway foi reiniciado, a sessão e a mensagem sobreviveram, e A foi instalada
  de novo sem novo pedido de senha, com `init=sync`, verificador reaproveitado
  byte a byte, container não recriado e `config.json` não reescrito: 54
  verificações, 0 falhas. A candidata preservada `0.2.1-fc0fa46` continua não
  instalável pela IaC atual; por decisão de Bill a candidata do ensaio passou a
  ser construída do `main`. Evidência em
  [Fase 3 — Candidata do main e primeira task](#fase-3--candidata-do-main-e-primeira-task--2026-12-13).
- [x] Validar e adquirir B antes de interromper A. Registrar a intenção de
  troca sob exclusão, conservar o Compose e o digest anteriores e
  reconciliar trabalho ativo antes de parar os escritores do estado.
  Classificar a compatibilidade. Quando B puder alterar dados de forma
  incompatível, criar backup consistente antes de iniciar B, com os
  escritores parados. Incluir configuração, verificador, sessões e workspace
  e os dados persistentes que o ensaio usar. Conferir integridade e
  permissões do backup e documentar a restauração com o digest anterior.
  **Executado em 13/12 pelo instalador, com a candidata `0.2.1-921caf9`.**
  O instalador lê o contrato de estado da imagem alvo antes de parar A,
  classifica a troca por contrato, registra a intenção sob a exclusão do
  preflight, reconcilia a tentativa pendente, para os escritores, faz o
  backup verificado por digest e por modo e escreve a nota de restauração com
  o digest anterior. O ensaio no Engine descartável fez 56 verificações sem
  falha; a ambiguidade da reconciliação é coberta por fixture, não por
  ensaio. Evidência em
  [Fase 3 — Segunda task pelo instalador](#fase-3--segunda-task-pelo-instalador--2026-12-13).
  O registro de 13/12 pelo harness continua válido como histórico e não é
  prova do instalador.
- [x] Ativar B e verificar dados, porta e identidade após a troca. O
  ensaio entre tags públicas fica para a segunda versão publicada.
  **Executado em 13/12 pelo instalador, com a candidata `0.2.1-921caf9`.**
  O instalador ativa o alvo e prova a ativação antes de substituir o
  registro saudável: a identidade do gateway que respondeu, as duas portas
  publicadas e os dados duráveis do estado. O ensaio no Engine descartável
  fez 62 verificações sem falha; a ativação, os dados, as duas portas e a
  correlação da identidade passaram, e o Compose da geração anterior ficou
  preservado. Evidência em
  [Fase 3 — Terceira task pelo instalador](#fase-3--terceira-task-pelo-instalador--2026-12-13).
  O registro de 13/12 pelo harness continua válido como histórico e não é
  prova do instalador. O ensaio entre tags públicas continua para a segunda
  versão publicada.
- [x] Injetar falha de pull, porta ocupada (com listener descartável nas
  portas canônicas, já que o Percival vivo foi autorizado a ser removido),
  health incorreto, concorrência e interrupções após preparar o estado e após
  subir B antes de gravar o lock. Em cada caso, conferir o último lock saudável
  e se houve alteração de dados. Na retomada comparar claim, writer, projeto,
  Compose, imagem, mounts, container e registro de tentativa. Com B saudável e
  identidade confirmada, testar a conclusão do registro.
  **Executado em 13/12 pelo instalador, com a candidata `0.2.1-921caf9`.**
  O stage compara a tentativa que está no disco com a instalação viva antes de
  tocar em qualquer coisa: a própria tentativa, o claim, o writer, o projeto, a
  geração do Compose, a imagem, os mounts e o container. Uma divergência
  recusa a operação e preserva a tentativa, o registro saudável e o estado; uma
  tentativa compatível é adotada, sem sobrescrever o que ela registra; e, com o
  alvo no ar e a identidade conferida, a retomada prova a ativação de novo e
  conclui o registro. O ensaio no Engine descartável fez 81 verificações sem
  falha. Evidência em
  [Fase 3 — Quarta task pelo instalador](#fase-3--quarta-task-pelo-instalador--2026-12-13).
  O registro de 13/12 pelo harness continua válido como histórico e não é
  prova do instalador. O ensaio entre tags públicas continua para a segunda
  versão publicada.
- [x] Em caso de falha de B, restaurar
  A com o estado compatível ou restaurar A e o backup juntos. Conferir
  após a recuperação o digest, a saúde, o login e a mesma sessão
  descartável. Se a recuperação falhar ou a identidade for ambígua,
  preservar os artefatos e indicar a intervenção exigida pelo runbook.
  **Executado em 13/12 pelo instalador, com a candidata `0.2.1-921caf9`.**
  A recuperação é uma operação do instalador, `--operation recover`, e roda
  no stage protegido: ela prova a identidade contra o registro saudável e a
  tentativa, decide pela evidência se o estado vivo é ainda compatível,
  para os escritores, repõe o backup quando um arquivo durável foi perdido
  ou quando o alvo falho declarou um schema de estado maior, reativa A pela
  geração de Compose preservada, prova a credencial e a saúde, regrava o
  registro com o container novo e limpa a tentativa. A identidade ambígua
  recusa: a tentativa, o registro, o backup e o estado ficam preservados e o
  operador recebe o runbook. O ensaio no Engine descartável fez 78
  verificações sem falha. Evidência em
  [Fase 3 — Quinta task pelo instalador](#fase-3--quinta-task-pelo-instalador--2026-12-13).
  O rollback automático da troca continua aberto: a restauração é uma
  operação explícita do operador, e não um passo do `update`.
- [x] Testar a operação de parar ou retirar somente os recursos do core no
  projeto identificado, incluindo recusa diante de labels divergentes.
  Preservar `~/.percival`, a referência de recuperação e o claim por
  padrão. A liberação do claim segue o runbook do preflight. Procedimento
  manual e operação automatizada usam as mesmas verificações de identidade.
  Exercitar falhas pelo instalador, além das fixtures do produto e da IaC.
  **Executado em 13/12 pelo instalador, com a candidata `0.2.1-921caf9`.** O
  stop e o remove rodaram no Engine descartável sobre o projeto identificado,
  com quatro recusas reais por label divergente, o procedimento manual
  provando os mesmos fatos e as falhas produzidas pelo instalador: um run vivo
  que segura a exclusão do preflight, um run interrompido que deixa tentativa
  e writer residual, e uma recuperação pedida sobre um core removido. O
  ensaio fez 209 verificações sem falha e encontrou um defeito real, corrigido
  na IaC em `6f76a6f`: a operação parava o core com um run do instalador vivo
  e sem tentativa registrada. Evidência em
  [Fase 3 — Sexta task pelo instalador](#fase-3--sexta-task-pelo-instalador--2026-12-13).

## Fase 3.1 — Implementar na IaC o ciclo de vida que a Fase 3 exige

**Por que esta fase existe**

A Fase 3 exercita troca, falha e recuperação, e o instalador não tem esses
caminhos. As três recusas são explícitas no código da IaC:

| Capacidade | Recusa atual | Onde |
|---|---|---|
| Troca | `switching images is not yet supported safely; the existing deployment and state were preserved` | `scripts/installation_record.py:837` |
| Retomada | `an activation attempt is already recorded; preserve it and reconcile the installation before retrying`, recusa cega que não compara identidades | `scripts/installation_record.py:826` |
| Recuperação | `automatic recovery is not implemented; preserve the deployment and attempt records and follow the recovery procedure manually` | `scripts/install_bootstrap.py:566` |

As três estavam na IaC em `356b114`, e a linha citada é a da mensagem de recusa
naquele commit. A [T8](#fase-31--t8-a-contenção-356b114-revisada-item-a-item--2026-12-13)
revisou o diff item a item: as três mensagens saíram porque o caminho real
existe e o ensaio correspondente está verde; a recusa de registro inválido e
a recusa de uma saída 0 sem a prova da operação permanecem.
As operações `update` e `recover` já são aceitas em `OPERATIONS`
(`scripts/install_bootstrap.py:105`): `update` percorre o mesmo caminho da
instalação e é recusado no stage protegido, e `recover` é recusado antes de
qualquer pull. O que falta é o caminho seguro, não a opção.

O backup e a orquestração do ensaio de troca de 13/12 vivem no harness
(`.worktrees/iac-phase3/items_1_3.py` e `items_4_6.py`), não no instalador; a
primeira task, refeita no mesmo dia, rodou pelo instalador com
`.worktrees/iac-phase3b/item1.py`. A
[revisão da Fase 3](#fase-3--revisão-dos-ensaios--2026-12-13) já havia
registrado que o harness não prova o instalador. Esta fase fecha a lacuna na
IaC. A candidata `0.2.1-614298e` continua válida como alvo A do que já foi
executado e não muda por causa desta fase; o ensaio da Fase 3.1 usa como A a
candidata nova de T12, porque só ela publica o contrato de estado.

**Decisões registradas em 13/12**

| Decisão | Escolha de Bill | Consequência |
|---|---|---|
| Compatibilidade de dados | o produto declara o contrato do estado | uma imagem que não publica o contrato não pode ser trocada; a classificação nunca é major/minor |
| Recuperação | automática, com backup e verificação | o instalador restaura e reativa sozinho; identidade ambígua recusa e preserva os artefatos |
| Backups | diretório privado, mantendo só o último | `~/.config/pblabs/percival/backups/<digest>/`; as demais gerações são podadas |

**Ordem de execução.** T1 → T2 → T3 → T4 → T5 → T6 → T7 → T8 → T9 → T10 →
T11. T12 depende só de T1 e pode correr em paralelo de T2 a T10. T13 fecha o
registro e o commit. Cada task entrega código, uma prova e um registro; a
task seguinte só começa quando a anterior está verde.

- [x] **T1 — Produto: o contrato de estado.** Um módulo próprio declara o
  contrato, e o CLI expõe `nanobot state contract --json`. O contrato
  nomeia a versão do schema do estado, os schemas que a imagem lê e escreve,
  as áreas duráveis do diretório de estado e os caminhos voláteis que um
  backup não carrega.
  **Invariante:** ler o contrato não toca o diretório de estado, não lê a
  configuração e não cria diretório algum; a saída é uma linha JSON estável.
  **Prova:** testes que afirmam o contrato e que o comando não cria
  `~/.percival`; `ruff`, `basedpyright` e `pytest` no SHA do commit.
- [x] **T2 — IaC: ler e classificar o contrato.** `scripts/state_contract.py`
  pergunta o contrato à imagem alvo pelo CLI dela, pela mesma receita com que o
  instalador já prova o CLI da imagem (`distribution_compose.probe_cli`),
  valida o formato e classifica a troca: `initial`, `compatible`, `upgrade`,
  `downgrade` ou `incompatible`. Uma imagem que não publica o contrato não é
  classificada: a troca é recusada antes, por decisão de 13/12.
  **Invariante:** a classificação vem da imagem alvo; `downgrade` e
  `incompatible` são recusados, porque um deles perde dados e o outro não
  consegue lê-los. O alvo só é compatível quando lê cada versão que a imagem
  atual escreve: uma interseção parcial é `incompatible`. Um schema declarado
  duas vezes no mesmo contrato é recusado, porque a segunda entrada apagaria
  a primeira.
  **Prova:** fixtures da IaC para cada classificação, para a imagem que não
  publica contrato, para o overlap parcial de versões e para o schema
  duplicado. A primeira implementação comparava por interseção e colapsava
  nomes repetidos; a correção de 13/12 está no
  [registro da revisão](#fase-31--revisão-da-classificação-e-da-ativação--2026-12-13).
- [x] **T3 — IaC: identidade compartilhada e reconciliação.**
  `scripts/lifecycle.py` recebe de `core_service.py` a prova de identidade
  — registro da instalação contra registro do deployment, Engine conferido,
  containers do projeto contra os labels e o bind do estado — e acrescenta
  `stop_writers` e `reconcile`. A reconciliação devolve `concluded`
  (a tentativa descreve o deployment que está no ar), `resumable` (nada
  contradiz a tentativa; ela é obsoleta e a operação continua) ou
  `ambiguous` (nomeia cada divergência). `core_service.py` passa a delegar,
  para que o procedimento manual e a operação automatizada usem as mesmas
  verificações.
  **Invariante:** a reconciliação nunca escolhe entre dois deployments; a
  ambiguidade recusa, preserva os registros e aponta o runbook.
  **Prova:** fixtures da IaC para os três resultados e para cada divergência
  — `installation_id`, `engine_id`, `project`, `state_path` e o digest
  em execução.
  **Concluída em 13/12.** A prova de identidade passou a viver em
  `scripts/lifecycle.py` e `core_service.py` só delega: as mensagens de recusa
  não mudaram e `stop_writers` deixou de importar `core_service`. `reconcile()`
  lê a tentativa em disco e a compara com a instalação viva; `concluded` passou
  a exigir o deployment no ar, e não apenas o registro saudável nomeando o alvo
  da tentativa, e o item da imagem nomeia o digest em execução. A ambiguidade
  preserva os registros e a recusa do stage nomeia `docs/recovery.md`.
  Evidência em
  [Fase 3.1 — T3](#fase-31--t3-identidade-compartilhada-e-reconciliação--2026-12-13).
- [x] **T4 — IaC: backup e restauração do estado.**
  `scripts/state_backup.py` copia o estado com os escritores parados e grava
  um manifesto com o SHA-256 e o modo de cada arquivo; `restore()` repõe o
  estado e confere o manifesto; `note()` escreve a nota de restauração
  citando o digest anterior; `prune()` mantém apenas o último backup. O
  escopo vem do contrato da imagem em uso: tudo do diretório de estado, exceto
  os caminhos voláteis declarados.
  **Invariante:** o backup fica no diretório privado e nunca dentro do estado
  que ele restaura; a restauração acontece com o processo que reescreve o
  `config.json` parado — o ensaio de 13/12 mostrou que restaurar o arquivo com
  o gateway no ar não basta.
  **Prova:** fixtures que comparam origem e cópia por digest e por modo, e que
  provam que a nota cita o digest anterior.
- [x] **T5 — IaC: o registro do deployment com o contrato.**
  **Concluída em 13/12.** O lock registra `state_schema` e `state_contract` a
  partir do contrato publicado da imagem em uso, e recusa um contrato que não
  é o publicado, um schema que não é inteiro positivo e um schema sem o seu
  contrato. A tentativa registra o digest do alvo, a classificação e o caminho
  do backup, e recusa um alvo que não é digest e uma classificação que o
  contrato não define. `backups/` mantém apenas o último backup e só remove
  gerações de backup; as gerações de Compose continuam guardando a atual e a
  anterior.
  `deployment_lock.py` passa a registrar o `state_schema` e o contrato
  publicado da imagem em uso; a tentativa passa a registrar o digest do alvo,
  a classificação e o caminho do backup; `backups/` entra em
  `~/.config/pblabs/percival/backups/` e mantém apenas o último backup, enquanto
  as gerações de Compose continuam guardando a atual e a anterior, como
  `prune_generations` faz hoje.
  **Invariante:** o lock healthy continua substituído por escrita atômica e
  sobrevive a uma recusa.
  **Prova:** as fixtures existentes do lock, mais as do contrato e da
  tentativa.
- [x] **T6 — IaC: o caminho seguro da operação `update`, com rollback.**
  **Concluída em 13/12.** A sequência segura do `update` existia e foi
  ensaiada: lock healthy obrigatório → contrato do alvo e classificação →
  intenção de troca registrada sob a exclusão → escritores parados → backup
  verificado e nota de restauração → gateway com B → gate de saúde → lock
  novo, preservando a geração anterior do Compose → poda do backup. O que
  faltava era o rollback automático, e ele existe agora: a falha depois da
  parada dos escritores dispara o rollback dentro da própria operação, sob a
  mesma exclusão. `scripts/recovery.py` passou a ser dono do passo — ele para
  os escritores, repõe o backup que a troca tomou com os escritores parados,
  reativa o deployment anterior pela geração de Compose preservada, prova a
  saúde, regrava o lock saudável com o container que está no ar e limpa a
  tentativa. `scripts/installation_record.py` acompanha o progresso da troca e
  dispara o rollback. Um rollback que prova o deployment anterior reporta a
  falha do `update` — a instalação continua rodando o deployment anterior —, e
  um rollback que não prova preserva os artefatos e responde
  `reconciliation`, cuja ação manda rerodar `--operation recover`; nenhum
  resultado novo entrou sem fixture.
  **Invariante:** o swap nunca começa sem que B esteja adquirido e classificado
  por contrato, e nunca para A antes de o backup estar verificado em disco. A
  prova de ativação recusa um gateway sem id de container e um gateway cujo
  digest não é o do alvo, inclusive quando o digest vem vazio.
  **Prova:** fixtures da IaC e os ensaios da segunda e da terceira tasks da
  Fase 3. Evidência em
  [Fase 3.1 — T6](#fase-31--t6-o-caminho-seguro-da-operação-update-com-rollback--2026-12-13).
- [x] **T7 — IaC: a operação `recover`.** A operação já é aceita e hoje é
  recusada antes do pull; a task implementa o caminho:
  `percival-install --operation recover` prova a identidade, encontra o
  deployment healthy anterior pela tentativa ou pelo lock, para os escritores,
  repõe o backup quando existe, reativa A pela geração de Compose
  preservada, verifica a saúde e a credencial, regrava o lock e limpa a
  tentativa.
  **Invariante:** uma identidade ambígua recusa, preserva os artefatos e
  aponta a intervenção do runbook; a recuperação nunca reporta sucesso sem
  a saúde provada.
  **Prova:** fixtures da IaC e o ensaio da quinta task da Fase 3.
  **Concluída em 13/12.** `scripts/recovery.py` implementa o caminho e o stage
  protegido o executa; `docs/recovery.md` é o runbook que a recusa nomeia. A
  decisão entre o estado compatível e a restauração do backup vem da
  evidência — a comparação com o manifesto do backup e a classificação do
  contrato —, e não da escolha do operador. A recuperação não faz pull e não
  executa o payload do bundle. As fixtures cobrem a comparação de identidade,
  as três recusas, a decisão do estado, os dois caminhos de sucesso, a imagem
  ausente e a geração de Compose ausente; o ensaio da quinta task da Fase 3
  rodou no Engine descartável, com 78 verificações sem falha.
- [x] **T8 — IaC: substituir a contenção `356b114`.** As recusas
  provisórias saem só onde o caminho real existe, e cada uma sai com o
  ensaio correspondente verde; o resto da contenção permanece.
  **Invariante:** nenhuma recusa é removida por leitura de código.
  **Prova:** o diff de `356b114` revisado item a item.
  **Concluída em 13/12.** As três mensagens provisórias já tinham saído nos
  commits do caminho real. A revisão não removeu mais nenhuma recusa. Evidência
  em [Fase 3.1 — T8](#fase-31--t8-a-contenção-356b114-revisada-item-a-item--2026-12-13).
- [x] **T9 — IaC: as fixtures.**
  **Parcial em 13/12.** Os módulos novos têm fixtures próprias
  (`test_state_contract.py`, `test_state_backup.py`, `test_lifecycle.py`,
  `test_recovery.py`, `test_activation.py`) e a suíte da IaC, na T6, fechou
  com 326 testes, 10 pulados (`pwsh`), e os assets em `--check`. A revisão
  do mesmo dia acrescentou as fixtures do overlap parcial, do schema
  duplicado, do digest ausente e do container sem id. Cada recusa e cada
  caminho de sucesso das tasks T2 a T7 ganha fixture própria, e a suíte da
  IaC fica verde com o gerador de assets em `--check`.
  **Prova:** a saída da suíte e da verificação de assets.
  **Concluída em 13/12.** A recusa que faltava no stage era a classificação
  `incompatible`: o alvo que não lê cada versão escrita é recusado antes de
  parar A, sem backup e sem tentativa. A suíte `discover -s tests` fechou com
  331 testes, 10 pulados (`pwsh`), exit 0, e `scripts/build_install_assets.py
  --check` conferiu os assets.
- [x] **T10 — IaC: os contratos documentados.** `docs/state-contract.md`,
  `docs/lifecycle.md` e `docs/state-backup.md` descrevem o contrato do
  estado, a reconciliação, o backup e a recuperação; o índice
  `docs/README.md` passa a citá-los, e o runbook da recuperação entra onde
  o operador o encontra.
  **Prova:** revisão de consistência de links e `git diff --check`.
  **Parcial em 13/12.** O runbook da recuperação existe, em
  `docs/recovery.md` da IaC, e o índice `docs/README.md` o cita; ele descreve
  o procedimento manual que a recusa da recuperação exige. Os três contratos
  de `docs/state-contract.md`, `docs/lifecycle.md` e `docs/state-backup.md`
  continuam pendentes.
  **Concluída em 13/12.** Os três contratos existem e o índice os cita junto
  do runbook. Os links relativos desses quatro documentos e do índice
  resolvem, e `git diff --check` ficou limpo.
- [x] **T11 — O ensaio no Engine descartável.**
  **Concluída em 13/12.** A troca com backup, a ativação de B, a injeção das
  cinco falhas com a retomada, a recuperação de A e a operação do core
  rodaram pelo instalador, no Engine descartável, com a candidata
  `0.2.1-921caf9` como A e um artefato de ensaio com digest próprio como B.
  As seis tasks da Fase 3 rodam pelo instalador, não pelo harness.
  **Prova:** as contagens do ensaio, o Engine e os digests, registrados em
  uma seção própria do [Registro de execução](#registro-de-execução); o
  registro de 13/12 descreve o harness e não serve de prova.
- [x] **T12 — A candidata nova do produto.**
  **Parcial em 13/12.** A candidata `0.2.1-921caf9` foi construída do `main`
  com o contrato de estado e serviu de A no ensaio; a cadeia completa da
  Fase 1 (artefato transportável, auditoria de contexto, manifestos, SBOM,
  scan de release, gates do SHA e empacotamento) não foi refeita para ela. T1 muda o produto, e a
  candidata `0.2.1-614298e` não traz o contrato de estado. Uma candidata nova
  é construída do `main` e qualificada pela cadeia inteira da Fase 1 —
  build, artefato transportável, auditoria de contexto, manifestos, SBOM,
  scan de release, gates do SHA, empacotamento e ensaio de instalação —, e é
  ela que entra no ensaio como A.
  **Invariante:** nada é publicado; a aprovação da candidata exata continua
  sendo do operador.
  **Prova:** o registro de execução da Fase 1 da candidata nova.
  **Concluída em 13/12.** A candidata `percival-gateway:0.2.1-51c3375`, no SHA
  `51c3375482e927517ca21b217a24001b24e794c8`, passou pela cadeia da Fase 1.
  Nada foi publicado. Evidência em
  [Fase 3.1 — T12](#fase-31--t12-a-candidata-021-51c3375--2026-12-13).
- [x] **T13 — O registro e o commit.** O plano 10 e o plano da IaC recebem o
  registro das tasks executadas, com as provas, e os dois repositórios são
  commitados.
  **Concluída em 13/12.** O plano 10 registra T1 a T12. O plano 2 da IaC
  recebe a ficha da mesma candidata e dos commits da Fase 3.1. Os dois
  repositórios são commitados neste fechamento, sem push.

**O que esta fase não faz**

Não publica imagem, bundle ou release. Não toca o download do bundle nem a
atestação: o percurso ensaiado continua começando no guard de identidade do
instalador. Não migra `~/.nanobot` e não decide o layout do host. Nada roda
em Windows ou macOS reais.

## Fase 4 — Matriz e critérios de liberação

| Ambiente | O que executar | Evidência |
|---|---|---|
| Linux x86-64 com Engine descartável | `bash -n`, ShellCheck em container fixado por digest, verificação real do bundle, Compose renderizado, concorrência do preflight, instalação guiada e por flags, retomada para a senha, login, restart, reexecução e recuperação. Verificar usuário efetivo, limites e portas no Engine e acesso à WebUI pelo host, com [percival-disposable-env.sh](../../../scripts/percival-disposable-env.sh) e as portas canônicas do host, liberadas pela remoção autorizada do Percival vivo em 11/12. | Instalação do core de ponta a ponta. Na promoção, repetir o percurso guiado em conta limpa adquirindo script, bundle e imagem públicos. |
| Runner macOS arm64 | Bash do runner, `shasum -a 256`, Python e `gh`, propagação de argumentos e código de saída, caminhos com espaços, locale e chamadas Docker por fixture. Exercitar falhas de compartilhamento e de execução da plataforma simuladas. Validar os bytes dos assets candidatos. | Script e comportamento do adaptador de host exercitados no runner. |
| Runner Windows x64 | Parser e execução no PowerShell, `Get-FileHash`, Python e `gh` nativos, perfil com espaços, drives, `\` nos caminhos, código de saída e mensagens com Docker simulado. Validar os bytes dos assets candidatos e a detecção de restrições de política sem alterá-las. | Script e comportamento do adaptador de host exercitados no runner. |
| Mac Apple Silicon / Windows 11 x64 com Docker Desktop local disponível | Usar os scripts e hashes publicados em conta de usuário. Registrar arquitetura, versão e backend. No Mac, observar execução `linux/amd64` em emulação. No Windows, observar containers Linux e o backend escolhido. Exercitar download com as políticas padrão, bind real, login na WebUI, restart, reexecução e recuperação. | Homologação complementar por host e backend observado. |

Amarrar a matriz à versão dos scripts candidatos e executar o máximo possível
nos ambientes acessíveis. Se faltar um runner, executar as fixtures
portáveis e o parser ou shell em ambiente disponível e registrar a parte
pendente. Fixtures simulam Docker para verificar argumentos, retornos e
efeitos observáveis no host. Docker Desktop local é a prova de emulação,
bind efetivo e publicação de portas do host. A aprovação de Bill já permite
publicar os scripts com essa homologação complementar em aberto. Uma falha
confirmada que impeça o percurso oferecido ou comprometa integridade, dados
ou exclusão de escritores exige correção antes de publicar.
[Limitações dos runners macOS arm64](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#limitations-for-arm64-macos-runners) ·
[Docker Desktop em VM Windows](https://docs.docker.com/desktop/setup/vm-vdi/)

### Execução por ambiente

- [x] Completar a matriz Linux x86-64 em Engine descartável.
  **Concluída em 13/12** para o que este host executa, amarrada aos assets
  da IaC `819640e` e à candidata `0.2.1-51c3375`. O registro está em
  [Fase 4](#fase-4--matriz-no-linux-acessível--2026-12-13). A verificação
  de um bundle público e a recuperação entre esta candidata e outra imagem
  qualificada continuam nos critérios de promoção.
- [x] Executar os testes disponíveis do adaptador macOS arm64 e registrar a
  cobertura na ficha da tag.
  **Concluída em 13/12** como cobertura de fixture neste host. Não há runner
  `macos-15` nem Mac. A ficha nomeia o que ficou pendente.
- [x] Executar os testes disponíveis do adaptador Windows x64 e registrar a
  cobertura na ficha da tag.
  **Concluída em 13/12** como parser e fixtures neste host. Não há runner
  `windows-2025` nem `pwsh` no PATH. A ficha nomeia o que ficou pendente.
- [x] Completar a homologação complementar em Mac Apple Silicon com
  Docker Desktop local.
  **Fechada por decisão do operador em 2026-12-26.** Não houve ensaio. Esta
  máquina não é um Mac e não há sessão de Docker Desktop. O host não fica
  homologado e não ganha texto público de instalação.
- [x] Completar a homologação complementar em Windows 11 x64 com Docker
  Desktop local.
  **Fechada por decisão do operador em 2026-12-26.** Não houve ensaio. Esta
  máquina não é Windows 11 e não há sessão de Docker Desktop. O host não fica
  homologado e não ganha texto público de instalação.

### Critérios da candidata

Antes da promoção, conferir as seguintes provas.

- [x] Identidade da imagem, versão, plataforma, SBOM/scan e testes Linux
  aplicáveis sobre a candidata exata.
  **Concluída em 13/12** para `percival-gateway:0.2.1-51c3375`. A cadeia da
  Fase 1 está em [T12](#fase-31--t12-a-candidata-021-51c3375--2026-12-13); o
  ensaio da WebUI desta fase carregou o mesmo tar. `tests/test_state_contract.py`
  no `main` atual: 6 passed. A triagem linha a linha está em
  [Fechamento no Linux](#fechamento-no-linux--recuperação-percurso-público-e-triagem--2026-12-13).
- [x] Ambos os scripts empacotados, integridade conferida e fixtures
  executadas para procedência, preflight e recusas sem alterações. Registrar
  testes de cada host e a cobertura possível para aquela tag.
  **Concluída em 13/12.** `build_install_assets.py --check` limpo. Suíte da
  IaC: 331 testes, 10 pulados por ausência de `pwsh` no PATH. Hashes e a
  cobertura por host estão na ficha.
- [x] Recuperação Linux entre candidatas e instruções de uso, requisitos e
  limites coerentes com a matriz. Reservar texto de instalação pública para
  as plataformas com asset publicado.
  **Concluída em 13/12** para o par `0.2.1-51c3375` e `0.2.1-921caf9`. O
  registro está em
  [Fechamento no Linux](#fechamento-no-linux--recuperação-percurso-público-e-triagem--2026-12-13).
  Mac e Windows continuam sem texto de instalação pública.
- [x] Revisão B13 do histórico tornado público, descrição pública do
  repositório atualizada e `AGENTS.md` corrigido, com a decisão de
  publicação registrada. `AGENTS.md` foi atualizado em 11/12. O histórico
  foi conferido e a descrição foi trocada em 2026-12-26. As fichas
  `v0.2.2`, `v0.2.3` e `v0.2.4` já registram a aprovação daquelas
  candidatas. Esta caixa não transfere essa aprovação para a `v0.2.1` nem
  dispensa `CVE-2026-60002`.

No resumo da execução, relacionar cada falha testada ao ponto em que a
operação para. Hash, atestação ou dependência divergentes param antes de
pull, claim e gravação de estado. Falha de execução da plataforma após o
pull mantém a configuração e o registro saudável intactos. Falha após
começar a troca preserva o último `deployment.lock` saudável e deixa
evidência suficiente para retomar ou recuperar. Registrar o comando,
artefato, ambiente, resultado observado e a referência para a prova.

## Fase 5 — Promover os artefatos e habilitar a página

### Preparação de credenciais e identidade

Estas tarefas vêm antes da promoção e não publicam imagem, tag ou release.
As que envolvem credencial são do operador ou exigem autorização explícita
dele. As duas credenciais foram decididas em 11/12 e estão registradas como
tarefas do operador em
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4);
aqui fica o detalhe da execução na promoção.

- [x] **Docker Hub.** Login de `pbeanlabs` confirmado na máquina de ensaio
  em 12/12. Após a decisão de publicação que sucede o B13, verificar a permissão
  de push em `docker.io/pbeanlabs/percival` com uma tag descartável e removê-la
  em seguida. Ver o [registro do login](#credencial-do-docker-hub--2026-12-12) e
  o [destino canônico](../../releasing.md#docker-image-and-installation-bundle-registry).
  **Concluída em 13/12.** A tag `probe-discard-20261213` foi publicada e
  removida (HTTP 204). A tag da candidata ficou no registro.
- [x] **Token de API da conta dona.** Identidade e acessos de leitura
  validados com `GH_TOKEN` temporário. Ver o
  [registro da validação](#token-de-api-da-conta-dona--2026-12-12).
  Registrar a conta publicadora em
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry)
  ao executar a promoção.
- [x] **Segredos e ambiente protegido.** A rotina de publicação vive em
  `p-bean-labs/positronic-apps`, por decisão de Bill em 11/12; criar ali o
  ambiente protegido de release, com
  aprovação exigida e escopo mínimo, contendo as credenciais de push do
  Docker Hub e o token de atestação. Nenhum segredo entra em commit, log,
  plano ou conversa.
  **Pendente em 13/12.** `PUT` do ambiente `release` respondeu 403
  (`Must have admin rights to Repository`) para `bill-kopp-ai-dev`. Nenhum
  segredo foi gravado. A imagem foi publicada pela sessão `pbeanlabs` já
  autenticada nesta máquina, e a atestação usou o `GITHUB_TOKEN` do
  workflow. **Ambiente criado em 2026-12-26, sem credencial.** Bill criou
  `release` em `p-bean-labs/positronic-apps`, id `32208412359`. A tela
  mostrou nenhum segredo, nenhum revisor obrigatório, nenhum timer,
  **No restriction** em branches e tags, e o bypass de administrador
  marcado. A imutabilidade de release foi marcada em **Settings →
  General**. Nenhum segredo foi lido nem gravado. **Fechada por decisão do operador em 2026-12-26.** O ambiente vazio
  permanece. Nenhum segredo foi gravado e nenhum token de atestação foi
  criado. `.github/workflows/attest-bundle.yml` não declara
  `environment: release` e a atestação segue com `secrets.GITHUB_TOKEN`.
  A decisão adia a gravação da credencial até um workflow futuro nomear
  esse ambiente e os segredos que for ler. Não dispensa
  `CVE-2026-60002` e não autoriza publicação nova.
- [x] **Permissões de Actions.** Confirmar, com a conta dona, as permissões de
  workflow do repositório da rotina, a criação de tags e releases e a
  política de atestação. Hoje a API de permissões responde 403 para
  `bill-kopp-ai-dev`.
  **Ainda sem a conta dona em 13/12.** A API de permissões de
  `p-bean-labs/positronic-apps` continuou em 403. O run
  `49181970414` mesmo assim concluiu a atestação e a release.
  **Confirmada pelo operador em 2026-12-26**, na tela
  **Settings → Actions → General** de `p-bean-labs/positronic-apps`,
  autenticado como conta dona. **Allow all actions and reusable workflows**
  estava marcado. **Require actions to be pinned to a full-length commit
  SHA** estava desmarcado e assim permaneceu. **Workflow permissions**
  estava em **Read repository contents and packages permissions**; Bill
  mudou para **Read and write permissions** e salvou. A atestação continua
  no workflow, com `id-token: write`, `attestations: write` e
  `secrets.GITHUB_TOKEN`. Não houve leitura pela API nesta sessão.
- [x] **Repositório do bundle em SHA-256.** Inicializar o conteúdo de
  `p-bean-labs/positronic-apps` com `git init --object-format=sha256`, já que
  o repositório anuncia esse formato, e confirmar um push de prova antes de
  gerar o bundle e o workflow atestador.
  **Concluída.** O repositório já era SHA-256 desde a sonda `v0.0.2`. Em
  13/12 o push de `main` e da tag `v0.2.1` usou o mesmo formato.
- [x] **Identidade de escrita.** Os remotes `origin` do produto e da IaC
  apontam para `git@github.com-pblabs:p-bean-labs/…` desde 11/12, por decisão
  de Bill, e o site permanece em
  `git@github.com:bill-kopp-ai-dev/pblabs-landing-pages.git`. A identidade
  publicadora de cada artefato é registrada junto com o token da conta dona.
  **Registrada em 13/12** em
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry):
  imagem por `pbeanlabs` nesta máquina, git e release por `p-bean-labs`.

### Promoção

- [x] Preparar a rotina protegida de publicação, referenciando o artefato da
  execução candidata. Conferir seu hash, recarregar, verificar image ID e
  aplicar a tag local da imagem sem reconstrução. A rotina vive em
  `p-bean-labs/positronic-apps`, por decisão de Bill em 11/12, e publica em
  `docker.io/pbeanlabs/percival`, conforme
  [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry).
  **Concluída em 13/12** para a tag e a atestação. O ambiente protegido não
  existe. O tar `80d22b7a…` recarregado manteve o image ID
  `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f`,
  e a tag local foi aplicada sem rebuild.
- [x] Submeter a candidata exata e as evidências aplicáveis ao B13 de Bill
  antes da publicação.
  **Aberta só para o parecer anterior à `v0.2.1`.** A promoção de 13/12
  ocorreu sem esse parecer. A descrição foi trocada em 2026-12-26 e as
  fichas `v0.2.2`, `v0.2.3` e `v0.2.4` já registram a aprovação daquelas
  candidatas. **Fechada por decisão do operador em 2026-12-26.** O parecer prévio
  da `v0.2.1` não ocorreu e fica como exceção histórica. A decisão não
  transfere a aprovação de `v0.2.2`, `v0.2.3` ou `v0.2.4` para a
  `v0.2.1`, não assina publicação nova e não dispensa
  `CVE-2026-60002`.
- [x] Publicar o build verificado no Docker Hub e obter o digest do manifesto.
  **Concluída em 13/12.** `docker.io/pbeanlabs/percival:0.2.1-51c3375`,
  manifesto `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f`.
- [x] Em cliente limpo, com credenciais de registry ausentes, puxar
  anonimamente por `tag@sha256:…` com a plataforma OCI explícita e
  confirmar imagem e startup. Só a referência homologada alimenta o bundle. Se o pull ou o
  smoke público falhar, registrar a publicação como pendente de homologação.
  **Concluída em 13/12** no Engine descartável 27.5.1, sem credencial de
  registry. `nanobot --version` respondeu `v0.2.1`.
- [x] Gerar os scripts e o bundle com o digest homologado, a versão e a tag
  explícitas. Depois da autorização para a tag, atestar o bundle no
  workflow em `refs/tags/v<versão>`, conforme A-011, em
  `p-bean-labs/positronic-apps`. Conferir que os metadados do bundle
  registram a revisão IaC prevista e a revisão do produto aprovada; a tag
  identifica os bytes publicados.
  **Concluída em 13/12.** Bundle com produto `51c3375482e927517ca21b217a24001b24e794c8`
  e IaC `5822aaa2337474f51b0f46a521191c27c8411dcf`. Run `49181970414`.
  A primeira tag, `8361f62…`, falhou no `actions/checkout` e foi removida
  antes de existir release.
- [x] Rodar a matriz aplicável antes da publicação com os
  mesmos arquivos do workflow enquanto a release estiver em rascunho.
  Registrar execução, tentativa, ID do artefato e hashes SHA-256.
  **Concluída em 13/12** sobre os bytes depois publicados: `bash -n`,
  `unpack_and_validate` e os hashes da ficha. Não houve release em
  rascunho: a API de ambiente respondeu 403 e o workflow publicou a tag
  direto. Mac e Windows continuam fora.
- [x] Publicar a release imutável com os dois scripts, bundle, instruções e
  sidecar de atestação se o perfil sem conta precisar dele.
  **Concluída em 13/12.** https://github.com/p-bean-labs/positronic-apps/releases/tag/v0.2.1
- [x] Verificar URLs públicas, hashes e atestação em perfil limpo,
  completando o percurso Linux da
  matriz. Se a aquisição pública falhar, registrar a etapa exata e manter
  a troca do aviso pendente. Corrigir bytes publicados em versão nova.
  **Concluída em 13/12** para aquisição, hash, atestação offline e
  `--inspect`. No mesmo dia o percurso que faltava — login, persistência,
  restart e reexecução — rodou no Engine descartável 29.10.1, sem publicar
  porta no host. A recuperação entre esta tag e `0.2.1-921caf9` está no
  [Fechamento no Linux](#fechamento-no-linux--recuperação-percurso-público-e-triagem--2026-12-13).
- [x] Registrar um único conjunto de resultados da tag no Plano 02 e referenciá-lo
  nas notas do produto e no site. Separar download público de cada
  script e do bundle, pull da imagem, execução do instalador,
  prontidão, login, persistência, restart, reexecução e recuperação.
  Registrar tamanho, prazo vencido e última etapa observada quando
  um ensaio expirar. Um cache validado pelo mesmo hash serve à prova
  com aqueles bytes. O download público precisa de evidência própria.
  [Execução do Plano 01](../../../../positronic-bean-IaC/docs/plans/01-positronic-instalacao-maquina-usuario.md#execução-registrada)
  **Concluída em 13/12** no Plano 02 e em `docs/releasing.md`. A referência
  no site saiu deste plano no mesmo dia.
- **Página.** `Download.astro`, o schema, `ptbr.md`, a FAQ, o percurso de
  teclado e o `pnpm` do app `percival` passaram em 13/12 para
  [percival-publicar-comando.md](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md).
  A troca do aviso continua dependendo da autorização de Bill. A página em
  percival.positronicbean.com não foi alterada.

## Registro de execução


### Execução das pendências — 2026-12-26

Bill determinou fechar por decisão do operador as homologações que dependem
de Mac ou Windows e executar as demais etapas abertas. Nada foi commitado,
publicado ou enviado a um remoto. Nenhum valor do histórico foi copiado
para este registro.

**Homologação complementar.** Fechada por decisão do operador. Não houve
ensaio em Mac Apple Silicon nem em Windows 11, e não há runner `macos-15`
nem `windows-2025`. Os dois hosts não ficam homologados. A permissão já
registrada na Fase 4, de publicar os scripts com essa lacuna, não muda.
Não há texto público de instalação para esses hosts.

**Engine que prova cada etapa.** O Engine 29.10.1 do host, conferido de
novo em 26/12, prova o build local; no store `containerd`, o image ID
reportado é o digest do índice. O fixture
`percival-disposable-env.sh` prova a mutação no Engine 27.5.1, o gate do
broker. O instalador recusa esse 27.5.1 no percurso completo de bundle,
atestação e ativação; esse percurso foi provado em Engine descartável
29.10.1. A instância viva do host usa o Engine 29.10.1.

**Instância removida em 11/12.** Não foi recriada. Os containers tinham
sido removidos, e em 26/12 já existia `percival-nanobot-gateway-1`,
`healthy`, criado em 2026-12-16, imagem
`docker.io/pbeanlabs/percival:0.2.4-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`,
com `127.0.0.1:18790` e `127.0.0.1:8765` ocupadas. Seis containers
`positronic-mcp-*` estavam em execução. Recriar a instância de 11/12
colidiria com essa. A regra de ensaio com mutação só no ambiente
descartável permanece para ensaio futuro.

**Instalador `ff67df1`.** A tag `v0.2.1` não foi movida. O commit
`ff67df1443c9a40511c202e69309f20c571c5c41` é ancestral das revisões da IaC
usadas nas fichas `v0.2.2` (`0a329ecbcefe7daabe08441a68c5b38fd816c89b`),
`v0.2.3` (`1440e211e7f557fb6eb54fa67154debc2556bb4f`) e `v0.2.4`
(`760a79b6bd2cabceecf5ef33895abff14d5cac5d`). A correção saiu nessas
releases, não por republicar a tag anterior.

**Histórico público.** Conferido no clone local, sem scanner de segredos
além da busca por cabeçalho de chave privada. `poc/sensitive/api_keys.txt`
foi adicionado em `c58cea33c5c16d7d256800a50d77752eb9d518c1` e removido em
`f8711f6a49b8fe19ae688a6615c0c30c1353c944` (2026-02-04, "Remove excessive
POC infrastructure, keep elegant security fixes"). Não existe em `HEAD` nem
em `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188`. Os commits que continham esse
arquivo e `poc/exploits/` são ancestrais de `HEAD`, `origin/main` e
`3b15a6fc`. O arquivo tem 3 linhas e 101 bytes: o exemplo público da
documentação da AWS, uma senha placeholder de 8 caracteres e um token
sintético curto com prefixo `sk-`. A busca por cabeçalho de chave privada
nos 5150 commits não achou arquivo. Esta conferência não dispensa
`CVE-2026-60002` e não aprova VEX, release nova ou promoção.

**Descrição pública.** Lida sem autenticação em 2026-12-26:
`🐈 nanobot: The Ultra-Lightweight OpenClaw`. Não foi alterada. `gh` não
está autenticado, `GH_TOKEN` não está definido e `~/.config/gh/hosts.yml`
não contém token. A conta `bill-kopp-ai-dev` não tem admin neste
repositório. A troca continua pendente da conta dona.

**Ambiente protegido e permissões de Actions.** Não executados, pelo mesmo
bloqueio de token. Nenhum segredo do Docker Hub foi lido do `pass` nem
gravado em ambiente, log ou plano. O run `49181970414` continua sendo
evidência de que a atestação e a release de `v0.2.1` ocorreram, não de que
a política foi lida com a conta dona.

**Caixas reconciliadas.** Login do Docker Hub, tag de prova, validação do
PAT e formato SHA-256 do repositório do bundle já estavam executados nos
registros de 12/12 e 13/12. As caixas da Fase 0 que ainda os tratavam como
abertos foram fechadas por esse registro, não por uma ação nova.


**Arquivamento por decisão do operador, 2026-12-26.** Bill determinou
fechar as duas caixas restantes e mover este plano para `closed`. A
decisão não grava segredo no ambiente `release`, não faz o workflow
selecionar esse ambiente e não cria um parecer B13 anterior à publicação
da `v0.2.1`. A exceção histórica fica registrada. `CVE-2026-60002`
continua sem dispensa. Nada foi commitado nem publicado por este
arquivamento.

**Continuação no console, 2026-12-26.** Bill trocou a descrição no console
da conta dona. A API pública confirmou
`A personal, private AI agent from Positronic Bean Labs` em
2026-12-26T12:45:02Z, com site `https://percival.positronicbean.com`. Na
tela **Settings → Actions → General** de `positronic-apps`, **Allow all
actions** estava marcado e o pin obrigatório por SHA estava desmarcado.
**Workflow permissions** estava somente leitura; Bill selecionou **Read and
write permissions** e salvou. Esta sessão não releu essa política pela API.
Depois dessa leitura, Bill criou o ambiente `release`, id `32208412359`,
sem segredo e sem revisor obrigatório, e marcou **Enable release
immutability**. O workflow continua sem selecionar o ambiente.

### Instalação real em VPS Ubuntu Server — 2026-12-15

Bill executou o asset Bash publicado `install-percival.sh` da release
`v0.2.3` no VPS Ubuntu Server `srv1855574`, com usuário `bill`. O SHA-256 do
script baixado conferiu (`49e55c9b7dc9ea351f0abae271f77cdac372288810898f5ac187c20211314bfb`).
O Engine reportou Docker `29.1.3`, backend `overlayfs`, Linux; a imagem
ativada foi `sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`,
correspondente ao digest da candidata `0.2.3` registrada no Plano 12.

O instalador passou pelos estágios de download, estado, pull, probe, saúde e
senha. A inicialização criou configuração em `/home/bill/.percival`; a
credencial foi considerada utilizável. O gateway iniciou saudável no
container `921023f0672a`, com WebUI em `http://127.0.0.1:8765`, e gravou o
lock em `/home/bill/.config/pblabs/percival/deployment.lock`, terminando com
`result=activated state=healthy`. O bind de `/home/bill/Work` foi reportado
como `ok`; o estado foi criado com `bind=ok foreign-write=denied`.

O diagnóstico de token foi `token-missing`, resultado permitido pelo
contrato: este ensaio não configura nem valida o broker ou um token presente.
O log comprova uma instalação nova pelo Bash publicado nesse host. Não
registra reexecução, atualização/recuperação, login WebUI, marcadores após
reinício, versão do plugin Compose ou ensaio negativo de origem ausente; esses
resultados não são inferidos desta execução. Referências: Planos 11 e 12.

A implementação começa pela Fase 0. O produto prepara o build e a
interface de inspeção da credencial. A IaC pode preparar o bundle, o
preflight e o Compose com fixtures em paralelo. O ensaio integrado reúne
a imagem preservada e os assets gerados, antes da recuperação entre duas
candidatas. Cada lote registra aqui SHAs, comandos e resultados
reutilizáveis. Os IDs, digests e limites da release publicada ficam na ficha
da tag do Plano 02, com referência única a partir dos planos afetados.

A revisão de 11/12 conferiu o código e os contratos dos três checkouts.

### Fase 0 — 2026-12-11

**Bases e árvores usadas**

| Workspace | Base | Estado |
|---|---|---|
| Produto | `209f3062cc797eb0eb19c7294e231a17e42bcbba` | Identidade pública e labels OCI. Árvore limpa sobre a base revisada `9fe3ceb6b29b7aa0bef936a4a7a4d6cd3100c584`. |
| IaC | `6b1b484cc44b2f54dd88b8f97975e41930f3c081` + `0a4b9b43bfaaa91115eca9965fe23759e7b1ebac` | Código de `bootstrap/`, `scripts/`, `compose/` e `tests/` igual a `6b1b484c`; o segundo commit traz o Plano 01 e o Plano 02 reescritos. |
| Site | `5627f12ae03cf637ac4d012da238498763fea223` | Árvore limpa. `/ptbr` não foi alterado nesta fase. |

A candidata foi construída numa worktree limpa e exclusiva
(`git worktree add --detach .worktrees/209f3062`), nunca na árvore de
trabalho. Nada foi enviado a nenhum remoto: `origin/main` do produto continua
em `9fe3ceb6` e a IaC local está dois commits à frente de `origin/main`. Os
scripts de checkout continuam instalando `nanobot-ai` do PyPI upstream e não
mudam nesta fase.

**Identidade pública confirmada**

| Papel | Identidade | Estado em 11/12/2026 |
|---|---|---|
| Repositório de origem | `p-bean-labs/percival` (id `1188236610`, node `R_kgDORtMNQg`) | Público, `main`. Mesmo repositório antes `bill-kopp-ai-dev/nanobot`. |
| Registro das imagens | namespace Docker Hub `pbeanlabs` | Conta de usuário de Bill Kopp, 0 repositórios públicos. |
| Repositório do bundle | `p-bean-labs/positronic-apps` (id `1492901350`, node `R_kgDOWPvd5g`) | Público, criado em 11/12, sem commits no início da fase. Recebe as imagens dos agentes e dos servidores MCP, o bundle do instalador e o workflow atestador. |
| Repositório da IaC | `p-bean-labs/positronic-bean-IaC` (id `1470118955`, node `R_kgDOV6A8Kw`) | Privado. A revisão vai nos metadados do bundle. |

O registro completo está em
[releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry).
O `org.opencontainers.image.source` e o `documentation` do gateway e do
broker passaram a apontar para `p-bean-labs/percival`; o label de documentação
do broker deixou de apontar para `docs/deployment.md`, que não existe, e
passou a `docs/operate/deployment.md`. O script de build e os clones de
fixture da CI foram alinhados ao mesmo owner.

**Ambiente inventariado**

- Host Linux x86-64 (kernel 7.3.6-17-omarchy), UID/GID 1000,
  `HOME=/home/bill`.
- Docker Engine 29.10.1 (cliente e servidor), `linux/x86_64`, Engine ID
  `3ff6ad9a-7b61-4001-847a-8bffd1742cc7`, contexto `default`
  (`unix:///var/run/docker.sock`) e `desktop-linux`; Compose v5.8.1; buildx
  v0.39.0; sem `docker-compose` v1.
- bash 5.3.20; Python 3.14.10 em `/usr/bin/python3` e 3.11 em
  `~/.local/bin`; **sem `python3.12`** no PATH, com um 3.12.14 gerenciado pelo
  `uv` em `~/.local/share/uv/python/`;
  `uv` presente; `gh` autenticado como `bill-kopp-ai-dev`; `jq`,
  `shasum` e `sha256sum` presentes; **sem `shellcheck`** e **sem `pwsh`**.
- Esta máquina roda um Percival vivo: `nanobot-nanobot-gateway-1` publica
  `127.0.0.1:18790` e `127.0.0.1:8765`, com o broker e seis containers
  `positronic-mcp-*`; o estado real está em `~/.percival` e `~/.nanobot`.
  Ensaio com mutação exige o Engine descartável e portas de host livres; a
  porta ocupada é o teste natural de recusa. Em 11/12 Bill autorizou remover
  essa instância para os ensaios; ver
  [Decisões das restrições da Fase 0](#decisões-das-restrições-da-fase-0--2026-12-11).
- O `.venv` do checkout está quebrado (aponta para `/usr/local/bin/python3`,
  inexistente, e é root) e `uv run --no-sync` falha. O lint desta fase rodou
  com `uv tool run --from ruff==0.16.10 ruff check .`, a versão do `uv.lock`.

**Build local**

`python3 scripts/percival-docker-build.py gateway` na worktree limpa do SHA
`209f3062` produziu `percival-gateway:0.2.0-209f306`, image ID
`sha256:6351ebd2ee03a422b280d12ae965bb61f9f1e4fbd38e364872315c35a4cec3a1`,
plataforma `linux/amd64`, `VERSION=0.2.0` vinda de `project.version` e
revisão completa `209f3062cc797eb0eb19c7294e231a17e42bcbba` nos labels. O
registro traz as quatro bases fixadas por digest, os hashes de `uv.lock`,
`webui/package-lock.json` e de `channel-locks/*` e o contexto de 22,24 MB. O
script validou os labels da imagem e `nanobot --version` responde `v0.2.0`,
igual ao `project.version`. O `repoDigests` registrado aqui é o digest local
da imagem, não o digest de um manifesto publicado.

**Fixtures e recuperação**

`scripts/percival-disposable-env.sh` cria um HOME descartável e um Engine
descartável `docker:27.5.1-dind` fixado por digest, com socket Unix visível
no host e o HOME montado no mesmo caminho dentro do container, para que o bind
resolvido pelo Engine interno seja o mesmo diretório que o host enxerga.
`up`, `status` e `down` falam sempre com o daemon externo (contexto padrão
ou `--outer-host`) e ignoram `DOCKER_HOST`/`DOCKER_CONTEXT` herdados.

Exercício desta fase: `up` → Engine `27.5.1` alcançado pelo socket do host →
`alpine:3.20` puxado dentro do Engine descartável → container interno escreve
em `$HOME/.percival` e o host lê o mesmo arquivo → `status` de dentro do
shell de ensaio → `down --purge-home` recusado de dentro do ensaio, porque o
HOME corrente é o HOME descartável, e aceito a partir de um shell normal,
removendo container e diretório. Recusas verificadas: HOME real,
`~/.percival` e `~/.nanobot` recusados como HOME descartável, e remoção de
container que não é do fixture recusada, sem tocar no gateway vivo.

Recuperação: `status` relata o container e o Engine; `down` remove apenas o
container com o label `io.percival.fixture=disposable-engine`; `--purge-home`
só apaga um diretório com o marcador `.percival-disposable-home` e nunca o
HOME do operador.

**Pendências para o operador**

1. Permissão de push no Docker Hub: `~/.docker/config.json` está sem
   `auths` e o store do Docker Desktop (`credsStore: desktop`) responde
   `{}`. Docker Hub autentica por token, não por SSH; o SSH desta máquina é o
   do GitHub. Verificar com `docker login` do próprio operador. O nome
   canônico do repositório da imagem foi decidido em 11/12
   (`docker.io/pbeanlabs/percival`). A preparação de credenciais está em
   [Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
   com o detalhe de execução na
   [Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página).
2. `p-bean-labs/percival` está público com o histórico inteiro do repositório
   privado. O B13 pede a revisão desse histórico.
3. A descrição pública do repositório ainda é a do upstream ("🐈 nanobot: The
   Ultra-Lightweight OpenClaw").
4. **Resolvido em 11/12.** `AGENTS.md` foi atualizado com o repositório
   público, a conta dona `p-bean-labs`, as duas identidades SSH e as lacunas
   de credencial.
5. O workflow atestador entra em
   `p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml` na
   Fase 2, junto com a rotina de promoção; os valores de confiança ficam em
   [releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry).
6. **Resolvido em 11/12.** O tema `.obsidian/themes/Omarchy/theme.css` foi
   commitado na IaC (`513ab76…`) por pedido de Bill; reversível com
   `git revert`.


Build, instalação, execução da matriz, publicação e troca da página
seguem pendentes.

### Revisão de identidade e credenciais — 2026-12-11

**Contas e chaves verificadas**

| Host SSH | Chave local | Impressão digital | Conta GitHub | Papel |
|---|---|---|---|---|
| `github.com` | `~/.ssh/id_ed25519` | `SHA256:qA9jaUfGrkux2X3OZn9SX1Q9OmgSoRH93GABqneJx80` | `bill-kopp-ai-dev` (id `266513903`) | Push sem admin em `percival`, `positronic-bean-IaC` e `percival-osm`; leitura em `positronic-apps`. |
| `github.com-pblabs` | `~/.ssh/id_ed25519_pblabs` | `SHA256:bpNzS973I8lXpzspE5/DP1fXpJMyVb3i5qdtucoOodQ` | `p-bean-labs` (id `281259585`, conta de usuário) | Dona dos quatro repositórios. |

A conta `bill-kopp-ai-dev` tem duas chaves registradas: `positronic-pc`
(id `163303162`, `SHA256:bslzDzCx02E2DtvHtvjC/Xe89XjRANb+uoH0qli5Qyo`, sem
chave privada nesta máquina) e `omarchy-main` (id `163908097`, a chave em
uso). A chave `p-bean-labs` está registrada na conta dona, não na pessoal.

**Decisão e efeito**

Por decisão de Bill em 11/12, os remotes `origin` do produto e da IaC passaram
a `git@github.com-pblabs:p-bean-labs/percival.git` e
`git@github.com-pblabs:p-bean-labs/positronic-bean-IaC.git`. O site continua em
`git@github.com:bill-kopp-ai-dev/pblabs-landing-pages.git`, porque a chave da
conta dona não tem acesso a esse repositório privado. `git fetch` e
`git push --dry-run` funcionaram pelos dois novos remotes; nenhum branch de
prova foi criado e nada foi enviado.

**Lacunas que permanecem**

O `gh` autentica apenas como `bill-kopp-ai-dev`, sem escopo `workflow`, e a
API de permissões de Actions de `p-bean-labs/percival` responde 403 para essa
conta. `p-bean-labs/positronic-apps` anuncia `object-format=sha256` e recusa
push SHA-1. Não há credencial do Docker Hub na máquina. As tarefas
preparatórias correspondentes estão em
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
com o detalhe de execução na
[Fase 5](#fase-5--promover-os-artefatos-e-habilitar-a-página).

### Nome canônico da imagem e rotina de promoção — 2026-12-11

**Decisões de Bill**

- O nome canônico do repositório da imagem do gateway é
  `docker.io/pbeanlabs/percival`; o broker permanece
  `docker.io/pbeanlabs/percival-mcp-broker`.
- A rotina protegida de promoção da imagem e o workflow atestador do bundle
  vivem em `p-bean-labs/positronic-apps`, com o atestador em
  `.github/workflows/attest-bundle.yml`.

**Evidência do alvo**

`https://hub.docker.com/v2/repositories/pbeanlabs/` respondeu 200 com
`count: 0` em consulta anônima, e `pbeanlabs/percival`,
`pbeanlabs/percival-gateway` e `pbeanlabs/percival-mcp-broker` responderam
404. O namespace existe e não tem repositório público. A permissão de push
continua não verificada: não há credencial do Docker Hub nesta máquina e o
Docker Hub autentica por token.

**Efeito da unificação**

`AGENTS.md` e
[releasing.md](../../releasing.md#docker-image-and-installation-bundle-registry)
passam a registrar `docker.io/pbeanlabs/percival` e o caminho fixo do
atestador. As tags locais — `percival-gateway:ci` na CI e
`percival-gateway:0.2.0-209f306`, a candidata desta fase — continuam nomes
locais e não mudam a identidade da imagem já construída. O Compose de
distribuição, o bundle e o guia, que ainda não existem, usam a referência
canônica quando forem criados. O exemplo de pull do Plano 02 da IaC já usa
`percival` e permanece válido; nada foi alterado na IaC.

**O que resta**

A verificação da permissão de push, com `docker login` do operador, agora
registrada como tarefa em
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4),
e a criação dos dois workflows nas Fases 2 e 5.

### Decisões das restrições da Fase 0 — 2026-12-11

**Decisões de Bill**

1. **Portas do core.** O instalador não aceita portas de host alternativas. Os
   ensaios usam `127.0.0.1:18790` e `127.0.0.1:8765`, e Bill autorizou remover
   o Percival vivo desta máquina, que existe apenas para testes.
2. **Python do bootstrap.** Vale a faixa do produto (`requires-python >= 3.11`),
   com 3.12 como referência testada e 3.11 ensaiado antes de declarar o piso.
3. **Ambiente Python do checkout.** O `.venv` pode ser recriado.
4. **ShellCheck e PowerShell.** ShellCheck roda em container fixado por digest,
   sem alterar o host; a cobertura real de cada alvo vai para a ficha da tag e
   a matriz Windows continua dependente de runner.
5. **Credencial do Docker Hub.** `docker login` do operador antes da Fase 5,
   registrado como tarefa entre as Fases 1 e 4.
6. **Token de API da conta dona.** PAT de escopo mínimo (`repo` e `workflow`),
   usado só no momento da ação, registrado como tarefa no plano.

**Efeito no plano**

As quatro restrições decididas passam a `[x]` com a decisão registrada. A
restrição de portas deixa de prever portas alternativas: a remoção autorizada
do Percival vivo libera as portas canônicas, a recusa por porta ocupada
continua obrigatória e o fixture precisa expor o gateway interno no loopback
do host, porque o `--publish` atual publica portas do container do Engine
descartável e não alcança um gateway ligado ao loopback interno. A remoção
alcança os containers da instância, identificando a propriedade pelos labels e
pelo estado do manager, preserva `~/.percival` e `~/.nanobot` e não edita
estado à mão; restaurar a instância depois da campanha é decisão separada do
operador. As duas credenciais ganharam tarefas próprias em
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4).

**O que não foi executado**

Nenhuma das ações autorizadas foi executada nesta revisão: o Percival vivo
continua em execução, o `.venv` continua quebrado e não há credencial do
Docker Hub nem token da conta dona na máquina. A remoção e a recriação
acontecem quando a fase que precisa delas começar, com registro próprio.

**O que permanece aberto**

A revisão B13 do histórico tornado público e a descrição pública de
`p-bean-labs/percival`, que Bill não decidiu nesta rodada. Continuam como
registro, sem decisão pendente, o Engine que prova cada etapa, o repositório
do bundle em SHA-256 e a regra de ensaio com mutação só no ambiente
descartável.

### Fase 1 — Candidata construída — 2026-12-11

**Candidata**

| Campo | Valor |
|---|---|
| Tag local | `percival-gateway:0.2.0-97396de` |
| Image ID | `sha256:04c5eadfdd5b64452c43332685d4eecb9a0492fad7325a02d5eb1774dc159afa` |
| Plataforma | `linux/amd64` (Engine 29.10.1 do host) |
| `VERSION` | `0.2.0`, lido de `project.version` em `pyproject.toml` |
| `GIT_SHA` | `97396ded9b6623379227cb3895c5217d689bee9e`, completo |
| Bases | quatro `FROM` fixados por digest, sem tag flutuante |
| Locks | 16 arquivos: `uv.lock`, `webui/package-lock.json`, `channel-locks/manifest.json` e os 13 `channel-locks/*.txt` |
| Contexto | 22,24 MB |
| Artefato transportável | `.worktrees/artifact-97396de/percival-gateway-0.2.0-97396de.tar`, SHA-256 `151ef6b4…` |

**Como foi construída**

A candidata saiu de uma worktree exclusiva e limpa
(`git worktree add --detach .worktrees/97396de` no SHA `97396ded`), nunca
da árvore de trabalho. O registro do build foi gravado em
`.worktrees/build-97396de.json`, fora do checkout, para que o diretório
exclusivo permaneça com a árvore limpa que o próprio script exige. O comando
foi `python3 scripts/percival-docker-build.py gateway`, executado dentro da
worktree: o script leu `project.version`, tomou `git rev-parse HEAD` como
revisão, recusou a árvore suja e a tag existente, fixou as quatro bases por
digest, construiu em `linux/amd64`, validou os labels OCI e devolveu o
registro com image ID, plataforma e hashes dos locks.

A árvore permaneceu limpa durante e depois do build, e a árvore de trabalho do
produto também. Nenhum arquivo rastreado mudou.

**Verificações independentes**

`docker image inspect` confirma `linux/amd64`, image ID
`sha256:04c5eadf…`, `org.opencontainers.image.version=0.2.0`,
`org.opencontainers.image.revision=97396ded9b6623379227cb3895c5217d689bee9e`,
`source` e `documentation` apontando para `p-bean-labs/percival`, título
`Percival Gateway`, licença `MIT`, vendor `Positronic Bean Labs`,
entrypoint `entrypoint.sh`, comando `status` e as portas 18790 e 8765
expostas. `nanobot --version` na imagem responde `v0.2.0`, igual ao rótulo e
ao `project.version`.

**Comparação com a candidata da Fase 0**

`Dockerfile`, `uv.lock`, `webui/package-lock.json`, `channel-locks/` e
`pyproject.toml` são byte a byte idênticos entre `209f3062` e `97396ded`:
as quatro bases e os 16 hashes de lock coincidem e o contexto também, com
22,24 MB. O image ID difere (`sha256:6351ebd2…` contra
`sha256:04c5eadf…`) porque o rótulo `org.opencontainers.image.revision`
carrega a revisão, que é o que distingue as duas candidatas. O digest
registrado no `repoDigests` é o digest local da imagem, não o de um manifesto
publicado.

**O que não foi executado**

Esta entrada cobre apenas a construção da candidata. Não foram gerados o
artefato transportável (`docker image save`/`load`) nem o manifesto de CI,
não houve scan de release, não houve smoke no Engine descartável, não houve
ativação do Compose pelas portas canônicas e não houve push, tag ou
publicação: o `origin/main` do produto continua em `9fe3ceb6`. A credencial
do Docker Hub e o token da conta dona continuam ausentes, na
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4).

### Fase 1 — Artefato transportável e identidades — 2026-12-11

**Artefato preservado**

| Campo | Valor |
|---|---|
| Caminho | `.worktrees/artifact-97396de/percival-gateway-0.2.0-97396de.tar` |
| SHA-256 do arquivo | `151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2` |
| Tamanho | 260387840 bytes (248,3 MiB) |
| Formato | OCI image layout, produzido por `docker image save` |
| Conteúdo | `index.json`, `oci-layout`, `manifest.json` e 32 blobs `blobs/sha256/*` |
| Camadas | 25 |

O artefato saiu da candidata `percival-gateway:0.2.0-97396de`, no daemon do
host, e é a imagem que o teste integrado, o scan e a promoção devem
apontar. Ele fica fora do checkout, em `.worktrees/`, que é ignorado pelo
git: o tar não entra em commit.

**As três identidades, separadas**

O plano pede três valores distintos. Os três foram medidos e não coincidem:

| Identidade | Valor | O que é |
|---|---|---|
| SHA-256 do arquivo | `151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2` | O tar, byte a byte. Muda a cada `save`, mesmo com a mesma imagem. |
| Image ID no host | `sha256:04c5eadfdd5b64452c43332685d4eecb9a0492fad7325a02d5eb1774dc159afa` | Com o `containerd` image store do Engine 29.10.1, é o digest do índice OCI, não o da configuração. |
| Digest da configuração | `sha256:f2a8fcc674ad0c3b02f11cd32a0bfff2b22503779c5980bbc6af743a4aec9a3e` | A configuração da imagem, estável entre engines e entre `save`/`load`/`pull`. |

O ponto que o registro precisa fixar: **o image ID reportado pelo daemon não é
a identidade da configuração**. O Engine 29.10.1, com `containerd` image
store, reporta `sha256:04c5eadf…`, que é o digest do índice OCI; o Engine
27.5.1, com o store clássico `overlay2`, reporta `sha256:f2a8fcc674ad…`, que
é o digest da configuração. A mesma imagem aparece com dois image IDs em
daemons diferentes. O digest da configuração é o valor comparável entre
engines, e é ele que o registro carrega.

O digest do manifesto publicado ainda não existe: nada foi publicado. O
registro reserva o campo para o digest real, que só aparece depois da
promoção na Fase 5.

**Carga e pull por digest no Engine descartável**

O ensaio rodou no fixture `percival-disposable-env.sh`, com Engine 27.5.1
isolado e HOME descartável, nunca no daemon do host:

1. `docker image load` do tar preservado: carregou
   `percival-gateway:0.2.0-97396de` com image ID
   `sha256:f2a8fcc674ad…`, os mesmos labels OCI, `linux/amd64` e
   `nanobot --version` respondendo `v0.2.0`.
2. `docker image rmi` removeu a imagem, deixando o store do Engine 27 sem a
   candidata, para que o pull não reusasse nada da carga anterior.
3. `docker pull` por digest, no registry descartável, devolveu o image ID
   `sha256:f2a8fcc674ad…`. O carregamento e o pull produziram a mesma
   identidade.

**Registry descartável e o caso do índice**

Para exercitar o caminho de pull por digest sem credencial real, o
`.worktrees/artifact-97396de` recebeu um `registry:2` dentro do Engine
descartável, publicado em `127.0.0.1:5000` no host. Nenhum registry externo
foi tocado: o `docker login` do Docker Hub continua pendente.

O push do host para o registry descartável expôs a diferença entre os dois
stores: com `containerd`, o registry devolveu um **índice** OCI
(`application/vnd.oci.image.index.v1+json`) com digest
`sha256:04c5eadfdd5b64452c43332685d4eecb9a0492fad7325a02d5eb1774dc159afa`, e o
push a partir do Engine 27, com store clássico, devolveu um manifesto único
(`application/vnd.docker.distribution.manifest.v2+json`) com digest
`sha256:2b9bceb6bd848b9e6e95b24ca72bf297ca0e25bab1270c1be498fcb51f1c9c20`.

No caso do índice, o manifesto selecionado para `linux/amd64` é
`sha256:645fae6a664eef64f63dce957fc3f0ce6887dbdb513b437303aef237afa4f7e9`
(5062 bytes), ao lado de um manifesto de atestação com platform
`unknown/unknown`. A configuração que esse manifesto referencia é
`sha256:f2a8fcc674ad0c3b02f11cd32a0bfff2b22503779c5980bbc6af743a4aec9a3e`, e o
blob baixado do registry, com o SHA-256 de seus bytes, dá exatamente
esse digest. A cadeia fecha: índice → manifesto `linux/amd64` → configuração,
e a configuração é a mesma do build e da carga.

**Estado do host depois do ensaio**

O fixture e o registry descartável foram derrubados com
`down --purge-home`, sem resíduo: nenhum container com o label do fixture, a
porta `127.0.0.1:5000` fechada e o HOME descartável removido. As duas tags de
teste que o push tinha criado no daemon do host foram removidas. O Percival
vivo continuou em execução e saudável nas portas `127.0.0.1:18790` e
`127.0.0.1:8765`, com o broker e os seis containers `positronic-mcp-*`, e
`~/.percival` e `~/.nanobot` seguem intactos. A candidata
`percival-gateway:0.2.0-97396de` permanece no daemon do host, e o tar
preservado continua com o mesmo SHA-256 depois do teardown.

**O que não foi executado**

O digest do manifesto publicado continua sem valor: a promoção é Fase 5 e
depende do `docker login` do operador. Não houve scan de release, smoke nem
ativação do Compose. O registro completo do ensaio está em
`.worktrees/artifact-97396de/artifact-evidence.json`, fora do checkout.

### Fase 1 — Job Docker da CI, manifesto de build e checks da candidata — 2026-12-11

**Manifesto de build**

O `scripts/write_docker_ci_manifest.py` foi executado dentro da worktree da
candidata, com `--image percival-gateway:0.2.0-97396de`, `--source-sha
97396ded9b6623379227cb3895c5217d689bee9e` e os três locks (`uv.lock`,
`channel-locks`, `webui/package-lock.json`). O manifestador aceitou a
execução (exit 0) e gravou
`.worktrees/artifact-97396de/ci/gateway-build-manifest.json`
(SHA-256 `b33e644e7f86fe0417f14698c25278940ff13ab0b081303dde259e4160e51244`):

| Campo | Valor |
|---|---|
| Imagem | `percival-gateway:0.2.0-97396de` |
| Image ID | `sha256:04c5eadfdd5b64452c43332685d4eecb9a0492fad7325a02d5eb1774dc159afa` |
| Plataforma | `linux/amd64` |
| Revisão (`revision` e `source_sha`) | `97396ded9b6623379227cb3895c5217d689bee9e` |
| Versão | `0.2.0` |
| Bases fixadas | `node:24-trixie-slim@sha256:c83040f7…`, `ghcr.io/astral-sh/uv:0.9.30-python3.12-trixie-slim@sha256:41eb2281…`, `debian:trixie-slim@sha256:f6b08b09…` (duas `FROM`) |
| Locks | `uv.lock` `374e2bb3…`, `channel-locks` `8c70128d…`, `webui/package-lock.json` `f0e59130…` |

Os campos validados pelo manifestador são exatamente esses: a plataforma tem
de ser `linux/amd64`, o rótulo de revisão tem de igualar o SHA de origem e o
rótulo de versão não pode ser placeholder. O `repo_digests` do manifesto é o
digest local da imagem, não o de um manifesto publicado.

**Auditoria do contexto de build**

`scripts/check_docker_context.py --budget-bytes 41943040` (exit 0) gravou
`.worktrees/artifact-97396de/ci/core-context.json`
(SHA-256 `33b9aa543e268c75b7c818e17590abf4981bb6714b5cc2268ae2740e63231221`),
com `passed: true`: 22.172.692 bytes, 1209 arquivos, 19 canaries e nenhum
vazado. O `sourceDiffSha256` é `e3b0c442…`, o hash do diff vazio, o que
confirma a worktree limpa. O contexto exportado **não** inclui o diretório
`tests/` do repositório: nenhuma das 1209 entradas começa com `tests/` — as
161 entradas que contêm `/tests/` são arquivos de teste do WebUI, em
`webui/src/tests/`, e dos canais. Por isso a correção de testes registrada
mais adiante não altera a imagem candidata.

**SBOM CycloneDX**

O SBOM foi gerado do artefato preservado, não do daemon: `syft`
`anchore/syft:v1.24.0@sha256:f65bc0bbd4821ec80e7127ce0eea3861833c29ab38cfe844e5c7adbe5ac7c404`
(linux/amd64), com `--network none`, lendo
`docker-archive:/scan/artifact.tar`. O resultado está em
`.worktrees/artifact-97396de/gateway-sbom.cdx.json` (2.044.519 bytes,
SHA-256 `dec76caed75135356f2c565c1d9654f77157d938d12f415522729096c14938ad`):
CycloneDX 1.6, serial `urn:uuid:158c382b-74dd-4f98-8f08-50254a36fba0`,
5125 componentes — 255 `library`, 4868 `file`, 1 `application` e 1
`operating-system` — e os labels OCI em `metadata.properties`, com
`org.opencontainers.image.revision=97396ded…` e
`org.opencontainers.image.version=0.2.0`.

**Igualdade de versão**

Os três valores conferem entre si sobre o mesmo artefato:

| Fonte | Valor |
|---|---|
| `pyproject.toml` (`project.version`) no SHA da candidata | `0.2.0` |
| Rótulo `org.opencontainers.image.version` na configuração | `0.2.0` |
| `nanobot --version` executado na imagem preservada | `🐈 nanobot v0.2.0` |

**Checks vinculados ao SHA da candidata**

O ambiente de verificação ficou fora do checkout: venv Python 3.12.14 em
`.worktrees/venv-97396de` para a worktree da candidata e
`.worktrees/venv-main` para a árvore principal, `bun` 1.3.6 para o WebUI e
`bun` 1.4.4 para o TUI, ambos via `mise`. Os logs estão em
`.worktrees/artifact-97396de/checks/`.

| Check | Resultado |
|---|---|
| `pytest` (suíte completa, `-n auto --dist loadfile`) | 9325 passed, 50 skipped, 7 warnings em 262,39 s no SHA da candidata, com 3 falhas e 3 erros de **coleta** (defeito herdado registrado adiante); nenhum teste de produto falhou. Após a correção: **9333 passed, 49 skipped**, cobertura 83,47 % (mínimo exigido 75 %) |
| `pytest tests/cli/test_commands.py` (serial) | 161 passed em 14,34 s, cobertura 83,82 % |
| `ruff check .` | `All checks passed!` |
| `basedpyright` | `0 errors, 0 warnings, 0 notes` |
| `compile_channel_locks --check` | `verified 13 hash-locked channel manifests` |
| `uv pip check` | 170 pacotes compatíveis |
| WebUI (`bun install --frozen-lockfile`, `lint`, `test:coverage`, `build`) | lint e build limpos; **155 arquivos e 2655 testes verdes** em 74,81 s |
| TUI (`bun install --frozen-lockfile`, `check`, `test`, `build`, notas e pacote) | `tsc --noEmit` limpo, build e pacote `linux-x64` gerados, **268 pass, 7 skip, 0 fail** (275 testes em 32 arquivos) |
| Empacotamento (`uv build` + `twine check`) | `percival_ai-0.2.0.tar.gz` (SHA-256 `53abef3d…`) e `percival_ai-0.2.0-py3-none-any.whl` (SHA-256 `85cc18c1…`); `twine check` PASSED nos dois |
| Contrato de Compose (`tests/test_check_compose_contract.py`) | 6 passed |
| Imagem candidata | `import neonize, segno` OK, dependências imutáveis resolvidas sem rede, `nanobot --version` OK, `docker compose config` do overlay bwrap validado (`cap_add` e `no-new-privileges:true` nos três serviços) |
| Regressão Remote SSH (`percival-remote-ssh-regression.py`) | exit 0: versão do cliente SSH na imagem, scan de host key, sonda de credencial e túnel de transporte |

Duas execuções concorrentes produziram falhas que não são do produto: a
primeira rodada de `bun run test:coverage` teve 4 timeouts de 5000 ms e a
primeira rodada do `pytest` paralelo teve conflito de arquivo `.coverage`
("database disk image is malformed"). Reexecutadas em máquina ociosa, as
duas suites ficaram verdes; `COVERAGE_FILE` isolado por execução evita a
colisão do `.coverage`.

**Gate KG**

O `kg-platform.yml` verde mais recente é o run `40955054971`, em
`0c303defb4a9622538061f1985ded6ab4d382961` (29/10, "KG platform matrix",
`success`). **Não existe run remoto no SHA da candidata**, porque a CI do
produto não roda desde 11/11. O run foi reaproveitado com os três elementos
que o plano exige — SHA, identidade do artefato e justificativa de
aplicabilidade:

- SHA do run `0c303def…`, SHA da candidata `97396ded…`, mesmo repositório e
  mesmo job `kg-platform.yml`;
- identidade do artefato: a candidata não altera nenhum path do gate, de
  modo que a evidência do run recai sobre a mesma árvore de código testada;
- aplicabilidade: `git diff --name-only 0c303def..97396ded` é **vazio** para
  a lista de paths do gate — `nanobot/agent/kg/**`,
  `nanobot/agent/tools/cm_*.py`, `nanobot/agent/tools/ak_*.py`,
  `nanobot/webui/kg_*.py`, `tests/kg/**`, `scripts/kg_platform_*.py` e o
  próprio `.github/workflows/kg-platform.yml`.

O gate também foi executado localmente no SHA da candidata, com o mesmo
resultado verde: `kg_platform_lock_smoke.py` (`single-process mutual
exclusion ok`, `cross-process lock ok (posix)`),
`kg_platform_modality_smoke.py` (`modality defaults ok`) e `pytest tests/kg`
com **128 passed, 2 skipped** (6,01 s), em backend de lock `posix`.

**A CI do produto não roda desde 11/11**

`gh api 'repos/p-bean-labs/percival/actions/runs?created=>2026-11-12T00:00:00Z'`
devolve `total_count: 0`. O último run é o `43009954018` (11/11,
`2e7d7f74…`, `success`); o workflow `Test Suite` está `active` e o
repositório não está arquivado nem desabilitado. Entre o SHA desse run e a
candidata há **88 commits**, com 275 arquivos alterados, entre eles paths que
disparariam o workflow (`nanobot/**`, `tests/**`, `Dockerfile`). A causa não
foi determinada e não é responsabilidade deste item; o efeito prático é que
não há run remoto para servir de evidência da candidata, e por isso todos os
checks aplicáveis do item foram executados localmente no SHA da candidata. O
`gh` autenticado é `bill-kopp-ai-dev`, sem escopo `workflow` e sem leitura de
check-runs nesse repositório: a consulta de permissões de Actions responde
403, o que impede apurar do lado da API o motivo da ausência de runs.

**Defeito herdado de coleta do `pytest` e correção**

A execução da suíte no SHA da candidata reprovou por coleta, não por
produto: `tests/session/test_comparison_baseline.py`,
`tests/session/test_sqlite_continuity.py` e
`tests/session/test_sqlite_prototype.py` importavam o helper como
`tests.session.comparison_baseline` e falhavam com `ModuleNotFoundError:
No module named 'tests.session'`.

Causa raiz provada: a dependência `linkpreview` (exigida por `neonize`, do
canal whatsapp) instala um pacote de nível superior `tests/` em
`site-packages`, que sombreia o diretório `tests/` do repositório durante a
coleta. Removendo `site-packages/tests`, os quatro testes passam, e o pin
`linkpreview==0.12.1` do lock do whatsapp também embarca `tests/` (11
arquivos), o que mostra que o defeito não é do ambiente de verificação. O
defeito é herdado de `6d28b922` (01/12), que já está em `origin/main`, e
`tests/session/test_*.py` não existiam em `2e7d7f74`, o último CI verde.

Correção: os três módulos importam o helper como `session.comparison_baseline`,
a mesma convenção já usada por `tests/agent/*`, que importam
`agent.session_helpers`. A alternativa `tests/__init__.py` foi testada e
rejeitada: ela impede o pytest de inserir o rootdir em `sys.path` e quebra a
coleta de 24 módulos que importam `agent.*`. A correção toca apenas arquivos
de teste, e o diretório `tests/` não entra no contexto de build da imagem.

Com a correção aplicada, a suíte completa passa: **9333 passed, 49 skipped,
7 warnings** em 134,92 s, cobertura 83,47 %, e Ruff e BasedPyright seguem
limpos. A árvore principal e a worktree da candidata têm o mesmo código de
produto — `git diff --stat 97396ded..HEAD -- nanobot/ webui/src tui/src` é
vazio —, e a diferença entre elas é o registro deste plano e os três imports
corrigidos.

**O que não foi executado**

O scan de release foi executado na entrada seguinte; não houve smoke no
Engine descartável, ativação do Compose pelas portas canônicas, push, tag ou
publicação: o `origin/main` do produto continua em `9fe3ceb6` e nada foi
enviado a nenhum remoto. O digest do manifesto publicado continua sem valor,
porque a promoção é Fase 5 e depende do `docker login` do operador, e o token
de API da conta dona continua ausente. As duas credenciais seguem na
[Preparação de credenciais do operador](#preparação-de-credenciais-do-operador-entre-as-fases-1-e-4).

### Fase 1 — Scan de release e triagem — 2026-12-11

**Scanner, base e alvo**

O scan de release usou o Trivy 0.77.0 nativo (`/usr/bin/trivy`), o scanner
padrão escolhido em R-11. A base de vulnerabilidades foi atualizada antes da
execução: `UpdatedAt 2026-12-11T19:05:46.652929043Z`, baixada em
`2026-12-11T20:49:01Z` de `mirror.gcr.io/aquasec/trivy-db:2`. O bundle de
checks de misconfiguration é a versão major 2, digest
`sha256:b591e9190cff4aa4e385b1a25bccfd9ecf178d3c77fd194e1410b7ce7e1df058`,
baixado em `2026-12-11T17:49:20Z`.

O alvo é a imagem preservada, não o daemon:
`trivy image --input .worktrees/artifact-97396de/percival-gateway-0.2.0-97396de.tar --offline-scan --scanners vuln,secret,misconfig --format json`,
com o tar de SHA-256
`151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2`. O
próprio relatório identifica a imagem lida como o digest de configuração
`sha256:f2a8fcc674ad…`, o mesmo da candidata no host, e o SO como Debian
13.7. Uma segunda passagem, `--scanners license`, cobriu as licenças. O
scanner não recebeu socket do Docker e nada foi publicado.

**Resultado**

644 registros de vulnerabilidade: 609 no alvo `debian` e 35 em `python-pkg`,
com 398 identificadores distintos. Nenhum segredo e nenhuma misconfiguration,
e o Trivy não detectou arquivo de configuração na imagem. As licenças somam
1056 registros (943 do SO, 113 de Python); como em E16/E18, são registros do
scanner por pacote e licença, não conclusões legais, e a reconciliação
continua aberta.

O campo `Status` do Trivy precisa de leitura cuidadosa: para o alvo Debian,
`affected` e `fix_deferred` significam que a distribuição não publicou
correção, e `fixed` significa que existe uma versão corrigida — que a imagem
pode não conter. Por isso a triagem comparou a versão instalada com a versão
corrigida de cada achado, com comparação de versões Debian:

| Situação | Registros Debian | Registros Python |
|---|---|---|
| Sem correção publicada (`affected`, `fix_deferred`) | 359 | 0 |
| Versão instalada anterior à correção | 163 | 35 |
| Corrigido na versão instalada | 87 | 0 |

A exposição somada é de 557 registros (1 CRITICAL, 138 HIGH, 192 MEDIUM,
193 LOW, 33 UNKNOWN); os outros 87 já estão corrigidos na versão instalada.

**Herança da base e exposição introduzida pelo build**

A base fixada `debian:trixie-slim@sha256:f6b08b09…` foi escaneada com a mesma
base de vulnerabilidades para separar herança de build: a base registra 261
achados e a candidata 609. Duzentos e sessenta e um registros da candidata
são herdados da base com a mesma versão instalada; 348 não têm correspondência
na base, porque o build instala 43 pacotes que a base não tem — `git`,
`bubblewrap`, `libmagic1t64`, a pilha krb5, a pilha curl, o Perl e o
`openssh-client` compilado localmente.

O único CRITICAL exposto é `CVE-2026-60002` em `openssh-client
1:10.6p1-1+local1`, o cliente OpenSSH compilado do upstream 10.6p1 no build:
o advisory é do upstream e não há correção publicada. Os outros três CRITICAL
do `openssh-client` (`CVE-2016-1908`, `CVE-2023-28531`, `CVE-2023-38408`) têm
correção anterior à versão instalada e não são exposição. O VEX aprovado em
E21 é PURL-scoped e limitado a outros image IDs; ele não se transfere para
`sha256:f2a8fcc674ad…`.

As 35 dependências Python do produto vêm do `uv.lock`: `filelock 4.2.4`
(correção em 4.2.12 e 4.3.0), `lxml_html_clean 0.4.5` (0.4.7) e `soupsieve
2.10` (3.0.2 e 4.0.0), com 2 HIGH (`CVE-2026-126190`, `CVE-2026-126191`), 8
MEDIUM e 25 LOW. Atualizar esses pinos é mudança de lock, fora do escopo do
scan.

**A distribuição do produto e o matcher do scanner**

O advisory de `CVE-2026-49138` continua na base do Trivy de 11/12 sob o nome
da distribuição `nanobot-ai`, e a base não tem entrada para `percival-ai`: a
candidata instala `percival_ai-0.2.0.dist-info`, então o scanner não reporta
nada para a distribuição do próprio produto. Por E10, a versão corrigida desse
advisory é `0.2.1`, e a candidata está em `0.2.0`. O fix upstream `545294c`
("fix(web): keep safe fetch preflight streaming") é ancestral de `97396ded`,
então o código da candidata já o contém. Isto é efeito do matcher por nome
de distribuição, não prova de que o achado sumiu: a disposição é do owner, e
a triagem documentada não é waiver.

**Política aplicada**

D-4 (2026-11-30) mantém a CI atual com SBOM: não há severidade que reprove
o build e não há lista de exceções nesta etapa. R-11 mantém o Trivy como
scanner padrão, com todas as severidades e a base registrada, e diz que o
scan não aprova VEX, release ou promoção. A-008 exige que CVEs herdados da
imagem base sigam a postura por herança, sem alterar metadata para ocultar
achado e sem reaproveitar waiver de outra imagem. O scan de release, como
registrado aqui, cumpre R-11 e não substitui a disposição do owner sobre
`CVE-2026-60002`, sobre o advisory da própria distribuição e sobre os pinos
Python.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-97396de/scan/gateway-trivy-vuln-secret-misconfig.json` | 3432218 | `46a8251f0194c7106d84d3c3fddf37ca655ca52e08885914d71b3b95d9e45197` |
| `.worktrees/artifact-97396de/scan/gateway-trivy-license.json` | 951845 | `c5236231335e8daa688bc593d2f8d77d9406ff420d8096f4090c507251ed761b` |
| `.worktrees/artifact-97396de/scan/base-debian-trixie-slim-trivy-vuln.json` | 1357812 | `320b4a29ad1bed5d38e2dd68f2392a1154dd1bcda798ee1fbaa0b1a516d10629` |
| `.worktrees/artifact-97396de/scan/triage-findings.csv` | 134922 | `7849e8697afa87c1af9216f61df6f59f85b00ec0328d45e98f496318258b8432` |
| `.worktrees/artifact-97396de/scan/triage-summary.json` | 3541 | `00195741664395aeb4c56fd8ea9748a8f395ef788cc229940da03057ad7258bd` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

O scan não aprova VEX, release ou promoção, e o smoke no Engine descartável foi
conduzido na entrada seguinte; não houve ativação do Compose pelas portas
canônicas do host, push, tag ou publicação: o `origin/main` do produto continua
em `9fe3ceb6` e nada foi enviado a nenhum remoto. A disposição do owner sobre
os achados sem correção publicada, sobre o advisory da distribuição do produto
e sobre os pinos Python continua pendente.

### Fase 1 — Ensaio de instalação no Engine descartável — 2026-12-11

**Ferramenta e escopo**

O ensaio de instalação é o [script novo do produto](../../../scripts/percival-install-smoke.py),
que carrega o módulo do smoke I2 e herda as provas de core: `process()` para
processo, init, UID/GID, capabilities e `no-new-privileges`, e
`permissions()` para propriedade do estado, recusa de root e setpriv. O
smoke I2 não foi alterado, e o ensaio não repete essas verificações — ele as
executa contra a candidata no formato de instalação.

O alvo é a imagem preservada, não um rebuild: o script confere o SHA-256 do
tar `151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2`,
carrega esse tar no Engine descartável e confere os rótulos `version 0.2.0` e
`revision 97396ded…`. O Engine é um Docker Server 27.5.1 isolado, em container
`docker:27.5.1-dind` fixado por digest, com o diretório de ensaio montado no
mesmo caminho dentro e fora do container: o bind de estado resolvido pelo
Engine interno é o mesmo diretório que o host enxerga. O HOME de ensaio é
descartável; `~/.percival`, `~/.nanobot`, o Percival vivo e o contexto Docker
global não foram tocados.

**Compose de instalação e registry descartável**

O Compose de instalação da Fase 2 continua sendo entrega da Fase 2, na IaC.
O ensaio usou uma cópia de ensaio do mesmo formato, gerada pelo script:
gateway e CLI com a mesma referência `tag@sha256:…` e `platform:
linux/amd64`, um único bind de estado em `/home/nanobot/.percival` em
formato longo com `create_host_path: false`, portas `127.0.0.1:18790` e
`127.0.0.1:8765`, `init: true`, raiz somente leitura, tmpfs,
`no-new-privileges`, usuário `1000:1000`, `mem_limit 2048m` e `memswap_limit
2560m`, parada graciosa de 60 s, e sem `build:` nem socket Docker.

O pull por digest foi ensaiado num registry descartável (`registry:2.8.3`) com
identidade de teste: a candidata foi publicada em
`127.0.0.1:5000/percival-rehearsal/percival-gateway:0.2.0`, sem credencial e
sem o namespace de produção. O registry devolveu um manifesto
`application/vnd.docker.distribution.manifest.v2+json` — não um índice — de
digest `sha256:2b9bceb6…`, e o `config` que ele referencia é o digest de
configuração `sha256:f2a8fcc674ad…` da candidata. As cópias locais foram
removidas antes do pull, e o pull por digest reproduziu o mesmo image ID
`sha256:f2a8fcc674ad…`.

**Propriedades verificadas**

O contrato do Compose renderizado foi conferido antes de qualquer ativação, e
o comportamento foi conferido no container em execução:

- bind de estado único em `/home/nanobot/.percival`, do tipo bind, e nenhuma
  outra montagem; a política `create_host_path: false` foi provada pelo
  comportamento — um estado ausente faz a ativação falhar em vez de ser
  criado pelo daemon;
- usuário `1000:1000` effective, com `init: true`, capabilities zeradas e
  `no-new-privileges`, pelas provas herdadas do I2;
- raiz somente leitura (`ReadonlyRootfs`), conferido no container;
- portas publicadas só em loopback (`HostIp 127.0.0.1` em 18790 e 8765), e o
  endpoint de saúde respondendo no loopback do Engine;
- ausência de socket Docker no gateway: nenhuma montagem do socket, sem
  binário `docker` na imagem e sem `/var/run/docker.sock` no container;
- CLI no perfil explícito `cli`, execução pontual, sem portas, healthcheck ou
  restart, rodando como `1000` sobre o mesmo bind de estado;
- parada graciosa: `compose stop` encerra o gateway com código de saída 0,
  `Init` verdadeiro e `StopSignal` `SIGTERM`, sem SIGKILL (0,72 s).

**Resposta 503 com o WebSocket requerido indisponível**

O listener exigido e indisponível foi reproduzido na candidata viva: com o
canal WebSocket habilitado e um caminho de socket que o container não pode
criar, o canal fica em `failed` e o endpoint de saúde responde **HTTP 503**
com `{"status": "degraded", "process": "alive", "ready": false,
"websocket": "failed"}`. Depois de restaurar a configuração, a mesma rota
volta a responder 200. Esse é o contrato dos testes existentes:
`tests/cli/test_gateway_runtime.py::test_gateway_readiness_is_degraded_when_required_websocket_is_unavailable`
e `tests/cli/test_commands.py::test_gateway_health_endpoint_binds_and_serves_expected_responses`
passaram no checkout (3 testes, 1,65 s) e a mesma expectativa foi observada
no container da candidata.

**Achado lateral**

Ao tentar produzir o caso do listener por uma porta fora da faixa válida, o
gateway encerrou com `ValueError: Port out of range 0-65535` em
`nanobot/cli/webui_support.py:446`, dentro de `_webui_endpoint_reachable`:
`urlparse(...).port` levanta `ValueError` e o caminho de inicialização não a
trata. A falha é real e reproduzível, mas está fora do escopo desta task e
não foi corrigida aqui; ela precisa de decisão e de um teste próprio.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-97396de/install/install-results.json` | 3903 | `10aa67eb4a952de8de0b30a71612c9f9138af845f874cc894aa56f8ad6b54f1f` |
| `.worktrees/artifact-97396de/install/install-compose.yml` | 1759 | `7adffd3075cecba115134a47100498cc3b75f03a37f2a9201195e0c572a06e7e` |
| `.worktrees/artifact-97396de/install/install-compose.rendered.json` | 2712 | `ad78573ab3ebb2a147b5dbad1887e770d2a04840a3885e4e1346d7c52096b8bc` |
| `.worktrees/artifact-97396de/install/install-run.log` | 1211 | `93dae5aa7e94bc4c86f12b57f5fffa87fdb36537ef2e0432271401cbb5c76749` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

O Compose de instalação definitivo, com o registry real e a promoção, continua
sendo da Fase 2 e da Fase 5: este ensaio usou uma cópia de ensaio e um
registry descartável com identidade de teste. A verificação de saúde no
loopback do host pelas portas canônicas, a sessão WebUI autenticada e a
remoção autorizada do Percival vivo ficaram pendentes neste ensaio e foram
executadas depois, no
[ensaio da WebUI](#fase-1--ativação-do-compose-e-webui-pelas-portas-canônicas--2026-12-11).
Push, tag ou publicação continuam pendentes: o `origin/main` do produto
continua em `9fe3ceb6` e nada foi enviado a nenhum remoto.

### Fase 1 — Ativação do Compose e WebUI pelas portas canônicas — 2026-12-11

**Ferramenta e escopo**

O ensaio é o [script novo do produto](../../../scripts/percival-webui-smoke.py),
com o [fixture sintético de provedor](../../../scripts/percival-webui-provider-fixture.py)
ao lado. O script reusa o gerador de Compose do
[ensaio de instalação](../../../scripts/percival-install-smoke.py), sem duplicar a
receita: a única alteração no gerador é o parâmetro `engine_bind`, que separa
o bind de publicação dentro do Engine do bind de host. O smoke do produto
(`tests/webui/test_gateway_webui_smoke.py`) não foi alterado e é o padrão
seguido no percurso WebSocket.

O alvo é a imagem preservada, não um rebuild: o script confere o SHA-256 do
tar `151ef6b40682dad5f73c0f0a9aae3b4861aa97a7786a0dd38d236f6fcd4ffaa2` e
carrega esse tar no Engine descartável, onde reproduziu o image ID
`sha256:f2a8fcc674ad…`. O Engine é um Docker Server 27.5.1 isolado, em
container `docker:27.5.1-dind` fixado por digest, com o HOME de ensaio
montado no mesmo caminho dentro e fora do container. O HOME de ensaio é
descartável e o contexto Docker global não foi tocado.

Antes do ensaio com as portas canônicas, o mesmo script rodou de ponta a
ponta no fixture de sondagem, com a publicação do host remapeada para portas
não canônicas, para que a recusa e a remoção fossem exercitadas só depois
que o percurso estivesse validado. Esse ensaio não tocou o Percival vivo: o
`/health` respondeu 200 durante e depois dele.

**Recusa por porta ocupada, antes da remoção**

Com o Percival vivo ocupando `127.0.0.1:18790` e `127.0.0.1:8765`, a
ativação foi tentada e recusada, sem mutação: o daemon respondeu `bind for
127.0.0.1:8765 failed: port is already allocated`. O `/health` do Percival
vivo continuou respondendo 200, nenhum container do fixture ficou para trás
e nenhuma entrada durável do estado sumiu. A recusa foi observada no mesmo
caminho de ativação que o ensaio usa depois.

**Remoção autorizada da instância viva**

A remoção foi registrada antes de ocorrer: os oito containers da instância
foram inventariados com nome, imagem, id e status — `nanobot-nanobot-gateway-1`
e `nanobot-percival-mcp-broker-1`, do projeto Compose `nanobot`, mais os seis
`positronic-mcp-*` gerenciados pelo broker. O broker e o gateway foram
parados com `docker stop --time 60`, com código 0 nos dois, e os oito
containers foram removidos.

O estado foi preservado: o inventário de `~/.percival` e `~/.nanobot` tinha
1090 entradas antes da remoção e 1089 depois. A única entrada ausente é
`.percival/run/gateway.json`, que o próprio gateway apaga no encerramento
gracioso, e nenhuma entrada durável — `auth`, `config.json`, `sessions`,
`mcp-docker`, `webui`, `cli-apps`, `cron`, `history`, `media` — se perdeu.
Restaurar a instância é decisão separada do operador e não foi feito.

**Ativação e alcance pelas portas canônicas**

O mecanismo de alcance é provisório e fica na fronteira do fixture: o
`--publish` do [percival-disposable-env.sh](../../../scripts/percival-disposable-env.sh)
publica as portas do Engine no loopback do host, e o Compose de ensaio publica
no Engine a partir de todas as interfaces, porque o Engine descartável não é
o host. A garantia de loopback ficou no host: `ss` mostrou `127.0.0.1:18790`
e `127.0.0.1:8765` como únicos listeners, e o Compose de distribuição não
foi alterado. O mecanismo definitivo continua sendo escolha da Fase 2.

O Compose de ensaio é a mesma cópia de ensaio do ensaio de instalação: gateway
e CLI com a mesma referência de imagem, `platform: linux/amd64`, um único bind
de estado em `/home/nanobot/.percival` em formato longo com
`create_host_path: false`, usuário `1000:1000`, `init: true`, raiz somente
leitura, tmpfs, `no-new-privileges`, `cap_drop: ALL`, `mem_limit 2048m`,
`memswap_limit 2560m`, parada graciosa de 60 s, healthcheck no `/health` e
CLI em perfil explícito, sem portas, healthcheck ou restart. O contrato
renderizado foi conferido antes de qualquer `up`.

**Percurso da WebUI**

- `/health` na porta canônica do host respondeu 200 com `{"status": "ok",
  "process": "alive", "ready": true, "websocket": "running"}` **sem
  qualquer configuração de provedor**: o core sobe, o canal WebSocket fica em
  `running` e a página é servida (8827 bytes) com o modelo padrão, ainda não
  configurado;
- `/auth/login` aceitou a senha do verificador gravado no estado descartável
  pelo próprio código da imagem e devolveu o cookie `percival_session`;
- `/webui/bootstrap`, com esse cookie, devolveu `token`, `api_token`,
  `ws_url` (`ws://127.0.0.1:8765/`), `model_name` e `terminal`;
- a WebSocket autenticada respondeu `ready` para `client_id=webui-rehearsal`,
  e `new_chat` produziu `attached` com `chat_id` e `session_updated`: a
  sessão descartável foi aberta pela interface;
- o turno que precisa de resposta foi atendido por um fixture sintético: um
  container descartável no Engine, na rede do Compose, com o alias
  `provider`, servindo o contrato `chat.completion.chunk` com uma resposta
  fixa. A configuração aponta para `http://provider:8080/v1`, com o modelo
  `custom/smoke-model`. O gateway registrou o turno como concluído, com
  `provider=custom`, e a WebUI recebeu `message_accepted`,
  `turn_model_updated`, `delta` com `synthetic-provider-answer`, `stream_end`
  e `turn_end`;
- depois de `compose restart`, o `/health` voltou a 200 e um novo login foi
  necessário, porque as sessões de login vivem em memória: a sessão
  `websocket:c62c2175-…` continuou registrada em `/api/sessions`, e a
  leitura de `/api/sessions/<chave codificada>/webui-thread` devolveu a
  pergunta e a resposta sintética, com o estado persistido no bind de estado.

**Assets empacotados**

A página e os assets servidos são os que a imagem embute: o SHA-256 do
`index.html` servido é
`7b38fe4f59891ced278795775e66cc8cafa505dc812283995701fee9a9b9aafe`, igual ao
de `/app/nanobot/web/dist/index.html` dentro do container em execução. O
`asset-manifest.json` e os três assets de entrada da página
(`assets/index-ByFVOm7h.js`, `assets/react-vendor-CenIYebu.js`,
`assets/clipboard-C_SoI3kI.js`) também conferem byte a byte. Não é um build de
desenvolvimento.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/webui-jaksqqdg/results.json` | 16811 | `63d3831e0b3a263013a046430ee97e702ce25fb8f5c4b94b2e7516290acde6f9` |
| `.worktrees/webui-jaksqqdg/compose.yml` | 1639 | `17148b34f8632ff386334076432d5a646c9ce3d6db77d5a40db9eda3f45fc1f5` |
| `.worktrees/webui-jaksqqdg/compose.rendered.json` | 2672 | `8f09c9a590e8ada1b5c97a24f3908a659c2e57d44806817c66df8d4f059acaff` |
| `.worktrees/webui-jaksqqdg/run.log` | 1300 | `7b4608d2970ed7465296884c788987e1aeb695353e14ee0c978a59ad6552166b` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

A ativação do Compose definitivo, entregue pela entrada Linux com o bundle e
o registry reais, continua sendo da Fase 2 e da Fase 5: este ensaio ativou a
cópia de ensaio da receita de instalação, pelo mesmo gerador do ensaio
anterior. O pull por digest do registry descartável não foi repetido: a
evidência do
[ensaio de instalação](#fase-1--ensaio-de-instalação-no-engine-descartável--2026-12-11),
com o mesmo tar preservado e o mesmo image ID, é reaproveitada por identidade
do artefato. O mecanismo de publicação no host do Compose de distribuição
continua aberto para a Fase 2. A restauração da instância viva não foi feita,
por ser decisão separada do operador. Push, tag e publicação continuam
pendentes: o `origin/main` do produto continua em `9fe3ceb6` e nada foi
enviado a nenhum remoto.

### Decisões do operador sobre os pontos em aberto — 2026-12-11

Bill decidiu em 11/12 sobre os seis pontos que o ensaio da WebUI deixou em
aberto. As decisões valem para o que está registrado aqui:

1. **Restaurar a instância viva no fim da execução do plano, não agora.** As
   Fases 2 e 3 ainda precisam das portas canônicas do host; o estado em
   `~/.percival` e `~/.nanobot` segue preservado e a restauração da instância
   é a última etapa da campanha.
2. **O Compose de distribuição mantém a publicação no loopback do host** —
   `127.0.0.1:18790` e `127.0.0.1:8765` — e o `--publish` do fixture fica
   restrito ao ensaio. Nada muda no Compose de distribuição; a Fase 2
   implementa a entrada Linux sobre essa base e registra no runbook da IaC
   que o caminho de ensaio tem uma camada extra de publicação.
3. **Corrigir agora o defeito de porta inválida.** A correção, os testes e o
   efeito sobre a candidata estão no
   [registro](#fase-1--correção-do-defeito-de-porta-inválida--2026-12-11).
4. **Push dos commits locais para `main`.** `main` é publicado com a conta
   dona; a CI do repositório, parada desde 11/11, volta a rodar.
5. **As credenciais da Fase 5 seguem a sequência de tasks do plano.** Docker
   Hub, token de API da conta dona, ambiente protegido, permissões de Actions
   e o repositório do bundle em SHA-256 continuam sendo ações do operador, na
   ordem do plano.
6. **Reaproveitar a evidência do pull por digest** do
   [ensaio de instalação](#fase-1--ensaio-de-instalação-no-engine-descartável--2026-12-11).
   O pull não foi repetido no ensaio da WebUI; com a candidata reconstruída, o
   ensaio de instalação roda de novo e cobre o pull com a identidade do
   artefato novo.

### Fase 1 — Correção do defeito de porta inválida — 2026-12-11

**Causa raiz**

O defeito observado no ensaio de instalação vinha de duas camadas: a porta do
listener nunca era validada, e a sonda de prontidão da WebUI assumia uma URL
sempre parseável. Com `channels.websocket.port` fora da faixa, o
`urlparse(...).port` levanta `ValueError` em `_webui_endpoint_reachable`
(`nanobot/cli/webui_support.py:446`), dentro do caminho de inicialização, e o
gateway encerrava com a exceção não tratada (`ValueError: Port out of range
0-65535`).

**Correção**

- as sondas de alcance não levantam mais: `_webui_endpoint_reachable` responde
  "não alcançável" para uma URL com porta inutilizável, e
  `_tcp_endpoint_reachable` trata o `OverflowError` de uma porta fora da faixa;
- a faixa vira contrato de configuração: `GatewayConfig.port`, `ApiConfig.port`
  e `WebSocketConfig.port` aceitam de 0 a 65535, e o `--port` da CLI do
  gateway recusa valores fora da faixa;
- o desfecho é o contrato já documentado do produto: com o listener WebSocket
  indisponível, o gateway continua vivo e o `/health` responde 503 `degraded`
  com `websocket: "failed"`, em vez de derrubar o processo.

**Testes**

Quatro testes novos, cada um com caminho alcançável, todos verificados
falhando com o código anterior e passando com o corrigido:

- `tests/cli/test_webui_support.py::test_reachability_probes_treat_an_unusable_port_as_unreachable`;
- `tests/config/test_gateway_config.py::test_listener_ports_outside_the_valid_range_are_refused`;
- `nanobot/channels/websocket/tests/test_websocket_channel.py::test_web_socket_config_port_must_be_in_the_valid_range`;
- `tests/cli/test_gateway_runtime.py::test_gateway_survives_an_out_of_range_websocket_port`.

**Candidata superada**

A correção muda os bytes do produto: a candidata `percival-gateway:0.2.0-97396de`
(image ID `sha256:f2a8fcc674ad…`, tar `151ef6b40682dad…`) **não representa mais
o `main` atual**, e toda a evidência da Fase 1 registrada até aqui — manifesto de
build, SBOM, scan de release, ensaio de instalação e ensaio da WebUI — pertence
à candidata superada. A candidata de lançamento precisa ser reconstruída a
partir do novo SHA, com a versão 0.2.1 que a triagem do scan já apontava, e a
cadeia de evidência refeita: build, SBOM, scan, ensaio de instalação e ensaio
da WebUI. O digest do manifesto publicado só existe depois da promoção da
Fase 5.

**Gates**

`ruff check .` limpo. `basedpyright nanobot` com 0 erros, executado com o
interpretador do venv de ensaio: o `.venv` do checkout está quebrado e faz o
basedpyright resolver 12 738 erros falsos, todos de tipos desconhecidos. O
`pytest` completo deu 9485 passed, 49 skipped e 13 failed; as 13 falhas são
anteriores à correção e do ambiente, não do código tocado aqui: 10 em
`tests/cli/test_session_startup.py` dependem da largura do console (com
`COLUMNS=200` as 13 passam) e 3 em `tests/cli/test_commands.py` dependem do
bundle da WebUI estar desatualizado neste checkout, o que faz o comando
`webui` tentar reconstruir a interface e falhar por falta do `bun`. As 13
falham igual em `9fe3ceb6`, o `origin/main`, e com a correção revertida.

### Fase 1 — Candidata 0.2.1 reconstruída e manifestos de build — 2026-12-11

**Por que a versão mudou**

A candidata corrigida não pode ostentar a identidade da candidata superada:
`percival-gateway:0.2.0-97396de` carrega a revisão `97396ded`, que já não
contém a correção da porta inválida. O metadado local do produto passou
portanto de 0.2.0 para 0.2.1, no commit `fc0fa461`
(`chore(release): bump the product metadata to 0.2.1`), que é a revisão
usada por todo o build registrado abaixo.

**O bump precisou de mais espelhos do que a primeira execução**

A primeira execução do bump trocou só `pyproject.toml`, a entrada do pacote
raiz no `uv.lock` e 42 cabeçalhos de metadados em `.md`. A verificação
fez o bump aparecer como incompleto: sobraram 0.2.0 em `Dockerfile`,
`Dockerfile.mcp-broker`, `docker-compose.yml`, `docker-compose.mcp-broker.yml`,
`README.md`, `docs/README.md`, `docs/agent-runtime-contract.md`,
`docs/kg-migration.md`, `docs/kg-release-notes.md`, `docs/percival-governance.md`,
`AGENTS.md`, `CONTRIBUTING.md`, `nanobot/__init__.py` e nos três scripts de
ensaio e de smoke da CI.

O achado que não é cosmético está em `nanobot/__init__.py`: o literal de
fallback de `_resolve_version()`. A imagem do broker não traz a distribuição
instalada, então `nanobot.__version__` vem desse literal; e o job Docker da
CI afirma, contra o broker, `nanobot.__version__ == '0.2.0'` e, contra o
gateway, `nanobot.__version__ == version('percival-ai') == '0.2.0'`. Sem o
literal corrigido, a candidata 0.2.1 quebraria o próprio job da CI, porque
o rótulo da imagem já responderia 0.2.1. As três asserções foram atualizadas
para 0.2.1 e foram reexecutadas contra as imagens construídas.

As duas ocorrências de 0.2.0 que restam no `main` são afirmações
históricas de 2026-12-06 e foram preservadas com a data; o movimento para
0.2.1 está datado de 2026-12-11 em `AGENTS.md` e em
`docs/percival-governance.md`.

**Candidatas construídas**

| Campo | Gateway | Broker MCP |
|---|---|---|
| Tag local | `percival-gateway:0.2.1-fc0fa46` | `percival-mcp-broker:0.2.1-fc0fa46` |
| Image ID | `sha256:1d217843753c42e877a418bf0a6515700caf9c27e0323bafaf240a530130eb99` | `sha256:871ef5ff04f48da6ede4db477a80ca36068a0c2245e3cc16c4d2555b8df726e7` |
| Plataforma | `linux/amd64` | `linux/amd64` |
| `VERSION` | `0.2.1` | `0.2.1` |
| `GIT_SHA` | `fc0fa46116cf42dac48de0349a3cd8c0d0b7354f` | o mesmo |
| Dockerfile | `Dockerfile` | `Dockerfile.mcp-broker` |
| Bases | quatro `FROM` fixados por digest | uma base fixada por digest |
| Locks | 16 (uv, WebUI e canais) | 2 (uv e requisitos do broker) |
| Contexto | 22,24 MB (transferência do BuildKit) | 11,84 kB |

O build saiu de uma worktree exclusiva e limpa (`.worktrees/fc0fa46`, SHA
`fc0fa461`), nunca da árvore de trabalho, com
`python3 scripts/percival-docker-build.py gateway mcp-broker`. O script leu
`project.version`, tomou `git rev-parse HEAD` como revisão, recusou a árvore
suja e a tag existente, fixou as bases por digest, construiu em `linux/amd64`
e validou os rótulos OCI. O registro ficou em `.worktrees/build-fc0fa46.json`
(SHA-256 `eff46e850…`), fora do checkout, e a worktree permaneceu limpa
durante e depois do build.

**Auditoria do contexto de build**

`scripts/check_docker_context.py --budget-bytes 41943040` (exit 0) gravou
`.worktrees/ctx-fc0fa46/core-context.json` (SHA-256 `985ba6de…`): revisão
`fc0fa461…`, diff de origem vazio, 1209 arquivos, 22 173 082 bytes de
conteúdo exportado (SHA-256 `adfb9743…`), 19 canários sintéticos e **zero
canário vazado**, dentro do orçamento de 41 943 040 bytes.

**Manifestos de metadados**

`scripts/write_docker_ci_manifest.py`, com os mesmos argumentos do job
Docker da CI, aceitou as duas imagens (exit 0):

| Manifesto | SHA-256 | Conteúdo |
|---|---|---|
| `.worktrees/manifest-fc0fa46/gateway-build-manifest.json` | `7fbf628c…` | `source_sha` `fc0fa461…`, image ID `sha256:1d217843…`, `linux/amd64`, versão `0.2.1`, quatro bases fixadas, locks `uv.lock` `fa1d04c0…`, `channel-locks` `8c70128d…` e `webui/package-lock.json` `f0e59130…` |
| `.worktrees/manifest-fc0fa46/broker-build-manifest.json` | `6aeebff0…` | `source_sha` `fc0fa461…`, image ID `sha256:871ef5ff…`, `linux/amd64`, versão `0.2.1`, uma base fixada, lock `docker/mcp-broker-requirements.lock` `3e32e69b…` |

O `repo_digests` que os dois manifestos carregam é o digest local da imagem,
não o de um manifesto publicado: a promoção da Fase 5 é que produz o digest
de registry.

**Verificações independentes nas imagens**

`docker image inspect` confirma, nas duas imagens, `linux/amd64`,
`org.opencontainers.image.version=0.2.1`,
`org.opencontainers.image.revision=fc0fa46116cf42dac48de0349a3cd8c0d0b7354f`,
`source` e `documentation` apontando para `p-bean-labs/percival`, licença `MIT`
e vendor `Positronic Bean Labs`. Dentro do gateway, `nanobot --version`
responde `v0.2.1`, igual ao rótulo e ao `project.version`; as duas asserções
de versão do job da CI passam contra as duas imagens; e a correção da porta
inválida está dentro do artefato: `GatewayConfig`, `ApiConfig` e
`WebSocketConfig` recusam a porta 70000 e `_tcp_endpoint_reachable(70000)`
devolve `False` em vez de levantar `ValueError`.

**Gates no SHA da candidata**

`ruff check .` limpo e `basedpyright nanobot` com 0 erros, este último
executado com o interpretador do venv de ensaio, porque o `.venv` do checkout
está quebrado e produz 12 738 erros falsos. O `pytest` completo deu 9485
passed, 49 skipped e 13 failed: são as mesmas 13 falhas ambientais já
registradas, nenhuma nova. As 10 de `tests/cli/test_session_startup.py`
dependem da largura do console e passam com `COLUMNS=200` (13 passed no
arquivo inteiro); as 3 de `tests/cli/test_commands.py` dependem do bundle da
WebUI, porque o shim `bun` do mise responde `No version is set for shim:
bun` e o comando `webui` tenta reconstruir a interface.

**Higiene da sequência de build**

A primeira construção saiu de um commit que foi reescrito depois, quando os
espelhos que faltavam entraram no mesmo commit de bump. As duas imagens
órfãs (`percival-gateway:0.2.1-4e81408` e
`percival-mcp-broker:0.2.1-4e81408`) e a worktree correspondente foram
removidas do daemon e do git, para que não exista candidata sem revisão
correspondente. Só as imagens do SHA `fc0fa461` permanecem.

**O que não foi executado**

Esta entrada cobre a reconstrução e os manifestos. O SBOM CycloneDX, o scan
de release, o artefato transportável (`docker image save`/`load`), o ensaio de
instalação e o ensaio da WebUI foram executados depois, nas entradas
[SBOM e scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11)
e
[ensaios de instalação e da WebUI](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11).
Push, tag e publicação continuam pendentes: nada foi enviado a nenhum remoto
e nenhum digest de registry existe. A candidata superada `0.2.0-97396de` e seu
tar seguem no daemon e em `.worktrees/artifact-97396de/`, como já registrado.

### Fase 1 — Ensaios de instalação e da WebUI na candidata 0.2.1 — 2026-12-11

**Artefato preservado**

| Campo | Valor |
|---|---|
| Caminho | `.worktrees/artifact-fc0fa46/percival-gateway-0.2.1-fc0fa46.tar` |
| SHA-256 do arquivo | `08c27c23866a9a461c488834d8143b780d47e9cd102b1f892cb74d8d502eb0b9` |
| Tamanho | 260386816 bytes |
| Formato | OCI image layout, produzido por `docker image save` |
| Origem | `percival-gateway:0.2.1-fc0fa46`, o SHA `fc0fa461…` |

**As quatro identidades, separadas**

| Identidade | Valor | Onde |
|---|---|---|
| SHA-256 do arquivo | `08c27c23866a9a461c488834d8143b780d47e9cd102b1f892cb74d8d502eb0b9` | o tar, byte a byte |
| Image ID no host | `sha256:1d217843753c42e877a418bf0a6515700caf9c27e0323bafaf240a530130eb99` | Engine 29.10.1, store `containerd`: digest do índice OCI |
| Digest da configuração | `sha256:5c7c6ecaf1ebcfa9cbcfa1384321be5f428b9e1802d1f8fb2702261977f2c032` | Engine 27.5.1, store `overlay2`: o image ID da candidata carregada |
| Digest do manifesto | `sha256:cd1807958ab6b4944b6d965e3747cb49aa3f7d38c2a156a669ea92dd2cab0cbf` | registry descartável do ensaio, `manifest.v2+json`, não índice |

O valor comparável entre engines é o digest da configuração: a carga do tar e
o pull por digest devolveram os dois `sha256:5c7c6eca…`. O digest do manifesto
pertence ao registry descartável do ensaio, não a um registry publicado: o
digest de publicação só existe depois da promoção da Fase 5.

**Ensaio de instalação no Engine descartável**

O [ensaio de instalação](../../../scripts/percival-install-smoke.py) rodou com o
tar preservado e passou nos 15 checks: Engine `27.5.1` isolado e rootful;
candidata carregada do tar e conferida por rótulo (`version 0.2.1`,
`revision fc0fa461…`); registry descartável `registry:2.8.3` no loopback do
Engine, com identidade de teste `127.0.0.1:5000/percival-rehearsal/percival-gateway`
e tag `0.2.1`; Compose de ensaio com a referência
`…:0.2.1@sha256:cd180795…`; contrato da receita conferido antes da ativação
(um bind de estado, imagem por digest, usuário não root, raiz somente
leitura, portas no loopback, sem socket Docker); estado ausente faz a
ativação falhar em vez de ser criado pelo daemon; pull por digest reproduz o
image ID `sha256:5c7c6eca…`; gateway rodando como `1000:1000` com
`/health` respondendo `{"status": "ok", "process": "alive", "ready": true,
"websocket": "running"}`; herança de root reproduzida e metadados/canais
instalados offline; erro de propriedade e falha de `setpriv` saindo com 1;
perfil `cli` rodando como serviço pontual não root sobre o mesmo bind de
estado; `/health` respondendo **503 degraded** com `websocket: "failed"`
quando o listener exigido está indisponível e voltando a 200 quando ele pode
 binds de novo; parada graciosa com saída 0 e sem SIGKILL em 0,685 s.

**Ensaio da WebUI, sem o Percival vivo**

O [ensaio da WebUI](../../../scripts/percival-webui-smoke.py) precisou de uma
adaptação, porque a instância viva foi removida pelo operador em 11/12 e
fica removida até o fim do plano. A recusa por porta ocupada passa a ser
exercitada contra um listener descartável que o próprio ensaio possui e
liberra nas mesmas portas canônicas — um `PortHolder` que abre e escuta
`127.0.0.1:18790` e `127.0.0.1:8765` — e a remoção da instância viva vira
um registro de "não se aplica", com o motivo, sem tocar em container algum.
A recusa observada é a mesma da rodada anterior, no mesmo caminho de ativação:
`failed to bind host port 127.0.0.1:8765/tcp: address already in use`.

Os 18 checks passaram: HOME de ensaio fora do HOME real e do estado vivo;
inventário da instância viva vazio; recusa sem mutar o estado do operador e
sem entrada durável perdida; ambiente descartável ativo antes da primeira
escrita (HOME, `DOCKER_HOST` e Engine 27.5.1 conferidos); fixture publicado
no loopback do host, com `127.0.0.1:18790` e `127.0.0.1:8765` como únicos
listeners; candidata preservada carregada no Engine descartável; Compose
renderizado pelo gerador do produto e contrato conferido antes da ativação;
verificador de acesso gravado pelo próprio código da imagem, modo `0600`;
**`/health` respondendo 200 com `{"status": "ok", "process": "alive",
"ready": true, "websocket": "running"}` sem qualquer configuração de
provedor**, com a página servida em 8827 bytes; sessão descartável aberta
pela interface (WebSocket `ready` → `attached` + `session_updated`);
fixture sintético de provedor no Engine, na rede do Compose, com o alias
`provider`; turno respondido por ele (`delta` com `synthetic-provider-answer`,
`stream_end`, `turn_end`); releitura da sessão depois de `compose restart`,
com novo login porque as sessões de login vivem em memória; e página e
assets servidos idênticos aos empacotados na imagem — o SHA-256 do
`index.html` é `7b38fe4f59891ced278795775e66cc8cafa505dc812283995701fee9a9b9aafe`,
o mesmo da candidata anterior, e os três assets de entrada conferem
byte a byte.

**Estado do operador**

O inventário de `~/.percival` e `~/.nanobot` tinha 1089 entradas antes do
ensaio e 1089 depois, nenhuma durável perdida, e as duas árvores seguem
intactas. As portas canônicas foram liberadas ao fim e nenhum container do
ensaio ficou para trás no daemon do host.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-fc0fa46/percival-gateway-0.2.1-fc0fa46.tar` | 260386816 | `08c27c23866a9a46…` |
| `.worktrees/artifact-fc0fa46/install/results.json` | 3903 | `2bf649019bd7202d…` |
| `.worktrees/artifact-fc0fa46/install/run.log` | 1221 | `0f4d71530a1f8055…` |
| `.worktrees/artifact-fc0fa46/install/install-compose.yml` | 1759 | `53aaad1f6ccfc76a…` |
| `.worktrees/artifact-fc0fa46/install/install-compose.rendered.json` | 2712 | `7be9e0e605d5af26…` |
| `.worktrees/artifact-fc0fa46/webui/results.json` | 5911 | `d1768f4f2b761d81…` |
| `.worktrees/artifact-fc0fa46/webui/run.log` | 1308 | `0061b10ef660abd6…` |
| `.worktrees/artifact-fc0fa46/webui/compose.yml` | 1639 | `56690a12f7c4832b…` |
| `.worktrees/artifact-fc0fa46/webui/compose.rendered.json` | 2672 | `b7d8ccb217a2c503…` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

O SBOM CycloneDX e o scan de release desta candidata foram executados depois,
no [registro](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11).
Nada foi enviado a nenhum remoto: não houve push de imagem, tag nem
publicação, e o digest de manifesto publicado não existe. A restauração da
instância viva continua sendo decisão do operador e não foi feita.

### Fase 1 — SBOM e scan de release da candidata 0.2.1 — 2026-12-11

**SBOM CycloneDX**

Os dois SBOMs foram gerados do artefato preservado, não do daemon, com
`syft` `anchore/syft@sha256:f65bc0bbd4821ec80e7127ce0eea3861833c29ab38cfe844e5c7adbe5ac7c404`
(linux/amd64), em container com `--network none`, lendo
`docker-archive:/scan/artifact.tar`. O job Docker da CI produz os dois
artefatos — `gateway-sbom.cdx.json` e `broker-sbom.cdx.json` — e os dois
foram refeitos aqui para a candidata 0.2.1.

| SBOM | Bytes | SHA-256 | Serial | Componentes |
|---|---|---|---|---|
| `.worktrees/artifact-fc0fa46/gateway-sbom.cdx.json` | 2044519 | `da0cd68edae4f805…` | `urn:uuid:f588996c-e438-4a98-ad00-d5d1e0265444` | 5125: 255 `library`, 4868 `file`, 1 `application`, 1 `operating-system` |
| `.worktrees/artifact-fc0fa46/broker-sbom.cdx.json` | 966825 | `7e274a9dc1208f41…` | `urn:uuid:9b46266e-b668-4144-92f9-4e2b0835b2a5` | 2761: 95 `library`, 2664 `file`, 1 `application`, 1 `operating-system` |

Os dois são CycloneDX 1.6 gerados pelo Syft 1.24.0, e os rótulos OCI
carregados em `metadata.properties` confirmam a identidade da candidata: no
gateway, `org.opencontainers.image.version=0.2.1` e
`org.opencontainers.image.revision=fc0fa46116cf42dac48de0349a3cd8c0d0b7354f`,
com `source` e `documentation` apontando para `p-bean-labs/percival`, licença
`MIT` e vendor `Positronic Bean Labs`; no broker, os mesmos valores de
versão e revisão, com a descrição própria do broker.

**Scanner, base e alvo**

O scan de release usou o Trivy 0.77.0 nativo (`/usr/bin/trivy`), o scanner
padrão escolhido em R-11, em modo `--offline-scan` e com `--input` para o
arquivo preservado:

```
trivy image --input .worktrees/artifact-fc0fa46/percival-gateway-0.2.1-fc0fa46.tar \
  --offline-scan --scanners vuln,secret,misconfig --format json
```

A base de vulnerabilidades foi atualizada antes do scan
(`trivy image --download-db-only`, exit 0): o metadado permaneceu
inalterado, o que mostra que a base local já era a mais recente publicada —
versão 2, `UpdatedAt 2026-12-11T19:05:46.652929043Z`, próxima atualização
`2026-12-12T19:05:46.652928652Z`, baixada em `2026-12-11T20:49:01Z` de
`mirror.gcr.io/aquasec/trivy-db:2`. O bundle de checks de misconfiguration
é a versão major 2, digest
`sha256:b591e9190cff4aa4e385b1a25bccfd9ecf178d3c77fd194e1410b7ce7e1df058`,
baixado em `2026-12-11T17:49:20Z`.

Nenhum scan desta cadeia recebeu socket do Docker: a candidata foi lida do
tar preservado e a base fixada também, de um tar próprio
(`.worktrees/artifact-fc0fa46/scan/base-debian-trixie-slim.tar`, SHA-256
`2c78f25b08966f7f…`), e não do daemon. A base fixada é a mesma da
candidata: `debian:trixie-slim@sha256:f6b08b09a057…`. O próprio relatório
identifica a imagem lida e o SO, Debian 13.7, e registra a distribuição do
produto instalada: `percival-ai 0.2.1`.

**Resultado**

644 registros de vulnerabilidade: 609 no alvo `debian` e 35 em `python-pkg`,
com 398 identificadores distintos. Nenhum segredo e nenhuma misconfiguration,
o Trivy não detectou arquivo de configuração na imagem. As licenças somam
1056 registros (943 do SO, 113 de Python).

O campo `Status` do Trivy precisa de leitura cuidadosa: para o alvo Debian,
`affected` e `fix_deferred` significam que a distribuição não publicou
correção, e `fixed` significa que existe uma versão corrigida — que a imagem
pode não conter. Por isso a triagem comparou a versão instalada com a versão
corrigida de cada achado, com comparação de versões Debian:

| Situação | Registros Debian | Registros Python |
|---|---|---|
| Sem correção publicada (`affected`, `fix_deferred`) | 359 | 0 |
| Versão instalada anterior à correção | 163 | 35 |
| Corrigido na versão instalada | 87 | 0 |

A exposição somada é de 557 registros (1 CRITICAL, 138 HIGH, 192 MEDIUM,
193 LOW, 33 UNKNOWN); os outros 87 já estão corrigidos na versão instalada.

**Herança da base e exposição introduzida pelo build**

A base fixada foi escaneada com a mesma base de vulnerabilidades: 261
achados, contra 609 da candidata. Duzentos e sessenta e um registros da
candidata são herdados da base com a mesma versão instalada; 348 não têm
correspondência na base, porque o build instala 43 pacotes que a base não tem
— o Trivy contou 121 pacotes na candidata e 78 na base, entre eles `git`,
`bubblewrap`, `libmagic1t64`, a pilha krb5, a pilha curl, o Perl e o
`openssh-client` compilado localmente.

O único CRITICAL exposto é `CVE-2026-60002` em `openssh-client
1:10.6p1-1+local1`, o cliente OpenSSH compilado do upstream 10.6p1 no build:
o advisory é do upstream e não há correção publicada. Os outros três CRITICAL
do `openssh-client` (`CVE-2016-1908`, `CVE-2023-28531`, `CVE-2023-38408`)
têm correção anterior à versão instalada e não são exposição. O VEX aprovado
em E21 é PURL-scoped e limitado a outros image IDs; ele não se transfere
para `sha256:5c7c6ecaf1eb…`.

As 35 dependências Python do produto vêm do `uv.lock`: `filelock 4.2.4`
(correção em 4.2.12 e 4.3.0), `lxml_html_clean 0.4.5` (0.4.7) e `soupsieve
2.10` (3.0.2 e 4.0.0), com 2 HIGH (`CVE-2026-126190`, `CVE-2026-126191`), 8
MEDIUM e 25 LOW. Atualizar esses pinos é mudança de lock, fora do escopo do
scan.

**A distribuição do produto e o matcher do scanner**

O advisory de `CVE-2026-49138` continua na base do Trivy de 11/12 sob o nome
da distribuição `nanobot-ai`, e a base não tem entrada para `percival-ai`: a
candidata instala `percival_ai-0.2.1.dist-info`, então o scanner não reporta
nada para a distribuição do próprio produto. Por E10, a versão corrigida desse
advisory é `0.2.1`, e a candidata está agora em `0.2.1`; o fix upstream
`545294c` ("fix(web): keep safe fetch preflight streaming") é ancestral de
`fc0fa461`. Isto continua a ser efeito do matcher por nome de distribuição,
não prova de que o achado sumiu: a disposição é do owner, e a triagem
documentada não é waiver.

**A exposição é a mesma da candidata superada**

A triagem da candidata 0.2.1 produz um CSV byte a byte idêntico ao da
candidata superada (`7849e8697afa87c1…`, 134922 bytes): a exposição é
inalterada, porque a base fixada e os locks são os mesmos e a correção do
defeito de porta inválida não toca dependência nem base. O script de
triagem foi validado reexecutando-o sobre os dados publicados da candidata
superada, e o resultado reproduz o CSV publicado byte a byte: a classificação
é a mesma, e não uma reinterpretação.

**Política aplicada**

D-4 (2026-11-30) mantém a CI atual com SBOM: não há severidade que reprove
o build e não há lista de exceções nesta etapa. R-11 mantém o Trivy como
scanner padrão, com todas as severidades e a base registrada, e diz que o
scan não aprova VEX, release ou promoção. A-008 exige que CVEs herdados da
imagem base sigam a postura por herança, sem alterar metadata para ocultar
achado e sem reaproveitar waiver de outra imagem.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-fc0fa46/gateway-sbom.cdx.json` | 2044519 | `da0cd68edae4f805…` |
| `.worktrees/artifact-fc0fa46/broker-sbom.cdx.json` | 966825 | `7e274a9dc1208f41…` |
| `.worktrees/artifact-fc0fa46/percival-mcp-broker-0.2.1-fc0fa46.tar` | 69527552 | `d930b54bdf18aae6…` |
| `.worktrees/artifact-fc0fa46/scan/gateway-trivy-vuln-secret-misconfig.json` | 3432162 | `1d881006a03a5405…` |
| `.worktrees/artifact-fc0fa46/scan/gateway-trivy-license.json` | 951789 | `7312b2849558a731…` |
| `.worktrees/artifact-fc0fa46/scan/base-debian-trixie-slim.tar` | 31859200 | `2c78f25b08966f7f…` |
| `.worktrees/artifact-fc0fa46/scan/base-debian-trixie-slim-trivy-vuln.json` | 1357426 | `fef43b9e95283268…` |
| `.worktrees/artifact-fc0fa46/scan/triage-findings.csv` | 134922 | `7849e8697afa87c1…` |
| `.worktrees/artifact-fc0fa46/scan/triage-summary.json` | 3221 | `87c4c56575e00054…` |
| `.worktrees/artifact-fc0fa46/scan/summary-extra.json` | 3146 | `213801b68bb1b58c…` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

O scan de release cobriu a imagem do gateway, que é a candidata promovível; a
imagem do broker recebeu SBOM, mas não foi escaneada. Não houve assinatura
nem atestação — o `cosign` não está instalado no host —, push, tag nem
publicação: nada foi enviado a nenhum remoto e o digest de manifesto
publicado não existe. Não há run remoto da CI neste SHA, porque a CI do
produto não roda desde 11/11. A disposição do owner sobre os achados sem
correção publicada, sobre o advisory da distribuição do produto e sobre os
pinos Python continua pendente, e a restauração da instância viva continua
sendo decisão do operador.

### Fase 1 — Prova do novo bind do gateway na candidata 0.2.1 — 2026-12-11

**O que a prova fecha**

O Plano 09 trocou o diretório de estado da instância de
`/home/nanobot/.nanobot` para `/home/nanobot/.percival` e deixou a validação
da imagem pendente no gate dele. Esta prova fecha essa parte com a candidata
de lançamento, `percival-gateway:0.2.1-fc0fa46`, no SHA `fc0fa461`, sobre o
mesmo tar preservado que o [scan de release](#fase-1--sbom-e-scan-de-release-da-candidata-021--2026-12-11)
e o [ensaio de instalação](#fase-1--ensaios-de-instalação-e-da-webui-na-candidata-021--2026-12-11)
cobriram: `08c27c23866a9a46…`.

**A ferramenta**

O [script novo do produto](../../../scripts/percival-bind-proof.py) herda a
maquinaria do [ensaio de instalação](../../../scripts/percival-install-smoke.py) —
mesmo Engine descartável 27.5.1, mesmo registry descartável, mesmo recipe de
instalação da Fase 2 — e acrescenta só a prova do bind. A imagem entra pelo
tar preservado e sai da receita fixada por digest (`sha256:cd180795…`,
config `sha256:5c7c6eca…`). O recipe renderizado é byte a byte o do ensaio de
instalação (SHA-256 `53aaad1f…`), porque é a mesma geração de Compose.

**Os bytes da candidata**

A imagem carregada responde pelo próprio código, sem rebuild:

| Constante lida na imagem | Valor |
|---|---|
| `nanobot.product.STATE_DIR_NAME` | `.percival` |
| `nanobot.product.CONTAINER_STATE_DIR` | `/home/nanobot/.percival` |
| `nanobot.product.IMAGE_ACCOUNT_HOME` | `/home/nanobot` |

O caminho antigo não aparece: `/home/nanobot/.nanobot` não existe na imagem, o
módulo do produto não contém esse literal, e o `entrypoint.sh` usa
`$HOME/.percival`, nunca `$HOME/.nanobot`.

**O gateway em execução**

Com o container no ar, o próprio processo responde onde está o estado:
`Path.home()` é `/home/nanobot`, `nanobot.product.state_dir()` é
`/home/nanobot/.percival` e `get_config_path()` é
`/home/nanobot/.percival/config.json`. O caminho antigo não existe no
container.

O bind é único: o container tem uma só montagem, o bind de estado em
`/home/nanobot/.percival`, com a origem no diretório de estado do ensaio,
raiz somente leitura, usuário `1000:1000` e nenhum socket do Docker. O
`/health` respondeu `{"status": "ok", "process": "alive", "ready": true,
"websocket": "running"}` e a parada graciosa saiu com código 0, sem SIGKILL.

O estado criado pelo processo chegou ao host por esse bind: o diretório de
estado do ensaio recebeu `cron/`, `run/` com `gateway.json`, `sessions/`,
`webui/` e `workspace/`. Nenhuma árvore legada apareceu ao lado — o
diretório `.nanobot` do home do ensaio não existe.

O `.nanobot` que aparece dentro de `workspace/` é o estado de workspace de um
projeto, que o Plano 09 preserva com o nome antigo por decisão, e não o
diretório de instância.

**Os checks**

Onze checks, todos aprovados: Engine `27.5.1` isolado e rootful; tar
preservado carregado e conferido por rótulo; registry descartável no loopback
do Engine; candidata publicada sob identidade de teste e fixada por digest;
Compose de instalação renderizado com a referência por digest; contrato da
receita (um bind de estado, imagem por digest, não root, raiz somente
leitura, portas no loopback); bytes da candidata resolvendo o estado para
`/home/nanobot/.percival`; gateway rodando sem socket do Docker e com um só
bind; gateway em execução resolvendo o próprio config para
`/home/nanobot/.percival/config.json`; estado da instância chegando ao bind
sem árvore legada ao lado; parada graciosa com saída 0 e sem SIGKILL.

**Arquivos de evidência**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-fc0fa46/bind/results.json` | 4453 | `06ac5bbee46e9203…` |
| `.worktrees/artifact-fc0fa46/bind/compose.yml` | 1759 | `53aaad1f6ccfc76a…` |
| `.worktrees/artifact-fc0fa46/bind/compose.rendered.json` | 2706 | `57157d50342d72e3…` |

Os arquivos ficam fora do checkout, em `.worktrees/`, e não entram no commit.

**O que não foi executado**

O subensaio do perfil com broker — a chamada MCP pelo gestor — não foi
executado aqui e segue no
[Plano 04 da IaC](../../../../positronic-bean-IaC/docs/plans/04-percival-mcp-agentico.md).
O bundle do core contém gateway e CLI: o perfil `cli` do ensaio de instalação
já rodou como serviço pontual não root sobre o mesmo bind de estado. Nada foi
enviado a nenhum remoto: não houve push de imagem, tag nem publicação.

### Fase 2 — Entradas geradas e ensaiadas — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/install_bootstrap.py` | Fonte do bootstrap compartilhado: valida os argumentos, prepara o bundle com `bundle.prepare` e roda o entrypoint sob `preflight.main`. |
| `scripts/build_install_assets.py` | Preparação dos assets: embute as fontes, aplica os templates e acusa deriva com `--check`. |
| `scripts/templates/install-percival.sh` · `.ps1` | Templates das duas entradas. |
| `bootstrap/install-percival.sh` | Asset gerado, 27 993 bytes, SHA-256 `2c2491a7…`. |
| `bootstrap/install-percival.ps1` | Asset gerado, 30 455 bytes, SHA-256 `22ad2996…`. |
| `tests/test_install_assets.py` | Fixtures do fonte e dos assets gerados. |

**Como os assets se comportam**

Cada asset carrega o mesmo bootstrap Python gerado, com cópias byte a byte de
`bundle.py`, `preflight.py` e `install_bootstrap.py` e o SHA-256 de cada uma
no cabeçalho. O interpretador é validado na faixa do produto (`>= 3.11`) antes
de qualquer materialização, e o próprio bootstrap recusa versão inferior ao
iniciar. O código é escrito em diretório privado `0700` com `bootstrap.py`
`0600`, criado antes do download do bundle; a invocação preserva stdin,
stdout, stderr, argumentos e código de saída, e o temporário é removido em
sucesso e em falha recuperável — ele só sobra quando o processo é morto sem
chance de limpeza, e nesse caso o diretório continua privado. `PERCIVAL_PYTHON`
é autoritativo nas duas entradas: não há fallback silencioso para outro
interpretador.

**Ensaios**

Todos em Engine descartável 27.5.1
([percival-disposable-env.sh](../../../scripts/percival-disposable-env.sh)), com
HOME de ensaio fora do HOME do operador. Nada tocou o daemon do host e o
ambiente foi desmontado ao fim.

| Ambiente | Resultado |
|---|---|
| Host, Bash 5.3 e Python 3.14 | 28 testes, 4 pulados por ausência de `pwsh` |
| Bash 3.2.57, a linha do macOS, em container | 12 testes, 4 pulados |
| PowerShell 7.4.6 x64, Debian 12, em container | 12 testes, incluindo os 4 do asset `.ps1` |
| ShellCheck `koalaman/shellcheck@sha256:c9a9cafa…`, `--shell=bash` | exit 0 nos dois scripts shell |

As fixtures provam: execução fora do checkout; stdin, stdout, stderr,
argumentos com espaço, aspas e string vazia, e o código de saída 7
preservados; `bootstrap.py` `0600` em diretório `0700` e remoção do
temporário em sucesso e na recusa de proveniência; recusa de interpretador
abaixo do piso sem chamar `gh` nem o preflight; e a igualdade entre os assets
commitados e o que o gerador produz, com o mesmo bootstrap nos dois.

**Defeito encontrado no ensaio e corrigido**

A entrada PowerShell caía para o próximo interpretador quando
`PERCIVAL_PYTHON` falhava na validação, o que executaria a instalação com um
interpretador que o operador não escolheu. A correção torna `PERCIVAL_PYTHON`
a única candidata quando definida, com recusa explícita, e o ensaio sob
PowerShell 7 passou a provar essa recusa.

**O que não foi executado**

Nada rodou em Windows real: a entrada `.ps1` foi exercitada em PowerShell 7
x64 sobre Linux, então caminhos com drive e barras invertidas, a ACL do
diretório temporário e o transporte por named pipe continuam sem prova. Nada
rodou em macOS real: o ensaio usou Bash 3.2.57 em Alpine, com `mktemp` do
busybox e não o do BSD. O payload continua sendo o entrypoint Bash do bundle
schema 1; o schema 2, a atestação, os quatro avisos, os modos de inspeção e a
composição de distribuição são tasks seguintes da Fase 2. Os logs de ensaio
ficam em `.worktrees/iac-install-assets/`, fora do checkout. Nada foi enviado
a nenhum remoto: não houve push, tag nem publicação.

### Fase 2 — Requisitos de host e resolução do interpretador — 2026-12-12

**O que foi entregue na IaC** (commit `0d1e0cb`, sobre `885b45b`)

| Arquivo | Papel |
|---|---|
| `scripts/install_bootstrap.py` | Checagem dos requisitos de host antes de qualquer efeito: Python selecionado, CLI do Docker, Compose v2 e GitHub CLI, com orientação específica por ferramenta. |
| `scripts/templates/install-percival.ps1` | Plataforma lida do runtime, sem a variável automática que só existe no PowerShell 7. |
| `scripts/templates/install-percival.sh` | Resolução de `python3` e terminal preservado documentados no cabeçalho. |
| `scripts/build_install_assets.py` | Piso de Python derivado da fonte do bootstrap, sem literal duplicado. |
| `docs/install-entry-assets.md` | Resolução do interpretador, requisitos de host, orientação de cada recusa e o que foi ensaiado. |
| `tests/test_install_assets.py` · `tests/test_preflight.py` | Recusas por requisito nas três entradas; dublê do Docker com as sondas de versão. |
| `bootstrap/install-percival.sh` | Asset regerado, 32 929 bytes, SHA-256 `47ae9d24…`. |
| `bootstrap/install-percival.ps1` | Asset regerado, 35 874 bytes, SHA-256 `4e266782…`. |

**Como os requisitos se comportam**

As checagens rodam antes do download do bundle, antes do claim do daemon e
antes de qualquer escrita de estado. Cada sonda é somente leitura, não
imprime nada em sucesso e nunca lê a entrada padrão, de modo que o terminal
continua preso ao payload para passos interativos como `auth init`. A recusa
imprime uma linha afirmando que nada foi baixado, nenhum recurso Docker foi
reservado e nenhum estado foi alterado, depois uma linha por requisito
faltante, e sai com código 2. Todos os requisitos faltantes são relatados na
mesma execução; o Compose só é sondado quando a CLI do Docker responde.

A resolução do interpretador ficou documentada: no Unix, `PERCIVAL_PYTHON` é
autoritativo e, sem ele, usa-se `python3` do `PATH`; no Windows,
`PERCIVAL_PYTHON` é autoritativo e, sem ele, a ordem é `py -3.12`, `py -3` e
`python`, com `py -3.12` como referência documentada. A versão selecionada é
validada contra o piso do produto (`>= 3.11`) antes de materializar o
bootstrap, e o bootstrap gerado recusa de novo uma versão inferior ao iniciar.
A entrada Windows usa Python e Docker CLI do próprio Windows e não chama WSL
nem shell POSIX.

**Defeito encontrado e corrigido**

A entrada PowerShell decidia a plataforma com `$IsWindows`, que não existe no
Windows PowerShell 5.1. Como o exemplo do Plano 02 chama `powershell`, nesse
host a entrada cairia no ramo POSIX: resolveria `python3`/`python` em vez de
`py -3.12` e tentaria `chmod` no diretório temporário. A plataforma agora vem
do runtime (`[System.Environment]::OSVersion.Platform`), e a entrada passou a
ser coerente com o `powershell` que o exemplo chama — o que continua sem prova
em Windows real.

**Exemplo do Plano 02**

O exemplo **não** foi trocado para `pwsh`. A troca depende de a matriz
qualificar PowerShell 7 no Windows, e a única execução de PowerShell 7 até
aqui foi sobre Linux, em container. O exemplo segue com `powershell`, e a
entrada foi ajustada para esse host. A troca para `pwsh` continua pendente de
qualificação e precisa acontecer antes de copiar o exemplo para a página.

**Ensaios**

Todos em Engine descartável 27.5.1, com HOME de ensaio fora do HOME do
operador; o daemon do host não foi tocado.

| Ambiente | Resultado |
|---|---|
| Host, Bash 5.3, Python 3.14.10 | 38 testes, 7 pulados por ausência de `pwsh` |
| Host, Python 3.11.18 | 38 testes, 7 pulados |
| Host, Python 3.12.14 gerenciado pelo `uv` | 38 testes, 7 pulados |
| Bash 3.2.57 com Python 3.14.11, em container | 22 testes, 7 pulados |
| PowerShell 7.4.6 x64 com Python 3.11.2, em container | 22 testes, todos executados |
| ShellCheck `koalaman/shellcheck@sha256:c9a9cafa…`, `--shell=bash` | exit 0 nos dois scripts shell |
| Conta limpa sem CLI do Docker e sem `gh`, nas duas entradas | orientação específica, saída 2, sem temporário e sem estado |

As fixtures provam, nas três entradas: recusa por CLI do Docker ausente, por
Compose v2 ausente — nomeando `docker-compose` v1 quando ele está no `PATH` —
e por `gh` ausente, cada uma sem pedir proveniência, sem tocar o preflight e
sem rodar o payload; e que os assets commitados continuam iguais ao que o
gerador produz. A conta limpa foi exercitada em container, nas duas entradas,
com um bundle inexistente como argumento: a recusa acontece antes de qualquer
tentativa de aquisição. No HOME da entrada PowerShell aparecem apenas `.cache`
e `.local`, criados pelo próprio `pwsh` — uma sonda isolada, sem o instalador,
produziu as mesmas duas entradas.

**O que não foi executado**

Nada rodou em Windows real: caminhos com drive e barras invertidas, ACL do
diretório temporário, named pipe e o próprio Windows PowerShell 5.1 seguem sem
prova. Nada rodou em macOS real. Os avisos de daemon indisponível e de
`OSType` diferente de `linux`, e a versão em pt-BR, inglês e espanhol com a
precedência de `LC_ALL`, `LC_MESSAGES`, `LANG` e `$PSUICulture`, são a task
seguinte. O payload de schema 2 passou a ser `install.py`; a leitura do
schema 1 permanece. Os logs de ensaio ficam em
`.worktrees/iac-install-assets/`, fora do checkout.
Nada foi enviado a nenhum remoto: não houve push, tag nem publicação.

### Fase 2 — Bundle schema 2 e empacotador — 2026-12-12

**O que foi entregue na IaC** (commit `63b97e7`, sobre `0d1e0cb`)

| Arquivo | Papel |
|---|---|
| `scripts/bundle.py` | Schema 2 com entrada fixa `install.py`, conferência sintática por `ast.parse` e o mesmo extrator do schema 1. O schema 1 continua com `bash -n`. |
| `scripts/package_bundle.py` | Empacotador. Lê a ficha da candidata e a revisão da IaC e grava o archive. |
| `scripts/install_bootstrap.py` | O schema escolhe o interpretador: Bash no schema 1 e o Python já aceito no schema 2. |
| `docs/deployment-bundle-v2.md` | Contrato dos três arquivos do payload, da igualdade e dos nomes recusados. |
| `docs/deployment-bundle-v1.md` | A leitura v1 permanece; o texto aponta o schema 2. |
| `tests/test_bundle.py` · `tests/test_package_bundle.py` | Colisão de caixa, nome reservado, nome alternativo no Windows, hash divergente e identidade divergente. |
| `bootstrap/install-percival.sh` | Asset regerado, 44 440 bytes, SHA-256 `142631e72310df29…`. |
| `bootstrap/install-percival.ps1` | Asset regerado, 47 385 bytes, SHA-256 `bd4dcbc247c5fae8…`. |

**Contrato do payload**

O archive schema 2 publica em `p-bean-labs/positronic-apps` e traz exatamente
`install.py`, `release.json` e `compose/core.yml`, todos listados no
manifesto com SHA-256. A ficha da candidata fornece produto, versão, revisão
do produto, referência OCI e plataforma. A revisão da IaC entra à parte. O
manifesto, `release.json`, as duas imagens do modelo Compose e as constantes
que `summary()` exibe têm de ser a mesma identidade. O modelo Compose fixa
`gateway` e `nanobot-cli` na mesma referência `tag@sha256:…` e em
`linux/amd64`. Ele não é a receita de distribuição: portas, mounts e limites
continuam na task seguinte. A tag OCI é a versão ou começa com `<versão>-`.

A validação do Python não importa nem executa a entrada. Uma fixture grava
um arquivo se o módulo fosse executado; o arquivo não aparece. O download
HTTPS, os limites de tamanho, a lista exata, os hashes e a extração de
arquivos regulares são os do schema 1. Colisão de caixa, `NUL.txt` e um
componente com ponto final são recusados antes da extração.

**Ensaio**

`python3 -m unittest tests/test_bundle.py tests/test_package_bundle.py tests/test_preflight.py tests/test_install_assets.py`: 45 testes, 7 pulados, exit 0. Os 7 pulados são os que já dependiam de `pwsh` no host. Não houve download, atestação, pull nem publicação.

**O que não foi executado**

A ficha usada no teste é sintética. A candidata `0.2.1-fc0fa46` ainda não foi
empacotada com o digest homologado `sha256:cd1807958ab6b494…`, porque esse
digest é de registry descartável e a publicação continua na Fase 5. Nada foi
enviado a nenhum remoto.

### Fase 2 — Atestação offline — 2026-12-12

**O que a preparação mostrou**

`gh` com `GH_CONFIG_DIR` vazio e sem `GH_TOKEN` responde que é preciso fazer
login (exit 4) antes de consultar a API. O download anônimo por HTTPS do
asset continua sem `Authorization`. A atestação passou a ser o asset
`<arquivo>.tar.gz.attestation.jsonl` da mesma tag. A raiz Sigstore/GitHub
está no script, em base64, com SHA-256
`b751601b8a079b8cbacff365715fa4f4dd769f90aed105cf517debc3903fcd91`.

**Publicação de prova em `p-bean-labs/positronic-apps`**

O repositório saiu do vazio. O workflow
`.github/workflows/attest-bundle.yml` usa
`actions/attest-build-provenance` no commit `4d101475`. A tag `v0.0.1`
(commit `1d42a15804bda627…`) atestou o arquivo, mas `gh release create`
falhou por falta de checkout. A tag `v0.0.2` (commit
`b31c7d160984eede57335d9ab33abed33ae7c08a5bea0ca13cdbdb1e5c5b09cf`, run
`48977261891`) publicou `probe.tar.gz` (SHA-256 `cfa2fd9c4b1cee1c…`, 54
bytes) e `probe.tar.gz.attestation.jsonl`. Não é release do produto.

**Verificação sem conta**

Com perfil limpo, `gh attestation verify` aceitou o par usando `--bundle`,
`--custom-trusted-root`, o workflow `attest-bundle.yml` e
`refs/tags/v0.0.2`. O certificado verificado traz
`sourceRepositoryIdentifier` `1492901350`, a ref da tag e o
`buildSignerURI` do workflow. O arquivo com um byte a mais e a ref
`refs/tags/v9.9.9` foram recusados. Um `gh` falso que devolve o id `1`
também é recusado pelo bootstrap.

**Ensaio na IaC**

`python3 -m unittest tests/test_bundle.py tests/test_package_bundle.py tests/test_preflight.py tests/test_install_assets.py tests/test_attestation_offline.py`: 50 testes, 7 pulados, exit 0. Os assets foram regerados: `install-percival.sh` 103167 bytes, SHA-256 `5df85a1b286ed742…`; `install-percival.ps1` 106112 bytes, SHA-256 `3096a3ffd2f3870e…`. Commit da IaC: `020a77d`. Nada foi enviado ao remoto da IaC nem ao remoto do plano.

### Fase 2 — Modos do instalador — 2026-12-12

O bootstrap passou a ter quatro percursos sobre os mesmos assets. `--inspect`
baixa ou lê o arquivo, verifica a atestação e faz uma consulta somente leitura
(`docker info`). Termina com `result=inspected` e saída 0, sem payload, pull,
claim ou escrita de estado. No terminal, sem `--non-interactive`, o guia pede
`yes` antes do download e usa a mesma operação protegida. `--non-interactive`
e `--operation install|update|recover` são o percurso de automação. No
PowerShell, `-Inspect`, `-NonInteractive` e `-Operation` viram essas flags.

A linha estável é `result=<nome> state=<estado>`, seguida de
`diagnosis stage=<etapa> action=<retomada>`. A etapa é impressa antes do
download, do pull e da espera de saúde.

| Resultado | Estado | Saída |
|---|---|---|
| `inspected` | `inspected` | 0 |
| `prepared` | `awaiting-password` | 10 |
| `activated` | `healthy` | 0 |
| `recovered` | `recovered` | 0 |
| `reconciliation` | `reconciliation-pending` | 11 |
| `refused` | `refused` | 2 |

A saída 0 é a classe de sucesso. A automação separa inspeção, ativação e
recuperação pelo `result=`. As entradas reservadas `PERCIVAL_FIXTURE_RESULT`
(`awaiting-password`, `healthy`, `refused`, `recovered`,
`reconciliation-pending`), `PERCIVAL_FIXTURE_STAGE` e
`PERCIVAL_FIXTURE_GUIDED` não dispensam a verificação, inclusive com
`--bundle-file`. O corpo real de pull, saúde e senha continua nas tasks
seguintes de Compose e credencial; até lá a operação sem fixture executa o
payload sob o claim já existente.

`python3 -m unittest tests/test_bundle.py tests/test_package_bundle.py tests/test_preflight.py tests/test_install_assets.py tests/test_attestation_offline.py`: 57 testes, 8 pulados, exit 0. Os 8 pulados dependem de `pwsh`, ausente neste host; o mapeamento PowerShell foi conferido no texto do asset. Assets regerados: `install-percival.sh` 111453 bytes, SHA-256 `e02e3a799a4799ff2370cc29aea07e1b9a7e653ae7c40177ab3265e6abb360e9`; `install-percival.ps1` 115195 bytes, SHA-256 `01ec39f7105a9c299220fe9f17e5ed5f5dfacddba7c292292ab7ed37fd84cffd`. Commit da IaC: `e2d2854`. Nada foi enviado ao remoto da IaC nem ao remoto do plano.

### Fase 2 — Compose de distribuição — 2026-12-12

O bootstrap renderiza a receita a partir de `release.json`. Gateway e CLI
recebem a mesma referência `tag@sha256:…` e `platform: linux/amd64`. O bind
de estado é longo, com `create_host_path: false`, em
`/home/nanobot/.percival`. As portas são `127.0.0.1:18790` e
`127.0.0.1:8765`. Os dois serviços ficam com `init: true`, raiz somente
leitura, tmpfs, `cap_drop: ALL` e `no-new-privileges`, e com usuário
numérico diferente de root. O gateway conserva `gateway`,
`PERCIVAL_DOCKER_GATEWAY_HOST=0.0.0.0`, 60 s de parada,
`mem_limit: 2048m` e `memswap_limit: 2560m`. O CLI fica no perfil `cli`,
sem portas, healthcheck ou restart.

O projeto, o arquivo, o diretório e o env file são explícitos. `COMPOSE_*`
e `DOCKER_DEFAULT_PLATFORM` saem do ambiente desse comando, e o `.env` ao
lado da receita não é lido. `docker compose config --quiet` e o JSON rodam
antes do pull. A avaliação exige os dois serviços, o digest, a plataforma,
o usuário, as portas, o bind, os privilégios e a ausência de `build:` e de
socket Docker. Os testes de integração reaplicam
`check_compose_contract.py` sobre o JSON renderizado. O pull é o digest
fixado, com `compose pull --ignore-buildable`. A ativação seguinte usa
`up --no-build --pull never` e `run --rm --no-build --pull never`. O
gateway não foi iniciado: senha e espera de saúde continuam nas tasks
seguintes. Caminhos com espaço, `C:\Users\Bill User\…` e `D:/…` foram
renderizados e conferidos no JSON.

O core recusa backend que não seja Linux e Engine anterior a 28.0.0, porque
a Docker documenta alcance no mesmo segmento L2 antes dessa versão. O gate
27.x do broker permanece no Plano 04. No ensaio deste host o Engine aceito
foi **29.10.1**, `OSType` `linux`, backend de armazenamento `overlayfs`,
sistema Omarchy. `compose create --no-build --pull never` aplicou
`HostConfig.Memory` 2147483648 e `MemorySwap` 2684354560. Um listener em
`127.0.0.1:39876` aceitou conexão no loopback e recusou `192.168.0.227`,
o endereço global da máquina. O container de prova foi removido. As portas
canônicas não ficaram ocupadas.

`python3 -m unittest tests/test_bundle.py tests/test_package_bundle.py tests/test_preflight.py tests/test_install_assets.py tests/test_attestation_offline.py tests/test_distribution_compose.py`: 66 testes, 8 pulados, exit 0. Os 8 pulados dependem de `pwsh`. Assets regerados: `install-percival.sh` 133785 bytes, SHA-256 `0aa81d9d6d825ecad32d1f7b7355d495ceb8f175eeec66173dbba129fc69853c`; `install-percival.ps1` 137527 bytes, SHA-256 `7d18eee54b7c132959e7bd169c22b0cbdd0bd44aea9cf2653a187230398c4960`. Commit da IaC: `c41dfa7`. Nada foi enviado ao remoto da IaC nem ao remoto do plano.

### Fase 2 — Contexto e endpoint do Engine — 2026-12-12

O instalador faz uma consulta `docker context inspect` e não muda o
contexto global. A partir daí, Compose, preflight, payload, recuperação
e a remoção do writer usam o mesmo `--host` e o mesmo Engine ID. A
identidade é relida antes da primeira mutação, na retomada, antes da
etapa de saúde e antes de apagar o writer. Se o ID mudar, a exclusão
permanece e a operação é recusada.

`DOCKER_HOST` sozinho seleciona o endpoint deste processo. Junto com
`DOCKER_CONTEXT`, os dois têm de apontar para o mesmo endpoint. O
transporte aceito é um socket Unix que existe no host ou, no Windows,
`npipe:////./pipe/<nome>`. TCP, SSH e backend de containers Windows são
recusados.

O mecanismo do ensaio é `--expose-loopback` em
`scripts/percival-disposable-env.sh`. O Compose de distribuição continua
publicando `127.0.0.1`. O fixture publica essas portas no loopback do
host e, no namespace do Engine descartável, redireciona o que chega no
endereço do container para `127.0.0.1`. O HOME de ensaio é montado no
mesmo caminho absoluto. Ele não pode ficar em `/tmp`: a imagem do Engine
descartável monta um tmpfs ali e esconde o socket.

No ensaio deste host o contexto global permaneceu `default`. O socket
`unix://…/.engine/docker.sock` respondeu o Engine `d40cdc68-0a05-49fa-9f5c-5e1007e4146e`,
versão 27.5.1, `OSType` linux, nas duas leituras. Um bind de
`$HOME/.percival` resolvido pelo Engine interno leu o mesmo arquivo que
o host gravou. Um listener em `127.0.0.1:18790` dentro do Engine aceitou
conexão em `127.0.0.1:18790` do host. A política do core continuou
recusando a ativação nesse 27.5.1. O fixture foi removido e o contexto
global seguiu `default`.

`python3 -m unittest tests/test_bundle.py tests/test_package_bundle.py tests/test_preflight.py tests/test_install_assets.py tests/test_attestation_offline.py tests/test_distribution_compose.py tests/test_engine_selection.py`: 74 testes, 8 pulados, exit 0. Assets regerados: `install-percival.sh` 144620 bytes, SHA-256 `41dd56a9fcd495092fa491ed381858cc87ffbe5f0616b2785fac3891a54e032e`; `install-percival.ps1` 148362 bytes, SHA-256 `5ec07b63627936678bf2f2a2d19bd2f6eac2e4e12566f8b9a684d61fda795663`. Commit da IaC: `abcaa52`. O mecanismo do fixture está no commit `286bdd1e`. Nada foi enviado ao remoto da IaC nem ao remoto do plano.

### Fase 2 — Avisos localizados e recusas sem efeitos — 2026-12-12

Executado no commit da IaC `193e402` (`test installer refusal warnings across locales`).
O bootstrap e os assets publicados agora selecionam o idioma pela precedência
`LC_ALL`, `LC_MESSAGES`, `LANG` e, no adaptador PowerShell, `$PSUICulture`;
prefixos `pt` e `es` escolhem pt-BR e espanhol, enquanto valores vazios,
`C`, `POSIX` ou desconhecidos usam inglês. Os quatro avisos foram cobertos:
CLI Docker ausente, daemon inacessível, backend de containers não Linux e
Compose v2 ausente, incluindo a nota traduzida para `docker-compose` v1.

`python3 -m unittest discover -s tests -p test_install_assets.py`: 38 testes,
10 pulados, exit 0. A suíte completa `python3 -m unittest discover -s tests`:
88 testes, 10 pulados, exit 0. As fixtures verificam saída 2, ausência de
`stage=pull`, ausência de claim e de estado gravado e ausência de execução do
payload em cada recusa. O teste de precedência simula também `$PSUICulture`,
e os assets Shell/PowerShell são conferidos byte a byte contra o gerador.
`pwsh` não está instalado neste host; a execução direta do adaptador Windows
permanece uma prova posterior, embora seu código nativo e o encaminhamento de
`$PSUICulture` tenham sido validados estaticamente e pelo asset gerado.

### Fase 2 — Apple Silicon: plataforma e prova curta do CLI — 2026-12-12

Executado no commit da IaC `9612802` (`probe Apple Silicon CLI with explicit platform`).
O pull direto agora envia `--platform linux/amd64`, além da plataforma já fixada
nos dois serviços Compose. Antes de iniciar o gateway ou criar o bind de
`~/.percival`, o instalador executa `docker run --rm --pull never --platform linux/amd64`
com o CLI e o comando `status`. Essa prova não contém `--volume` nem `--mount`
e usa `--pull never` depois do pull explícito do digest local.

Falhas de `exec format`, manifesto/plataforma, emulação ou compartilhamento são
recusadas na etapa `probe` com orientação para revisar virtualização, emulação
e compartilhamento de arquivos no Docker Desktop. O teste unitário confirma a
mensagem e a ausência de bind; a execução real em Apple Silicon continua
dependente de uma máquina Apple Silicon com Docker Desktop, que não está
disponível neste host.

Validação: `python3 -m unittest discover -s tests` — 90 testes, 12 pulados,
exit 0. A matriz específica de Compose/instalação teve 49 testes, 11 pulados,
exit 0. Nenhuma imagem real foi puxada nem houve inicialização de dados nesta
execução local.

### Fase 2 — Exclusão do preflight — 2026-12-12

**O que foi entregue na IaC** (commit `f01ca5c`, sobre `bcdd854`)

| Arquivo | Papel |
|---|---|
| `scripts/preflight.py` | Writer primeiro; claim resolvido sob exclusão; validação por ID; falha de consulta distinta de ausência; recusa de mais de um ID; remoção do writer pelo ID criado. |
| `docs/preflight.md` | Contrato compartilhado reescrito com a ordem e as garantias. |
| `tests/test_preflight.py` | Dublê com IDs e listagem por nome; quatro testes novos. |
| `bootstrap/install-percival.sh` | Asset regerado, 156 338 bytes, SHA-256 `ec4d667a…`. |
| `bootstrap/install-percival.ps1` | Asset regerado, 160 429 bytes, SHA-256 `ec151ae4…`. |

**Mecanismo atômico validado no Engine**

Em Engine descartável 27.5.1, doze criações concorrentes de rede com o mesmo
nome produziram exatamente uma rede; as onze perdedoras receberam
`network with name … already exists`. A criação por nome é, portanto, a
aquisição atômica disponível, e ela passou a ser o writer. A sequência
consulta → criação → inspeção continua sem garantia própria, e por isso roda
com o writer já tomado. O filtro `name=` da listagem casa por substring, então
a listagem é lida inteira e comparada por nome exato.

**Como o percurso ficou**

Uma consulta somente leitura recusa um claim de outra instalação antes de
qualquer mutação. Em seguida o writer é criado e validado pelo ID devolvido.
Com a exclusão tomada, o claim é consultado por nome exato, criado quando
ausente e validado pelo ID que o Engine reportou — nome, owner, instalação e
Engine ID. O payload roda sob a mesma exclusão e o writer é removido pelo ID
que este processo criou, no Engine fixado. Falha de consulta interrompe a
operação e não é lida como ausência; mais de um ID para o mesmo nome é
recusado.

**Ensaios**

`python3 -m unittest discover -s tests` na IaC: 94 testes, 10 pulados,
exit 0; os 10 pulados dependem de `pwsh`. No Engine descartável 27.5.1
(`a2ce9207-8019-4812-86d1-df803728e3e8`), uma instalação `percival-local`
saiu com 0 e deixou o claim com os três labels, o `daemon-id` igual ao Engine;
um ID diferente foi recusado sem alterar o daemon e sem rodar o payload; duas
invocações sincronizadas com o mesmo ID alcançaram o trecho protegido uma
única vez, com o claim preservado e nenhum writer residual.

**Produto**

`tests/mcp_docker/test_a011_consumer.py` continuava sob o mesmo preflight, sem
segunda implementação de lock, mas o dublê não respondia `context inspect` e
o teste já falhava antes desta task, desde o commit `abcaa52` da IaC. O dublê
foi atualizado para o contrato atual — contexto, listagem por nome e inspeção
por ID — e o teste passou a passar contra o preflight compartilhado.

**O que não foi executado**

O ensaio formal de duas invocações sincronizadas com IDs distintos, erro de
inspeção e interrupção com filho ativo, e a atualização do runbook de writer
residual continuam na task seguinte. Nada rodou em Windows ou macOS reais.
Nada foi enviado a nenhum remoto: não houve push, tag nem publicação.

### Fase 2 — Interrupção, inspeção e runbook — 2026-12-12

**O que mudou no preflight compartilhado** (IaC)

| Arquivo | Papel |
|---|---|
| `scripts/preflight.py` | SIGINT, SIGTERM e SIGHUP viram exceção; o comando protegido é encerrado e esperado antes da remoção do writer; os sinais ficam retidos durante `network create` e `network rm`, para que o processo sempre saiba o ID que criou; um writer próprio que não pode ser verificado é liberado pelo próprio ID; a saída é 128 + sinal, sem traceback. |
| `docs/preflight.md` | Contrato atualizado com a semântica de interrupção e a seção de runbook para writer residual. |
| `tests/test_preflight.py` | Dublê com falha de inspeção por nome e sonda de ordem; três testes novos. |
| `bootstrap/install-percival.sh` | Asset regerado, 160 511 bytes, SHA-256 `888cd6b7…`. |
| `bootstrap/install-percival.ps1` | Asset regerado, 164 602 bytes, SHA-256 `e2e10608…`. |

**Ensaios no Engine descartável 27.5.1** (`dab8938b-c029-45ab-871a-f91f57714115`)

Duas invocações com o mesmo ID, em sobreposição determinística e em lançamento
simultâneo: exatamente uma alcançou o trecho protegido; a outra saiu com 2 e
`active or stale writer lock`, sem executar o comando. O claim ficou preservado
e não sobrou writer.

Duas invocações com IDs distintos: exatamente uma alcançou o trecho protegido.
Na sobreposição determinística a perdedora foi recusada na consulta somente
leitura, com `already claimed`; no lançamento simultâneo, na aquisição do
writer. O claim ficou com o ID vencedor e a identidade do Engine não mudou.

Erro de inspeção injetado no writer recém-criado: recusa com `cannot inspect`,
nenhum comando executado, writer removido pelo ID de 64 caracteres que o Engine
devolveu e daemon sem claim. Erro de inspeção no claim, já sob exclusão: recusa,
writer removido pelo próprio ID e claim preservado.

Interrupção com filho ativo — SIGTERM, SIGINT no processo, SIGINT no grupo de
processos e SIGHUP: o filho terminou antes de o writer ser removido, o que a
sonda do duplo do CLI registrou como `gone` no instante do `network rm`; o
writer foi removido pelo ID próprio; claim e `daemon-id` permaneceram intactos.

Antes desta correção, o mesmo ensaio com SIGTERM deixava writer residual e o
filho órfão continuava rodando até o fim; com SIGINT o writer era liberado, mas
o processo encerrava por sinal e imprimia traceback.

SIGKILL no preflight com filho ativo: writer residual, filho órfão ativo e a
execução seguinte recusada sem alterar o daemon. Removido o ID exato, a mesma
instalação voltou a concluir com 0 e o claim preservado.

**Runbook**

`docs/preflight.md` ganhou a seção `Runbook -- intervening on a residual
writer`, com as provas exigidas antes de qualquer remoção: identificar a rede por
ID, porque o filtro `name=` casa por substring; ler os três labels e conferir o
`daemon-id` contra o Engine em uso; provar que nenhum processo do instalador está
rodando e que nenhum container está ligado àquela rede; conferir o claim; remover
apenas o ID registrado; reexecutar com o mesmo ID de instalação.

**Validação**

`python3 -m unittest discover -s tests` na IaC: 97 testes, 10 pulados, exit 0;
os 10 pulados dependem de `pwsh`. Assets em sincronia por `--check`. No produto,
`tests/mcp_docker/test_a011_consumer.py` continua passando contra o preflight
compartilhado. Os três testes novos falham contra um preflight anterior e passam
contra o atual. Nada rodou em Windows ou macOS reais. Nada foi enviado a nenhum
remoto: não houve push, tag nem publicação.

### Fase 2 — Registro privado e preparação do estado — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/installation_record.py` | Local e formato fixados do registro privado, decisão `new`/`resume`/`reconcile`, criação exclusiva e o stage protegido que prepara o estado sob a exclusão. |
| `scripts/install_bootstrap.py` | Gate do registro antes do claim, stage materializado como comando do preflight, `--adopt-state`, relatório somente leitura no `--inspect`. |
| `scripts/distribution_compose.py` | Os dois serviços carregam o label da instalação, exigido na avaliação da receita. |
| `scripts/build_install_assets.py` | Embute `installation_record` e expõe as fontes embutidas ao bootstrap, que materializa o stage a partir delas. |
| `docs/installation-record.md` | Contrato do registro, da reconciliação e do stage. |
| `tests/test_installation_record.py` | 18 testes do registro e do stage, com dublê de Docker. |
| `tests/test_install_assets.py` | HOME isolado; registro, reconciliação, adoção e `~/.nanobot` intocado. |
| `bootstrap/install-percival.sh` e `.ps1` | Assets regerados. |

**Local e formato**

O registro fica fora do bind de estado: `~/.config/pblabs/percival/installation.json`
no POSIX e `%APPDATA%\pblabs\percival\installation.json` no Windows, com
diretório `0700` e arquivo `0600`. O formato é
`pblabs-installation-record/v1`, com chaves ordenadas, ASCII e fim de linha
final: `schema`, `installation_id`, `engine_id`, `project`, `state_path`,
`host_user` e `created_at`. O arquivo é criado com `O_CREAT | O_EXCL`,
`flush` e `fsync`, e nunca é reescrito para outra identidade.

**Ordem da operação**

O registro é criado **antes** de o daemon ser reservado. Depois, sob a exclusão
do preflight, o stage gerado confirma o endpoint e o Engine ID, procura outro
escritor, relê o claim por nome exato, cria `~/.percival`, prova o bind e
finalmente substitui a si mesmo pelo payload, de modo que a exclusão, o
tratamento de sinais e o código de saída continuam cobrindo a operação inteira.

**Ensaio no Engine descartável 27.5.1** (`5ddd8d96-23e1-462e-99d5-67819c405439`)

O registro foi escrito com o claim ainda ausente; diretório `0700`, arquivo
`0600`, e a identidade ligada ao Engine, ao projeto `percival` e ao caminho
absoluto do estado. O stage criou `~/.percival` com modo `0700` e dono
`1000:1000`, provou o bind nos dois sentidos — o container leu o nonce que o
host escreveu, reportou `1000:1000` como usuário efetivo e escreveu um segundo
nonce que o host leu —, mediu `foreign-write=denied` e terminou sem deixar
arquivos de prova. O payload rodou sob a mesma exclusão e o writer foi removido
pelo ID criado.

A segunda execução retomou com a mesma identidade. Um container publicando
`127.0.0.1:18790` sob o projeto Compose `nanobot` foi recusado como outro
escritor, com a menção à instalação via checkout e sem executar o payload; um
container ligando o mesmo caminho de estado também foi recusado; um container com
o label desta instalação e o projeto `percival` não foi tratado como escritor.

Com estado contendo dados e sem registro, a decisão foi `reconcile` e nada foi
criado, lido ou movido; com `--adopt-state` o vínculo foi registrado e o
`config.json` permaneceu idêntico. `~/.nanobot` existed antes do ensaio e
terminou com o mesmo conteúdo e os mesmos arquivos.

**Defeito encontrado no ensaio**

A primeira versão lia apenas a porta do container em `PortBindings` e não
recusou o escritor que publicava a porta `18790` do host. A leitura passou a
considerar também o `HostPort` de cada binding, com teste próprio.

**Validação**

`python3 -m unittest discover -s tests` na IaC: 120 testes, 10 pulados, exit 0;
os 10 pulados dependem de `pwsh`. Assets em sincronia por `--check`. No produto,
`tests/mcp_docker/test_a011_consumer.py` continua passando contra o preflight
compartilhado. O percurso completo do instalador não foi exercitado neste
Engine: a política do core recusa 27.5.1, então o ensaio cobriu o gate do
registro, o preflight e o stage. O caminho legado do payload mantém o estado
com o próprio payload e não roda a prova de bind; a recuperação não puxa imagem
e reporta `bind=unproven`. Nada rodou em Windows ou macOS reais: o caminho
nativo da conta e as proteções efetivas do Docker Desktop seguem por provar.
Nada foi enviado a nenhum remoto: não houve push, tag nem publicação.

### Fase 2 — Inicialização do estado e retomada — 2026-12-12

**O que foi entregue no produto**

| Arquivo | Papel |
|---|---|
| `nanobot/cli/commands.py` | `nanobot workspace sync`: valida a configuração existente com o loader do produto, conclui workspace e templates e nunca reescreve `config.json`. `onboard` passou a imprimir a linha estável `workspace=<caminho> templates=<n>`. |
| `tests/cli/test_commands.py` | Cinco testes novos: ordem `config.json` antes dos templates, conclusão, repetição idempotente, recusa de configuração inválida e de configuração ausente. |
| `docs/operate/cli-reference.md` | O comando novo na referência da CLI. |

A retomada é um comando separado de propósito: a reexecução do instalador não
chama `onboard` quando existe configuração, e o prompt de sobrescrita e
`--refresh` continuam sendo da CLI, para o operador que os quiser. Uma
configuração que o produto recusa sai com `config=invalid`, código 1 e nada
escrito.

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/installation_record.py` | `initialize_state()` no stage protegido: `onboard` só quando falta `config.json`, `workspace sync` quando existe; conferência no lado do host do mesmo bind; `ReconcileError` e saída 11. |
| `scripts/install_bootstrap.py` | A reconciliação vinda do stage passa a sair como `result=reconciliation` com `diagnosis stage=reconcile`. |
| `docs/installation-record.md` | Contrato da inicialização, das três conferências e da retomada. |
| `tests/test_installation_record.py` | Dublê de Docker com o CLI do produto; seis testes novos. |
| `bootstrap/install-percival.sh` e `.ps1` | Assets regerados. |

O stage confere, no lado do host do mesmo bind: o workspace reportado fica
dentro de `/home/nanobot/.percival`, o diretório existe no estado, e
`config.json` existe depois de um `onboard` e fica byte a byte igual depois de
um `workspace sync`. Uma execução que não imprime a linha estável é recusada.

**Ensaio no Engine descartável 27.5.1** (`f4d2690e-b67d-4fb6-ae12-07c6ac26815b`)

O ensaio usou a candidata preservada `0.2.1-fc0fa46` carregada no Engine
descartável com as fontes da árvore de trabalho montadas em `/app/nanobot` e
`PYTHONPATH=/app`: é um artefato de ensaio, não uma nova candidata, e a
dependência `nanobot.__file__` foi conferida dentro do container.

| Situação | Resultado |
|---|---|
| Estado novo | `init=onboard config=created workspace=…/.percival/workspace templates=7`; `config.json` `0600` e workspace `1000:1000` no bind |
| Interrupção real no intervalo | `SIGKILL` no `onboard` assim que `config.json` apareceu: estado com apenas `config.json`, sem workspace |
| Retomada no mesmo estado reconhecido | `init=sync config=preserved`, `config.json` com o mesmo SHA-256, workspace concluído |
| Repetição da mesma versão | `templates=0`; `config.json`, `auth/verifier.json` sintético e um `AGENTS.md` do operador preservados |
| Configuração recusada pelo produto | saída 11, `outcome=reconciliation`, payload não executado, configuração e workspace preservados |
| Recuperação | `state=present bind=unproven init=skipped` |

`~/.nanobot` terminou com o mesmo conteúdo, não sobrou container e o daemon
do host não foi tocado.

**Validação**

Produto: `ruff check .` limpo; `pytest tests/cli tests/config` com 752 testes
aprovados e 3 falhas pré-existentes de `webui_foreground`, que já falham sem
esta mudança porque o `bun` não está instalado neste host. Os cinco testes
novos falham contra o produto sem a mudança e passam com ela. O `basedpyright`
local roda num ambiente sem as dependências opcionais e acusa 223 erros no
arquivo antes da mudança e 243 depois, todos do mesmo tipo `Type of "…" is
unknown` sobre APIs do Typer e do Rich já usadas pelo resto do arquivo; a
verificação completa continua sendo a da CI.

IaC: `python3 -m unittest discover -s tests` com 126 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`. Nada rodou em Windows ou
macOS reais. Nada foi enviado a nenhum remoto: não houve push, tag nem
publicação.

### Fase 2 — Saída estável da credencial — 2026-12-12

**O que foi entregue no produto**

| Arquivo | Papel |
|---|---|
| `nanobot/cli/auth.py` | `auth status --json`: uma linha JSON com `state` (`absent`, `usable`, `unusable`) e o caminho do verificador, classificado por `AccessCredential.is_usable()`; texto e saída padrão inalterados. |
| `tests/cli/test_auth.py` | Três testes novos — ausente, utilizável e inutilizável com arquivo corrompido —, cada um conferindo também a saída padrão. |
| `docs/operate/cli-reference.md` | Seção `Instance password` com o contrato do `--json`. |
| `docs/agent-runtime-contract.md` | A linha do CLI de inspeção registra os três estados e a saída 0. |

O código de saída continua 0 nos três estados, como no texto: o estado é o
contrato e `--json` é opt-in. Um verificador inutilizável não é substituído:
`auth init` continua recusando com saída 1 e o arquivo fica byte a byte igual.

**Ensaio no Engine descartável 27.5.1** (`f63e097b-4bd5-46ee-8b7a-350e000c2b8d`)

O ensaio usou a candidata preservada `0.2.1-fc0fa46` com as fontes da árvore em
`/app/nanobot` e `PYTHONPATH=/app`, e rodou o CLI pelo entrypoint da imagem, com
o bind `/home/nanobot/.percival` e o usuário `1000:1000`.

| Situação | Resultado |
|---|---|
| Sem verificador | `{"state": "absent", "verifier": "/home/nanobot/.percival/auth/verifier.json"}`, saída 0, nada escrito no estado |
| Verificador utilizável | `state=usable`, saída 0; verificador `0600` e diretório `auth` `0700` do usuário da composição; a inspeção não reescreveu o arquivo |
| Recusa de sobrescrita | `auth init` saiu 1 com a mensagem em stderr, sem prompt, verificador byte a byte igual e `state=usable` em seguida |
| Arquivo corrompido (`not-json`) | `state=unusable`, saída 0, texto padrão inalterado; `auth init` continuou recusando sem substituir |
| JSON válido com schema errado | `state=unusable` |

`~/.nanobot` terminou com o mesmo conteúdo, não sobrou container e o daemon do
host não foi tocado.

**Validação**

Produto: `ruff check .` limpo; `pytest tests/cli tests/access` com 663 testes
aprovados, 2 pulados e 13 falhas, exatamente as mesmas 13 que falham sem esta
mudança: três de `webui_foreground` sem `bun` e dez de
`test_startup_rejects_nested_sessions_before_writing_files`, cujo caminho com
`[personal]` é impresso sem o colchete pelo markup do Rich. Os três testes novos
falham contra o produto sem a mudança, porque a opção `--json` não existe, e
passam com ela. O `basedpyright` local acusa 43 erros no arquivo antes da
mudança e 45 depois, todos do mesmo tipo `Type of "…" is unknown` sobre APIs do
Typer; a verificação completa continua sendo a da CI.

Nada rodou em Windows ou macOS reais. Nada foi enviado a nenhum remoto: não
houve push, tag nem publicação.

### Fase 2 — Gate da credencial — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/credential.py` | O gate: inspeção, prompt com o terminal do operador, reinspeção e os três resultados. |
| `scripts/distribution_compose.py` | Os nomes do arquivo renderizado e o comando do CLI sem `--no-build`, que `compose run` não aceita. |
| `scripts/installation_record.py` | O stage protegido lê a credencial, pede a senha só com a ausência confirmada e só com terminal, e inicia o gateway só com o verificador utilizável. |
| `scripts/install_bootstrap.py` | O comando de retomada e o mapeamento do código do stage para o resultado estável. |
| `docs/credential-gate.md` | O contrato do gate: os três passos, os resultados e o terminal. |
| `bootstrap/install-percival.sh` e `.ps1` | Assets regerados. |

O prompt é `docker compose run --rm --pull never nanobot-cli auth init`, sem `-T`: o terminal do operador é o que tem de ler o prompt. A inspeção é `docker compose run --rm --pull never -T nanobot-cli auth status --json`, sem terminal porque não guarda segredo. A senha não aparece em flag, em variável de ambiente, em subprocesso com captura nem em log; o prompt é o único comando da instalação que não é capturado.

**Ensaio no Engine descartável 27.5.1** (`416fb5b5-9524-44a9-aeff-b8cb045a42c5`)

O ensaio usou a candidata preservada `0.2.1-fc0fa46` com as fontes da árvore em `/app/nanobot` e `PYTHONPATH=/app`, e a receita de distribuição renderizada com a tag da imagem de ensaio: a imagem de ensaio não tem digest de manifesto publicado, e o restante da receita é o renderizado.

| Situação | Resultado |
|---|---|
| Ausência, sem terminal | `prepared` com o comando de retomada; nenhum verificador criado |
| Ausência, com terminal | o prompt `Set the Percival instance password:` e a confirmação; a senha não foi ecoada; verificador `0600` e diretório `auth` `0700` do usuário da composição; a senha em claro não está no arquivo |
| Verificador inutilizável | `reconciliation`; o arquivo foi preservado byte a byte; o prompt não rodou |
| Verificador utilizável | `compose up --detach --no-build --pull never nanobot-gateway` iniciou o gateway |

`~/.nanobot` terminou com o mesmo conteúdo, o ambiente descartável foi removido com `down --purge-home` e o daemon do host não foi tocado.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 139 testes, 10 pulados (`pwsh`), exit 0; assets em sincronia por `--check`. O `ruff check --select F,E9` sobre `scripts/` e `tests/` não acusa erro. Nada rodou em Windows ou macOS reais.

**O que não foi executado**

O percurso completo do instalador não foi ensaiado neste Engine: a política do core recusa 27.5.1, então o ensaio cobriu o gate da credencial e o início do gateway. O caminho legado do payload (sem terminal, sem `--non-interactive`) continua existindo: ele não pede a senha nem inicia o gateway. O `compose run` do host é a versão v5.8.1, e o `--no-build` que a receita antiga usava no CLI foi removido porque `compose run` não aceita essa flag.

### Fase 2 — Gate da saúde — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/health_gate.py` | Correlação do publicador da porta com a instalação, leitura do `/health` e da WebUI no loopback do host sem proxy, e as recusas. |
| `scripts/installation_record.py` | O stage protegido espera o gateway depois do `compose up`, grava a URL com o resultado e mapeia a recusa do gate para o stage `health`. |
| `scripts/install_bootstrap.py` | O instalador devolve a URL da WebUI e distingue a falha do payload depois de um gateway saudável. |
| `scripts/build_install_assets.py` | Embute `health_gate` e expõe as fontes ao bootstrap. |
| `docs/health-gate.md` | O contrato do gate: a identidade, a resposta, as recusas e a URL. |
| `tests/test_health_gate.py` | 16 testes do gate, com serviço real no loopback. |
| `tests/test_installation_record.py` | O stage aceita o gateway correlacionado, recusa 503, recusa 200 sem o canal e recusa um publicador que não é o gateway. |
| `tests/test_install_assets.py` | A URL no resultado e a falha do payload depois de um gateway saudável. |
| `bootstrap/install-percival.sh` e `.ps1` | Assets regerados. |

**Correlação antes da resposta**

O gate correlaciona o container que publica a porta do gateway no Engine
escolhido: projeto Compose `percival`, serviço `nanobot-gateway`, label da
instalação, estado em execução, referência da imagem e o image ID que o Engine
devolve, o digest do manifesto quando a referência fixa um, o bind do estado em
`/home/nanobot/.percival` e as portas `127.0.0.1:18790` e
`127.0.0.1:8765`, sem nenhuma outra. A recusa nomeia cada divergência.

O publicador da porta é o dono da resposta: um serviço sem essa identidade é
recusado antes de a resposta ser lida. A leitura vai ao loopback do host por
um cliente HTTP cru, que nunca lê `http_proxy` nem `ALL_PROXY`, com tempo
limite e novas tentativas até 180 s. O aceito é 200 com `ready: true` e
`websocket: "running"`, mais a página da WebUI na porta 8765. Um 503 com o
canal ainda `starting` é transitório e o gate tenta de novo; um 503
degradado, um 200 sem o canal em `running` e qualquer outro status são
recusas.

**Ensaio no Engine descartável 27.5.1** (`32878d9d-c6bc-4587-8c0e-6ebab72bdbed`)

O ensaio usou a candidata preservada `0.2.1-fc0fa46` com as fontes da árvore
em `/app/nanobot` e `PYTHONPATH=/app` — imagem de ensaio
`percival-install-rehearsal:dev`, image ID `sha256:041aa7a3b574` — e a
receita de distribuição renderizada com a tag da imagem de ensaio: a imagem de
ensaio não tem digest de manifesto publicado, e o restante da receita é o
renderizado.

| Situação | Resultado |
|---|---|
| Stage protegido | `health=ready container=9d1e7e311043 image=sha256:041aa7a3b574 webui=http://127.0.0.1:8765`; o stage gravou `outcome=activated`, `stage=health` e a URL |
| Loopback do host | a WebUI respondeu 200 com a página e `/health` respondeu 200 com `websocket: "running"` |
| Mesmo digest de novo | o container continuou `9d1e7e311043`, sem recriar, e a URL foi devolvida outra vez |
| 503 | o canal WebSocket sem listener (`unix_socket_path` em `/proc`) devolveu 503 com `websocket: "failed"`; o gate recusou com `the gateway answered 503 degraded` |
| 200 sem o canal | com `channels.websocket.enabled` desligado e um provider nomeado, `/health` respondeu 200 com `websocket: "disabled"`; o gate recusou com `instead of running` |
| Serviço alheio | um container que publica `127.0.0.1:18790` e `127.0.0.1:8765` respondeu 200 no loopback do host; o gate recusou com `is not the gateway of this installation; its answer is not read`, e o log do serviço alheio mostrou apenas o pedido de diagnóstico, nenhum `GET /health` |

Sem o WebUI o produto recusa o gateway sem provider configurado; por isso o
caso do canal desligado nomeou um provider de ensaio. O `~/.nanobot` do host
não foi tocado, o ambiente descartável foi removido com `down --purge-home` e
o daemon do host não foi tocado.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 160 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro. Nada rodou em Windows ou macOS
reais.

**O que não foi executado**

A imagem de ensaio não tem digest de manifesto publicado, então a parte do
digest da correlação não foi exercitada no Engine descartável: ela exige uma
imagem fixada por digest. A política do core recusa o Engine 27.5.1, então o
percurso completo do instalador — bundle, atestação e pull — continua por
ensaiar. O login da WebUI pertence ao ensaio da Fase 1 e não foi exercitado
aqui.

### Fase 2 — Registro do deployment — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| `scripts/deployment_lock.py` | O schema `pblabs-deployment-lock/v1`, a substituição atômica, a tentativa em andamento, o Compose preservado por geração e o log operacional privado. |
| `scripts/installation_record.py` | O stage protegido grava a tentativa antes do gateway, preserva o Compose validado e grava o lock depois da prontidão, sob a mesma exclusão. |
| `scripts/install_bootstrap.py` | O instalador passa a identidade do produto ao stage e devolve o caminho do lock com a URL. |
| `scripts/health_gate.py` | A correlação confere a plataforma OCI que o Engine devolve para a imagem. |
| `scripts/distribution_compose.py` | A identidade atestada do `release.json` carrega o produto e a revisão de 40 caracteres. |
| `scripts/build_install_assets.py` | Embute `deployment_lock` e expõe as fontes ao bootstrap. |
| `docs/deployment-lock.md` | O contrato do registro: o lock, a tentativa, o Compose preservado, o log e a propriedade do `capabilities.lock`. |
| `tests/test_deployment_lock.py` | 11 testes do registro: esquema, escrita interrompida, permissão negada, tentativa, Compose e log. |
| `tests/test_installation_record.py` | O stage grava o lock, o Compose sai da área temporária, a recusa preserva o último registro e a escrita negada é recusada. |
| `tests/test_distribution_compose.py` | A identidade atestada carrega o produto e a revisão. |
| `tests/test_install_assets.py` | O resultado saudável devolve o caminho do lock. |
| `bootstrap/install-percival.sh` e `.ps1` | Assets regerados. |

**O lock**

O `deployment.lock` fica em `~/.config/pblabs/percival` (em Windows,
`%APPDATA%\pblabs\percival`), no diretório que só a conta entra, com modo
`0700` e arquivo `0600`. Ele registra versão, SHA do produto
(`product_revision`, 40 caracteres), referência OCI, digest do manifesto,
image ID, plataforma OCI, SO do host, Engine ID, ID de instalação, projeto e
caminho de estado, mais o container que respondeu, o Compose validado e as
URLs. O schema é versionado: `pblabs-deployment-lock/v1`.

A gravação é uma substituição atômica: o conteúdo novo vai para um arquivo
temporário no mesmo diretório, é copiado, `fsync`ado e só então substitui o
antigo. O último registro saudável continua completo e legível até o novo
estar em disco, e uma escrita interrompida não o estraga. O registro é
recusado, sem gravar nada, quando a referência não fixa um digest de
manifesto, quando o digest não é o que a referência fixa, quando a revisão do
produto não é uma revisão ou quando falta um campo.

**A tentativa e o Compose**

A tentativa em andamento fica em `deployment.attempt.json`, com o schema
`pblabs-deployment-attempt/v1`: operação, stage alcançada, identidade da
instalação, alvo da ativação e o deployment saudável que ela substituiria. É
gravada antes do gateway subir, atualizada a cada stage e removida quando a
ativação conclui. Uma recusa a deixa em disco, com o stage que recusou, para
reconciliação.

O Compose validado é copiado para `compose/<digest>/`, com a referência que
ele fixa no arquivo `reference`, fora da área temporária do bootstrap; o
lock aponta para esse diretório. A geração do lock saudável e a do lock
saudável anterior são preservadas e as demais são removidas.

**O log operacional**

`logs/install.log` fica no mesmo diretório privado, com modo `0600`. Ele
aceita só fatos estruturados: uma chave fora da lista é descartada e um valor
que não é identificador é redigido. O motivo da recusa fica no console, onde
o operador o lê, porque pode citar a saída de um comando. A senha da
instância, o conteúdo de `config.json` e as sessões não chegam ao arquivo.
Uma linha de log nunca cria o diretório privado: ele acompanha os registros
e não os cria, e a inspeção não escreve nada, nem uma linha de log.
`capabilities.lock` não é gravado aqui: pertence ao MCP Manager.

**Ensaio no Engine descartável 27.5.1** (`48ba95e0-470b-4216-a54d-26fd433aa912`)

O ensaio usou a candidata preservada `0.2.1-fc0fa46`, publicada num registry
que roda dentro do próprio Engine descartável, para que a referência fixasse
um digest de manifesto real — a imagem de ensaio do gate da saúde não tinha
digest publicado. Digest `sha256:52a5c8aa89875001c56b2b7b53545a419b561c72c34f30d6770bec1d3d086951`,
image ID `sha256:79a45c7541dab8d4e9c2f1a84983bab811bb29901d62d03fae0904dc19ab41e9`,
plataforma `linux/amd64`. 51 verificações PASS e 0 FAIL.

| Situação | Resultado |
|---|---|
| Stage protegido | `health=ready container=c66245892b82 image=sha256:79a45c7541dab8d4e9c2f1a84983bab811bb29901d62d03fae0904dc19ab41e9 webui=http://127.0.0.1:8765` e `lock=…/deployment.lock digest=sha256:52a5c8aa…` |
| Registro gravado | `pblabs-deployment-lock/v1` com versão `0.2.1`, revisão `fc0fa46116cf42dac48de0349a3cd8c0d0b7354f`, referência OCI, digest do manifesto, image ID, `linux/amd64`, SO `linux`, Engine ID, ID de instalação, projeto, caminho de estado, container e URLs |
| Compose preservado | `compose/sha256-52a5c8aa…/` com `compose.yml`, `compose.env` e o `reference` que fixa o digest, fora da área temporária |
| Tentativa | removida quando a ativação concluiu; o arquivo não existe depois do stage saudável |
| Log operacional | `event=attempt`, `event=lock` e `event=refused`, arquivo `0600` e sem a senha, sem a configuração e sem sessão |
| Mesmo digest de novo | o container continuou `c66245892b82`, sem recriar, e o lock continuou nomeando o mesmo deployment |
| Ativação recusada | o gateway com o canal WebSocket desligado foi recusado pelo gate; o último lock saudável sobreviveu byte a byte e a tentativa ficou com `stage=health` e o deployment anterior |
| Capacities lock | nenhum `capabilities.lock` no diretório privado |

A escrita interrompida e a permissão de escrita negada são exercitadas pelos
fixtures da IaC: a substituição interrompida deixa o último registro completo
e remove o arquivo temporário, e um diretório que nega a escrita vira recusa
de stage `lock`, não um registro pela metade.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 180 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro. Nada rodou em Windows ou macOS
reais.

**O que não foi executado**

A política do core recusa o Engine 27.5.1, então o percurso completo do
instalador — bundle, atestação e pull — continua por ensaiar. O registry do
ensaio é local e não o da distribuição pública. O login da WebUI pertence ao
ensaio da Fase 1 e não foi exercitado aqui.

### Credencial do Docker Hub — 2026-12-12

Bill confirmou `Login Succeeded` para a conta `pbeanlabs` na máquina de
ensaio, após inicializar o cofre local `pass` com a chave GPG. A autenticação
está confirmada. A configuração local do Docker lista
`https://index.docker.io/v1/` como registry configurado e usa o helper
`desktop`. A permissão de push em `docker.io/pbeanlabs/percival` fica
pendente até a decisão de publicação após o B13.

### Token de API da conta dona — 2026-12-12

Bill confirmou que a consulta `GET /user` com o PAT retornou
`p-bean-labs`. A consulta de permissões de Actions em
`p-bean-labs/percival` retornou `enabled: true`, `allowed_actions: all`
e `sha_pinning_required: false`. A consulta do repositório
`p-bean-labs/positronic-apps` retornou `permissions.admin: true`.

Após o teste, `gh auth status` e `GET /user` sem o PAT temporário
confirmaram a sessão de `bill-kopp-ai-dev`. As operações de escrita e a
verificação da política de Actions do repositório da rotina seguem na
Fase 5.

### Fase 3 — Operação do core — 2026-12-12

**O que foi entregue na IaC**

| Arquivo | Papel |
|---|---|
| [core_service.py](../../../../positronic-bean-IaC/scripts/core_service.py) | A operação de parar ou retirar os recursos do core de uma instalação identificada, com as verificações de identidade antes da primeira mutação. |
| [test_core_service.py](../../../../positronic-bean-IaC/tests/test_core_service.py) | 15 testes da operação, das recusas e do que ela preserva. |
| [core-service.md](../../../../positronic-bean-IaC/docs/core-service.md) | O contrato da operação e o procedimento manual, com as mesmas verificações de identidade. |
| [README.md](../../../../positronic-bean-IaC/docs/README.md) | O índice dos documentos da IaC passa a citar o contrato novo. |

Commit `976e47f` na IaC, sobre `662616b`.

**As verificações de identidade**

A operação não confia no nome que o Engine reporta: ela prova a instalação
antes da primeira mutação. O registro privado da instalação e o registro
saudável do deployment têm de existir e descrever a mesma instalação, nos
campos `installation_id`, `engine_id`, `project` e `state_path`; o Engine
que responde agora tem de ser o `engine_id` registrado, e a identidade é
reconfirmada antes de cada mutação; uma tentativa em andamento recusa a
operação, a menos que o operador declare que ela foi interrompida
(`--interrupted`).

Cada container do projeto Compose `percival` é inspecionado, rodando ou não,
e tem de ser um recurso do core daquela instalação: o label do projeto, o
label `com.positronicbean.pblabs.installation-id` igual ao `installation_id`
do registro, o label de serviço `nanobot-gateway` ou `nanobot-cli` e o bind
do caminho de estado registrado. Uma divergência recusa a operação inteira, e
a recusa nomeia cada divergência: um container de outra instalação nunca é
parado sozinho enquanto seus vizinhos são parados.

**O que a operação nunca toca**

O diretório de estado, o registro do deployment com o Compose preservado — que
são a referência de recuperação — e o claim do preflight, cuja liberação segue
o runbook do preflight. Não há `--volumes`, nem remoção de rede, imagem ou
volume. A parada é graciosa e a remoção para antes e só remove o que parou: um
container que não para é reportado, não é morto.

**O procedimento manual**

[core-service.md](../../../../positronic-bean-IaC/docs/core-service.md) traz o
mesmo procedimento escrito à mão, com as mesmas
verificações: leitura e comparação dos dois registros, conferência do Engine,
checagem da tentativa em andamento, listagem e inspeção dos containers do
projeto, parada graciosa e, só depois, a remoção. Ele é o caminho manual, não
um segundo conjunto mais frouxo de checagens.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 195 testes, 10 pulados
(`pwsh`), exit 0; `ruff check --select F,E9` sobre `scripts/` e `tests/`
sem erro; `git diff --check` limpo. As 15 fixtures novas cobrem a parada do
container verificado, a remoção que para antes, a recusa por label de
instalação divergente, por serviço que não é do core, por bind de outro
caminho de estado, por container sem o bind, por container que não para, o
projeto sem containers, por outro ID de instalação, por Engine diferente, por
registro do deployment de outra instalação, por registro do deployment
ausente, por tentativa em andamento e pela recusa com saída 2 que preserva os
registros.

**O que não foi executado**

A operação não rodou em um Engine descartável: não há ensaio do caminho real,
nem prova de que um container do core realmente para e sai, nem o exercício das
falhas pelo instalador que a task da Fase 3 pede. A operação também não tem
forma distribuída decidida: ela é um script do host no checkout da IaC, e a
Fase 5 ainda não decidiu se ela acompanha as entradas publicadas para a
máquina do usuário. Nada rodou em Windows ou macOS reais. Nada foi enviado a
nenhum remoto: não houve push, tag nem publicação.

### Fase 3 — Ensaio de reexecução, troca e falha — 2026-12-13

**O defeito que o ensaio encontrou**

A candidata preservada `0.2.1-fc0fa46` (digest de índice
`sha256:1d217843753c42e877a418bf0a6515700caf9c27e0323bafaf240a530130eb99`)
**não é instalável pela IaC atual**. O stage protegido a recusa no stage
`state`:

```
percival-install: stage=state outcome=refused the state initialization did not
report the workspace it prepared; output: ... ✓ nanobot is ready. Run: nanobot
webui | ...
```

A causa está no contrato entre o produto e a IaC.
`installation_record.initialize_state` exige do produto duas coisas: a linha
estável `workspace=<caminho> templates=<n>` e o comando `workspace sync`,
que termina uma inicialização interrompida sem reescrever o `config.json`.
As duas chegaram ao produto no commit `4b0d934c` (`feat(cli): complete an
interrupted initialization without rewriting config.json`, 2026-12-12 17:24
-0300). Esse commit está na candidata `0.2.1-06f705a`
(`06f705aee79ce422c297fb688329fcc00a1cee7f`) e **não** está na
`0.2.1-fc0fa46` (`fc0fa46116cf42dac48de0349a3cd8c0d0b7354f`).

Verificado no Engine descartável: o `onboard` da `0.2.1-fc0fa46` não imprime
a linha estável, e `nanobot workspace sync` responde `No such command
'workspace'`. Com isso, a `0.2.1-fc0fa46` também não serve de alvo de
recuperação: a restauração para a candidata antiga falha pelo mesmo motivo.

Isso corrige um registro anterior. O ensaio da Fase 2, de 12/12, rodou com a
imagem de ensaio `percival-rehearsal:dev` (digest de manifesto
`sha256:52a5c8aa89875001c56b2b7b53545a419b561c72c34f30d6770bec1d3d086951`,
image ID
`sha256:79a45c7541dab8d4e9c2f1a84983bab811bb29901d62d03fae0904dc19ab41e9`),
não com os bytes da candidata preservada (image ID
`sha256:1d217843753c42e877a418bf0a6515700caf9c27e0323bafaf240a530130eb99`).
A imagem de ensaio já carregava o contrato do produto, então o ensaio da
Fase 2 **não** provou que a candidata preservada é instalável.

**O ambiente do ensaio**

Engine descartável `percival-fase3`, `docker:29.10.1-dind`, Engine ID
`55959a09-d6be-48af-bcfc-abd11cd36241`, backend `linux/overlayfs`, com o
HOME de ensaio em `.worktrees/iac-fase3/home` e o registry interno
`127.0.0.1:5000` rodando dentro do Engine. As duas candidatas e o alvo de
ensaio foram fixados por digest de índice:

| Referência | Digest de índice | Papel |
|---|---|---|
| `0.2.1-fc0fa46` | `sha256:1d217843753c42e877a418bf0a6515700caf9c27e0323bafaf240a530130eb99` | candidata preservada, recusada pela IaC |
| `0.2.1-06f705a` | `sha256:194e423ad2bebad053a91b78891c2c84d90b9f38672ae86c814683d6a9bd7f88` | candidata base do ensaio |
| `phase3-swap` | `sha256:b9cf6f87daea2ee3aee43ef9d33c5dcfb7d72f440a223687e3083baa39b718f1` | alvo da troca, artefato de ensaio |

O alvo da troca é uma camada sobre os bytes da candidata base, com o rótulo
`io.pblabs.rehearsal=phase3-swap-target` e a revisão `4c782ccd`, publicada
no registry interno. É um **artefato de desenvolvimento**, não uma candidata
de release: existe só porque a candidata antiga não é instalável e o ensaio
precisa de um segundo alvo instalável, com digest próprio, para exercitar a
troca. O código do produto da camada é o mesmo da candidata base; a
diferença entre as duas é o digest.

O ensaio rodou o código real da IaC: o guard de identidade do instalador, o
pull e o probe do módulo de distribuição, o stage protegido gerado pelo
próprio instalador, a exclusão do preflight, o gate de saúde, o gate de
credencial, o registro do deployment e o procedimento do core.

**Os itens do ensaio**

139 verificações, 0 falhas.

| Item | Resultado |
|---|---|
| Recusa da candidata antiga | 9 verificações: o `onboard` não publica a linha estável, não há `workspace sync`, o stage protegido recusa no stage `state`, nenhum registro do deployment é escrito, a tentativa fica com `stage=state` e o estado é preservado |
| Percurso da base | 37 verificações: pull por digest, `config.json` criado, verifier criado, WebUI servida em `127.0.0.1:8765`, saúde 200 com o canal rodando, login, sessão descartável com mensagem respondida pelo fixture sintético de provedor, sessão e dados intactos depois do restart, reexecução com `init=sync`, sem novo pedido de senha, verificador reaproveitado, container não recriado, configuração não reescrita e nenhuma diferença no estado |
| Trova | 27 verificações: o alvo é adquirido e tem digest próprio antes de qualquer parada; compatibilidade `0.2.1` contra `0.2.1` classificada como compatível; a intenção de troca é registrada sob exclusão e nomeia o digest, a referência e o Compose anteriores; a interrupção não altera o dado; o último lock saudável sobrevive; os escritores param; o backup de 43 arquivos confere por digest e por modo, com `config.json`, `auth/verifier.json`, `sessions/`, `workspace/` e os dados persistentes, e a nota de restauração cita o digest anterior |
| Ativação | 19 verificações: o alvo sobe, o lock passa a nomear o digest do alvo, o Compose da geração anterior fica preservado e apontado pela referência antiga, a configuração e a sessão sobrevivem, as duas portas respondem e a correlação de identidade fecha com o digest, o bind do estado e as portas no loopback |
| Falhas | 47 verificações: pull de candidato ausente recusado no stage `pull`; porta ocupada recusada no stage `gateway`; saúde incorreta recusada no stage `health` com a tentativa parada em `stage=health`; segunda instalação concorrente recusada pelo writer; interrupção depois de preparar o estado; interrupção com o alvo no ar e o lock por escrever, com o writer residual identificado pelos labels, sem container anexado, removido pelo id e com o claim intacto; retomada conferindo claim, writer, projeto, Compose, imagem, mounts, container e registro de tentativa; e o registro concluído |

**O que o ensaio mostrou além do defeito**

O produto escreve no `config.json` a configuração que tem em memória quando o
gateway para. Restaurar o arquivo com o gateway no ar não basta: a
configuração volta ao canal desligado na parada seguinte. A restauração de um
arquivo de configuração tem de acontecer com o processo que o reescreve
parado.

**Validação**

No produto: nenhuma alteração de código, só o plano. Na IaC: nenhuma
alteração de código. O ensaio rodou contra a IaC em `976e47f` e o produto em
`4c782ccd`, sem alterações nos dois.

**O que não foi executado**

O ensaio de recuperação, o quinto item da Fase 3: a falha do alvo, a
restauração da base com o estado e o backup juntos, e a conferência do
digest, da saúde, do login e da mesma sessão depois da recuperação. O backup
consistente e a nota de restauração ficaram prontos para ele.

A operação do core, o sexto item da Fase 3: o stop e o remove no Engine
descartável, a recusa por label divergente e a comparação com o procedimento
manual. As fixtures da IaC cobrem as recusas, mas o caminho real, com um
container que para e sai, continua por ensaiar.

O download e a atestação do bundle não foram exercitados: a atestação exige
o pipeline de publicação, que está fora do alcance desta fase. O percurso
ensaiado começa no guard de identidade do instalador.

O ensaio entre tags públicas continua para a segunda versão publicada. O
registry do ensaio é o interno do Engine descartável, não o da distribuição
pública. Nada rodou em Windows ou macOS reais. Nada foi enviado a nenhum
remoto: não houve push, tag nem publicação.

### Fase 3 — Revisão dos ensaios — 2026-12-13

Revisão inicial das fontes da IaC em `976e47f` e dos scripts preservados em
`.worktrees/iac-phase3/`, sem repetir mutação no Engine. Os 139 checks do
registro anterior descrevem o harness, não demonstram que o instalador
implemente todas as garantias da Fase 3:

- `items_1_3.py` interrompe o instalador, para o gateway e copia o backup
  diretamente. A classificação compara somente major/minor; isso não prova
  compatibilidade de dados ou backup automático sob exclusão.
- `items_4_6.py` remove o writer após verificações do harness e chama o
  instalador novamente. O stage substituía a tentativa anterior sem primeiro
  reconciliar suas identidades; o ensaio não demonstra retomada segura.
- O modo `recover` pulava pull e preparação e podia reportar `recovered` sem
  restaurar a imagem, o backup ou verificar saúde. Código de saída zero sem
  status de ativação também podia ser apresentado como sucesso.
- A candidata antiga `fc0fa46` permanece incompatível com o contrato atual;
  as provas antigas da imagem não qualificam automaticamente `06f705a`.

Correção local provisória na IaC: a recuperação automática é recusada em vez
de reportar sucesso; uma tentativa preexistente ou troca para outro digest é
recusada antes da preparação de estado, preservando os registros; sucesso
exige status de ativação saudável. Os assets foram regerados. Commit da IaC:
`356b114` (`fix(install): refuse unsafe recovery and deployment swaps`). Essa contenção
**não implementa** troca, recuperação ou reconciliação. Em particular, também
interrompe a retomada automática após senha pendente ou interrupção: é uma
limitação deliberada até existir reconciliação segura. Não remover o registro
de tentativa ou o writer sem seguir o procedimento de identidade apropriado.
Os quatro itens acima voltam a abertos para revisão e novos ensaios.

Validação local da IaC: `env -u OPENCODE_SERVER_PASSWORD python3 -m unittest
discover -s tests` passou com 197 testes, 10 pulados, antes do último teste
de recusa de recuperação; os módulos afetados foram executados novamente com
86 testes, 10 pulados, incluindo esse teste. A variável foi excluída do
processo de teste porque a fixture de credencial rejeita qualquer variável
de ambiente com `PASSWORD` no nome. O gerador passou com `--check` e
`git diff --check` passou. `ruff` não está no PATH; lint não executado.

### Fase 3 — Candidata do main e primeira task — 2026-12-13

**A decisão e o defeito que ela resolve**

A candidata preservada `0.2.1-fc0fa46` continua não instalável pela IaC atual:
falta-lhe o contrato do produto que `installation_record.initialize_state`
exige — a linha estável `workspace=<caminho> templates=<n>` e o comando
`workspace sync`, que só chegaram ao produto em `4b0d934c`. Bill decidiu em
13/12 que a candidata do ensaio passaria a ser construída e qualificada a
partir do `main`, em vez de adaptar a IaC à candidata antiga.

**Candidata construída**

Worktree exclusiva e limpa `.worktrees/614298e` no SHA
`614298e54aba0a53d4854da5c6c61f3b2221c8a4`, com
`python3 scripts/percival-docker-build.py gateway mcp-broker`; o registro
ficou em `.worktrees/build-614298e.json`, fora do checkout.

| Campo | Gateway | Broker MCP |
|---|---|---|
| Tag local | `percival-gateway:0.2.1-614298e` | `percival-mcp-broker:0.2.1-614298e` |
| Image ID (índice) | `sha256:5fb5d46e0e2f…` | `sha256:45a40978a45f…` |
| Manifesto `linux/amd64` | `sha256:b92cb6eeecba…` | não medido |
| Configuração | `sha256:ca77cf129d2e…` | não medido |
| `VERSION` / `GIT_SHA` | `0.2.1` / `614298e5…` | os mesmos |
| Bases | quatro `FROM` por digest | uma base por digest |
| Locks | 16 (uv, WebUI e canais) | 2 |
| Contexto | 22,25 MB | 11,84 kB |

Os rótulos OCI foram validados pelo script de build e `nanobot --version`
responde `v0.2.1` dentro da imagem.

**Artefato transportável e identidades**

| Arquivo | Bytes | SHA-256 |
|---|---|---|
| `.worktrees/artifact-614298e/percival-gateway-0.2.1-614298e.tar` | 260392448 | `7aebced979566f0f42a10a2df9f18dcdeec628961da399db124b0752bfb2aaf2` |
| `.worktrees/artifact-614298e/percival-mcp-broker-0.2.1-614298e.tar` | 69527552 | `b3e6b9d08707402096f6126b097cb588dd7f40dfb0d01c201b41b9b6853303f7` |

A carga do tar no Engine descartável devolve o image ID
`sha256:5fb5d46e0e2f…`. A cadeia do tar é índice `sha256:5fb5d46e…` →
manifesto `sha256:b92cb6ee…` → configuração `sha256:ca77cf12…`, e o rótulo
de revisão da configuração é `614298e5…`. O digest que o registry devolve para
a referência fixada é o do índice, `sha256:5fb5d46e…`; o Trivy identifica a
imagem pela configuração, `sha256:ca77cf12…`.

**Contexto de build e manifestos**

`scripts/check_docker_context.py --budget-bytes 41943040 --compare-head`
(exit 0): 22 176 607 bytes de conteúdo, 19 canários e nenhum vazado, dentro do
orçamento de 41 943 040 bytes, com diff de origem vazio. Os dois manifestos de
`write_docker_ci_manifest.py` foram aceitos (exit 0):
`gateway-build-manifest.json` (SHA-256 `cf4e6017…`) e
`broker-build-manifest.json` (SHA-256 `e3edbf18…`). O digest de lock do
manifesto inclui o nome relativo do arquivo, por isso difere do SHA-256 simples
do mesmo lock no registro do build; os dois foram conferidos.

**Gates no SHA da candidata**

| Gate | Resultado |
|---|---|
| `ruff check .` | limpo |
| `basedpyright` | 0 erros, 0 avisos |
| `pytest` paralelo, sem `tests/cli/test_commands.py` | 9339 aprovados, 50 pulados |
| `pytest tests/cli/test_commands.py` | 166 aprovados |
| Empacotamento | `uv build` e `twine check` aprovados |
| KG | smokes de lock e de modalidade e `pytest tests/kg` com 128 aprovados, 2 pulados |
| WebUI e TUI | evidência reaproveitada da candidata anterior |

O `bun` não está configurado no host: o shim do `mise` não tem versão e, sem
ele, três testes de `webui_foreground` falham e o `uv build` não roda. As
execuções foram feitas com `mise x bun@1.4.4`, sem alterar a configuração
global do host; com o `bun` no PATH os 166 testes de CLI passam. O `twine`
6.2.0 recusa o wheel por metadado `2.5`; o `twine` 15.0.0 aprova os dois
artefatos.

A evidência de WebUI e TUI não foi reexecutada: nenhum arquivo de `webui/` ou
`tui/` mudou entre `fc0fa461` e `614298e5`, e o
`webui/package-lock.json` tem o mesmo SHA-256 (`2e9119c8…`). O gate KG foi
executado localmente no SHA da candidata, sem reaproveitar o run remoto
anterior.

**SBOM e scan de release**

Syft 1.24.0 fixado por digest, em container com `--network none`, sobre o tar
preservado:

| SBOM | Bytes | Componentes |
|---|---|---|
| `gateway-sbom.cdx.json` | 2044541 | 5125 |
| `broker-sbom.cdx.json` | 966850 | 2761 |

Os dois são CycloneDX 1.6 e os rótulos OCI carregados confirmam a versão
`0.2.1` e a revisão `614298e5…`.

O scan de release usou o Trivy 0.77.0 nativo, em `--offline-scan` sobre o tar
preservado e sem socket do Docker, com a mesma base de vulnerabilidades da
candidata anterior (versão 2, `UpdatedAt 2026-12-11T19:05:46Z`): 646 registros
de vulnerabilidade, 611 em `debian` e 35 em `python-pkg`, 399 identificadores
distintos, nenhum segredo, nenhuma misconfiguration e 1056 registros de
licença.

| Situação | Registros |
|---|---|
| Versão instalada anterior à correção | 198 |
| Sem correção publicada | 361 |
| Corrigido na versão instalada | 87 |

A exposição somada é de 559 registros (1 CRITICAL, 138 HIGH, 209 MEDIUM,
193 LOW, 18 UNKNOWN). Contra a base fixada, 261 registros são herdados com a
mesma versão instalada e 385 não têm correspondência nela. Em relação à
candidata anterior, o scan acrescenta dois registros — `CVE-2026-148716` em
`libc6` e `libc-bin`, sem correção publicada —, não remove nenhum e
reclassifica 17 registros de UNKNOWN para MEDIUM. A política D-4 continua
valendo: o scan não reprova o build e não é waiver; a disposição sobre os
achados é do operador.

**Ensaio de instalação do produto**

`scripts/percival-install-smoke.py` no Engine descartável 27.5.1 do fixture,
com o tar preservado e o SHA-256 conferido: 16 verificações PASS e saída 0 —
carga do tar, registry descartável, pull por digest reproduzindo o image ID,
receita de instalação com um bind de estado, usuário não root, raiz somente
leitura, portas em loopback e sem socket Docker, perfil de CLI, 503 degradado
com recuperação e SIGTERM com saída 0.

**Primeira task da Fase 3**

Engine descartável `percival-fase3b`, `docker:29.10.1-dind` fixado por
digest, Engine ID `24c6efbb-bc11-457b-85d2-c2677b391263`, backend
`linux/overlayfs`, com HOME descartável em `.worktrees/iac-fase3b/home` e
registry interno `127.0.0.1:5000` dentro do Engine. O fixture
`percival-disposable-env.sh` fixa o Engine 27.5.1 e a política do core exige
28.0.0 ou mais novo, então o Engine foi criado por
`.worktrees/iac-fase3b/up.sh` com a mesma topologia do fixture, incluindo as
portas canônicas publicadas no loopback do host. O ensaio conferiu `HOME`, o
marcador descartável, `DOCKER_HOST`, a versão do Engine e a ausência de
container do Percival antes da primeira escrita.

As duas candidatas identificadas por digest:

| Referência | Digest | Papel |
|---|---|---|
| `0.2.1-614298e` | `sha256:5fb5d46e0e2f…` | candidata A, instalada |
| `0.2.1-06f705a` | `sha256:194e423ad2be…` | candidata B, identificada e disponível |

54 verificações, 0 falhas.

| Grupo | Verificações | Resultado |
|---|---|---|
| Ambiente descartável | 7 | HOME, marcador, socket, versão do Engine e Engine sem container do Percival |
| Identidade das duas candidatas | 11 | as duas puxadas por digest, com digest de manifesto, revisão e versão nos rótulos, e artefatos distintos |
| Contrato do produto | 2 | o `onboard` publica a linha `workspace=` e existe `workspace sync` |
| Instalação de A e registro do deployment | 18 | pull e probe do instalador, stage protegido concluído, `outcome=activated`, URL da WebUI, registro com digest, referência, revisão, Engine, instalação e estado, tentativa concluída, registro da instalação e, na reexecução, o mesmo digest e o container em execução |
| WebUI e saúde | 3 | página 200 no loopback do host e `/health` 200 com o canal `running` |
| Login e dados de teste | 3 | gateway saudável com o provider sintético, sessão descartável aberta e turno respondido |
| Restart | 4 | gateway de volta, sessão presente, mensagem de teste preservada e novo login |
| Reexecução | 6 | saída 0, sem novo pedido de senha, `init=sync`, container não recriado, verificador reaproveitado byte a byte, `config.json` não reescrito e nenhuma diferença no estado |

O registro do deployment nomeia `manifest_digest=sha256:5fb5d46e…`,
`product_revision=614298e5…`, o container em execução e o Engine
`24c6efbb…`. A reexecução passou pela contenção da IaC em `356b114`, que
recusa troca de imagem e recuperação automática: o mesmo digest sem tentativa
pendente continua aceito.

**O que não foi executado**

A aprovação da candidata é do operador: nada foi enviado a nenhum remoto, não
houve tag nem publicação, e nenhum digest de manifesto público existe. As
outras tasks da Fase 3 continuam abertas — troca com backup, ativação de B,
injeção de falhas, recuperação e operação do core —, que a contenção
`356b114` ainda não implementa no instalador. O download e a atestação do
bundle não foram exercitados. O ensaio entre tags públicas continua para a
segunda versão publicada. Nada rodou em Windows ou macOS reais. O container do
Engine descartável foi removido; o HOME do ensaio foi preservado em
`.worktrees/iac-fase3b/home` porque guarda o relatório, o log e o estado do
ensaio. O container `percival-fase3`, do ensaio anterior, continua parado no
host e não foi tocado.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/build-614298e.json` | registro do build das duas imagens |
| `.worktrees/artifact-614298e/` | tars preservados, SBOMs e `scan/` com o relatório Trivy, a triagem e o resumo |
| `.worktrees/manifest-614298e/` | manifestos de build do gateway e do broker |
| `.worktrees/ctx-614298e/core-context.json` | auditoria do contexto de build |
| `.worktrees/gates-614298e.log` | ruff, basedpyright e pytest no SHA da candidata |
| `.worktrees/install-smoke-614298e.log` | ensaio de instalação do produto |
| `.worktrees/iac-phase3b/item1.py` e `item1.log` | o item executado e o transcript das 54 verificações |
| `.worktrees/iac-fase3b/home/phase3/report-item1.json` | relatório do item |
| `.worktrees/dist-614298e/` | sdist e wheel do empacotamento |

### Fase 3 — Segunda task pelo instalador — 2026-12-13

**O que foi entregue**

| Repositório | Arquivo | Papel |
|---|---|---|
| Produto | [state_contract.py](../../../nanobot/state_contract.py) | O contrato de estado da imagem: versão do schema do estado, schemas lidos e escritos, áreas duráveis e caminhos voláteis. |
| Produto | [state.py](../../../nanobot/cli/state.py) | `nanobot state contract --json`, uma linha JSON estável que não toca o estado, a configuração nem cria diretório. |
| Produto | [test_state_contract.py](../../../tests/test_state_contract.py) | As versões declaradas contra os módulos que as possuem, a linha estável e a prova de que ler o contrato não cria nada. |
| IaC | `scripts/state_contract.py` | Lê o contrato da imagem alvo num container sem bind e sem rede, valida o formato e classifica a troca. |
| IaC | `scripts/state_backup.py` | Backup com os escritores parados, manifesto com SHA-256 e modo, verificação, nota de restauração, restauração e poda. |
| IaC | `scripts/lifecycle.py` | Reconciliação da tentativa pendente e parada dos escritores, com a prova de identidade de `core_service.py`. |
| IaC | `scripts/deployment_lock.py` | A tentativa registra a classificação e o backup; o lock registra `state_schema` e `state_contract`. |
| IaC | `scripts/installation_record.py` | O caminho da troca no stage protegido, sob a exclusão do preflight. |
| IaC | `tests/test_state_contract.py`, `tests/test_state_backup.py`, `tests/test_lifecycle.py` | As fixtures dos três módulos novos. |

A classificação deixou de comparar major/minor: ela vem do contrato publicado
pela imagem alvo. Uma imagem que não publica o contrato não é classificada e a
troca é recusada antes de qualquer parada. `downgrade` e `incompatible` são
recusados; uma imagem que migra um schema tem de declarar que lê a versão de
que migra.

**A candidata e o alvo do ensaio**

Commit do produto `921caf91` (`feat(state): publish the state contract of the
image`), worktree limpa `.worktrees/921caf9`, candidata
`percival-gateway:0.2.1-921caf9` construída com
`python3 scripts/percival-docker-build.py gateway`.

| Referência | Digest | Papel |
|---|---|---|
| `0.2.1-921caf9` | `sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b` | candidata A, instalada |
| `phase3c-swap` | `sha256:4dcb5ab30d125a9e9174f4b7c5040df9a3190cffb6bb321b579b85bc85f55321` | alvo B, artefato de ensaio |

O alvo B é uma camada sobre os bytes de A, com o rótulo
`io.pblabs.rehearsal=phase3c-swap-target`; é um **artefato de
desenvolvimento**, com digest próprio, e não uma candidata de release. O
artefato transportável de A está em
`.worktrees/artifact-921caf9/percival-gateway-0.2.1-921caf9.tar`, SHA-256
`77cfd31235ccd137c12572c6573e23dfb282c3416e2470af82d77c54b330b95d`.

**O ambiente do ensaio**

Engine descartável `percival-fase3c`, `docker:29.10.1-dind` fixado por
digest, Engine ID `d65d94d0-03bf-4ff7-bb8d-123146096ce0`, HOME descartável em
`.worktrees/iac-fase3c/home` e registry interno `127.0.0.1:5000` dentro do
Engine. O ensaio conferiu `HOME`, o marcador descartável, `DOCKER_HOST`, a
versão do Engine e a ausência de container do Percival antes da primeira
escrita. O ensaio rodou o código real da IaC: pull e probe do instalador,
stage protegido gerado pelo próprio instalador, exclusão do preflight, gate de
saúde, gate de credencial e registro do deployment.

**Os itens do ensaio**

56 verificações, 0 falhas.

| Grupo | Resultado |
|---|---|
| Ambiente descartável | 7 verificações: HOME, marcador, socket, versão do Engine, Engine ID e Engine sem container do Percival |
| Identidade e contrato | 11 verificações: as duas imagens puxadas por digest, com digest de manifesto, revisão e versão nos rótulos, digests distintos, e as duas publicando o contrato com o mesmo `state_schema` |
| Instalação de A | 9 verificações: stage protegido concluído, `outcome=activated`, lock com o digest de A e com `state_contract`, gateway saudável com o provider sintético, sessão descartável aberta e turno respondido |
| Aquisição e validação de B | 4 verificações: pull e probe antes do stage, contrato do alvo lido antes de A ser parado, classificação `compatible` por contrato e interrupção depois do backup verificado |
| Intenção de troca | 9 verificações: tentativa com operação `update`, classificação, digest do alvo, digest, referência e Compose anteriores preservados, caminho do backup e geração de Compose de A preservada |
| Escritores e backup | 12 verificações: writers de A parados, B nunca iniciado, backup fora do estado, cópia conferida por digest e por modo, configuração, verificador, sessões e workspace carregados, caminhos voláteis ausentes, cada arquivo igual ao que o estado tem, nota citando o digest anterior, nota exigindo writers parados e apenas a última geração mantida |
| Registro saudável | 1 verificação: o lock continua nomeando A |

O backup levou 32 arquivos, entre eles `config.json`, `auth/verifier.json`,
`auth/rate-limits.json`, `llm_usage.sqlite3`, a sessão descartável com a
mensagem de teste, o transcript da WebUI, o workspace com `memory/` e o
`.git` do workspace. `run/`, `cache/` e os arquivos `*.lock` ficaram de
fora, como o contrato declara.

**Validação**

No produto: `ruff check .` limpo; `pytest tests/test_state_contract.py` com
6 aprovados; `pytest tests/cli/test_commands.py` com 163 aprovados e 3
falhas ambientais (`webui_foreground`), que falham com
`EACCES` em `nanobot/web/dist/assets`, diretório ignorado pelo git e de
propriedade de `root` desde 30/10, sem relação com esta mudança.
`basedpyright` não foi executado: o ambiente do checkout não resolve `typer`
para o verificador e a execução completa do projeto reporta erros que não
existem no ambiente da candidata.

Na IaC: `python3 -m unittest discover -s tests` com 238 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

**O que não foi executado**

A ambiguidade da reconciliação e a recusa por `downgrade` e por imagem sem
contrato são cobertas por fixture, não por ensaio no Engine. A ativação de B, a
injeção de falhas, a recuperação e a operação do core continuam abertas. A
recuperação automática continua recusada. A cadeia completa da Fase 1 não foi
refeita para a candidata `921caf9`. O download e a atestação do bundle não
foram exercitados. Nada rodou em Windows ou macOS reais. Nada foi enviado a
nenhum remoto: não houve push, tag nem publicação. O container do Engine
descartável foi removido depois do ensaio; o HOME do ensaio foi preservado em
`.worktrees/iac-fase3c/home` porque guarda o relatório, o log e o estado. O
container `percival-fase3`, do ensaio anterior, continua parado no host e não
foi tocado.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item2.py` | o item executado |
| `.worktrees/iac-fase3c/home/phase3/report-item2.json` | relatório do item, com a tentativa e a lista dos arquivos do backup |
| `.worktrees/iac-phase3c/prep.sh` e `refs.env` | a preparação do Engine, do registry e dos dois artefatos |
| `.worktrees/artifact-921caf9/` | o tar preservado de A e o artefato de B |

### Fase 3 — Terceira task pelo instalador — 2026-12-13

**O que foi entregue**

| Repositório | Arquivo | Papel |
|---|---|---|
| IaC | `scripts/activation.py` | A prova da ativação do alvo: a identidade do gateway que respondeu, as duas portas publicadas e os dados duráveis do estado. |
| IaC | `scripts/state_backup.py` | `compare()` confronta o estado vivo com o manifesto do backup e nomeia o que a ativação perdeu, reescreveu, criou e consolidou. |
| IaC | `scripts/installation_record.py` | O stage verifica a ativação depois do gate de saúde e antes de substituir o registro saudável. |
| IaC | `scripts/deployment_lock.py` | O log operacional passa a registrar o evento da ativação com as contagens de dado. |
| IaC | `tests/test_activation.py`, `tests/test_state_backup.py`, `tests/test_installation_record.py` | As fixtures da ativação, da comparação e da recusa dentro do stage. |

O produto não mudou nesta task: a candidata `0.2.1-921caf9` já publicava o
contrato de estado, que a ativação consome.

**O que a ativação prova**

A prova vem depois do gate de saúde e antes de o registro saudável ser
substituído. Ela confere três fatos:

| Fato | Como é conferido | Recusa |
|---|---|---|
| Identidade | o digest que respondeu é o do alvo, e o único container em execução desta instalação é o gateway que respondeu | o digest é outro, ou outro container da instalação está no ar |
| Portas | a porta de saúde e a porta da WebUI são publicadas por esse container no loopback, e as duas responderam | falta uma das duas, ou ela é publicada fora do loopback |
| Dados | todo arquivo durável que o backup carregou continua no estado | um arquivo durável sumiu: a ativação recusa |

A recusa preserva o registro saudável anterior — que ainda nomeia a deployment
substituída —, preserva a tentativa, preserva o estado e pede a reconciliação.
Um arquivo que a ativação reescreveu ou criou é nomeado e não recusa: quem
está no ar é o alvo, e ele pode reescrever os próprios índices.

O sidecar de um SQLite cujo banco continua no estado é **consolidação**, não
perda: o SQLite funde o log de escrita no banco quando a última conexão fecha
e remove o sidecar. O primeiro ensaio do item mostrou que os arquivos `-wal`
e `-shm` do banco de uso desaparecem no fechamento limpo de A, antes do
backup, e que o banco principal cresce com o conteúdo consolidado. A
comparação passou a distinguir os dois casos, e a recusa por perda ficou
coberta por fixture.

**A candidata, o alvo e o ambiente**

| Referência | Digest | Papel |
|---|---|---|
| `0.2.1-921caf9` | `sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b` | candidata A, instalada |
| `phase3c-swap` | `sha256:f633f7bd000a70543f04cd104181140764c42fabc4f26f2bd85696424e54fb12` | alvo B, artefato de ensaio |

O alvo B é a mesma camada sobre os bytes de A, com o rótulo
`io.pblabs.rehearsal=phase3c-swap-target`; é um **artefato de
desenvolvimento**, com digest próprio, e não uma candidata de release. O
digest do manifest mudou em relação ao ensaio da segunda task
(`sha256:4dcb5ab3…`): a camada foi reconstruída no dia e o carimbo de tempo do
build entra no digest, mesmo com os bytes da camada iguais.

Engine descartável `percival-fase3c`, `docker:29.10.1-dind` fixado por
digest, Engine ID `baa229ed-466c-46c0-a0ad-5159ccf555e0`, HOME descartável em
`.worktrees/iac-fase3c/home` e registry interno `127.0.0.1:5000` dentro do
Engine. O ensaio conferiu `HOME`, o marcador descartável, `DOCKER_HOST`, a
versão do Engine e a ausência de container do Percival antes da primeira
escrita. O ensaio rodou o código real da IaC: pull e probe do instalador,
stage protegido gerado pelo próprio instalador, exclusão do preflight, gate de
saúde, gate de credencial, backup e registro do deployment.

**Os itens do ensaio**

62 verificações, 0 falhas.

| Grupo | Resultado |
|---|---|
| Ambiente descartável | 7 verificações: HOME, marcador, socket, versão do Engine, Engine ID e Engine sem container do Percival |
| Identidade e contrato | 8 verificações: as duas imagens puxadas por digest, com digest de manifesto, revisão e versão nos rótulos |
| Instalação de A | 7 verificações: stage protegido concluído, `outcome=activated`, lock com o digest de A, gateway saudável com o provider sintético, sessão descartável aberta e turno respondido |
| Troca e ativação | 5 verificações: stage concluído com `outcome=activated`, `activation=verified` no transcript, sidecars nomeados, classificação `compatible` por contrato, escritores de A parados antes do backup e ativação depois do backup |
| Identidade do container | 4 verificações: um container do core em execução, o digest do alvo no container, o rótulo da instalação e o projeto do Compose, e o bind do estado |
| Portas | 3 verificações: a porta de saúde responde 200 com `ready` e o canal `running`, e a porta da WebUI responde a página |
| Dados | 8 verificações: nenhum arquivo durável do backup se perdeu, configuração, verificador, sessões e workspace intactos, banco de uso presente e maior do que antes, log de escrita consolidado, a mesma sessão descartável presente e a mensagem de teste preservada |
| Registro e preservation | 9 verificações: lock com o digest, a referência e o container de B, contrato de estado no lock, tentativa concluída, gerações de Compose de A e de B preservadas, backup de A preservado, nota citando o digest de A e o log com o evento da ativação |

O instalador imprimiu `activation=verified container=10267428c0b0
data_changed=2 data_added=0 data_consolidated=0`: a ativação reescreveu dois
arquivos (o banco de uso, pelo checkpoint do WAL, e um índice do produto) e não
perdeu nenhum. O lock saudável passou a nomear B, e a geração de Compose de A
continua no disco ao lado da de B, com o backup de A e a nota de restauração.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 256 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

No produto: nada mudou nesta task além do registro; os gates do produto
permanecem os da task anterior (`ruff check .` limpo, `pytest
tests/test_state_contract.py` com 6 aprovados, `pytest
tests/cli/test_commands.py` com 163 aprovados e 3 falhas ambientais
(`webui_foreground`, `EACCES` em `nanobot/web/dist/assets`, diretório
ignorado pelo git e de propriedade de `root` desde 30/10) e `basedpyright`
não executado, porque o ambiente do checkout não resolve `typer`).

**O que não foi executado**

O rollback — reverter para A quando B falha — não existe: a recusa da
ativação pede a reconciliação, e a recuperação automática continua recusada
(`install_bootstrap.py`). A injeção de falhas, a restauração de A com o
estado compatível e a operação do core continuam abertas. O ensaio entre tags
públicas fica para a segunda versão publicada. A ambiguidade da reconciliação,
a recusa por `downgrade`, a recusa por imagem sem contrato e a recusa da
ativação dentro do stage são cobertas por fixture, não por ensaio no Engine.
A documentação dos contratos novos (`docs/state-contract.md`,
`docs/lifecycle.md`, `docs/state-backup.md`) e a cadeia completa da Fase 1
para a candidata `921caf9` continuam pendentes. Nada rodou em Windows ou
macOS reais. Nada foi enviado a nenhum remoto: não houve push, tag nem
publicação. O container do Engine descartável foi removido depois do ensaio; o
HOME do ensaio foi preservado em `.worktrees/iac-fase3c/home` porque guarda
o relatório, o log e o estado. O container `percival-fase3`, do ensaio
anterior, continua parado no host e não foi tocado.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item3.py` | o item executado |
| `.worktrees/iac-fase3c/home/phase3/report-item3.json` | relatório do item, com o lock de B, os arquivos duráveis antes e depois e o transcript |
| `.worktrees/iac-phase3c/prep.sh` e `refs.env` | a preparação do Engine, do registry e dos dois artefatos |
| `.worktrees/artifact-921caf9/` | o tar preservado de A e o artefato de B |

### Fase 3 — Quarta task pelo instalador — 2026-12-13

**O defeito que a task encontrou**

O registro de 13/12 pelo harness provou que as cinco injeções não derrubam
o último lock saudável, mas ele **não reconciliou a tentativa anterior antes
de sobrescrevê-la**: a retomada reiniciava o registro de tentativa e só depois
descobria o que tinha feito. Um operador que voltava depois de uma
interrupção não tinha, no instalador, a comparação que o manual exigia.

**O que foi entregue**

| Repositório | Arquivo | Papel |
|---|---|---|
| IaC | `scripts/lifecycle.py` | `compare_resume()` compara a tentativa que está no disco com a instalação viva: a própria tentativa, o claim, o writer, o projeto do Compose, a geração do Compose, a imagem, os mounts e o container. |
| IaC | `scripts/deployment_lock.py` | A tentativa passa a carregar o claim, o writer, a geração do Compose e o container, e uma retomada preserva o momento em que a tentativa começou e marca que ela foi reconciliada. |
| IaC | `scripts/installation_record.py` | O stage compara a tentativa antes de parar, escrever ou substituir qualquer coisa; adota a tentativa reconciliada e conclui o registro quando o alvo já está no ar e saudável. |
| IaC | `tests/test_lifecycle.py`, `tests/test_deployment_lock.py`, `tests/test_installation_record.py` | As fixtures da comparação, da adoção da tentativa e da conclusão do registro. |

O produto não mudou nesta task: a candidata `0.2.1-921caf9` já publicava o
contrato de estado, que a comparação consome.

**A comparação da retomada**

A comparação acontece antes do primeiro corte: o writer, os escritores do
estado, o backup e o registro saudável só são tocados depois que os oito
itens foram conferidos e nomeados no transcript.

| Item | O que é comparado | Divergência |
|---|---|---|
| tentativa | a instalação, o Engine, o projeto, o caminho do estado e o digest do alvo | o registro de 13/12 pelo harness escrevia o mesmo arquivo de novo |
| claim | o claim do Engine, com o rótulo desta instalação | o claim foi recriado depois da tentativa |
| writer | o writer do Engine, com o rótulo desta instalação | o writer pertence a outra instalação |
| projeto | o projeto do Compose do container que está no ar | o container pertence a outro projeto |
| Compose | a geração do Compose do alvo | a tentativa nomeou outra geração |
| imagem | a imagem do container vivo contra o digest do alvo | o container roda outra imagem |
| mounts | o bind do estado do container | o container não amarra o estado desta instalação |
| container | o container vivo contra o que a tentativa registrou | o container foi recriado |

Cada item sai com um veredito — `match`, `replaced`, `previous`,
`absent` ou `divergence` — e o veredito da comparação é `ambiguous`,
`resumable` ou `concluded`. Uma divergência **recusa** a operação: a
tentativa, o registro saudável e o estado são preservados, e o operador recebe
o `reconciliation` (código 11).

**Os três caminhos da retomada**

| Situação | O que o instalador faz |
|---|---|
| a tentativa contradiz a operação | recusa, preserva a tentativa, o lock e o estado, e pede a reconciliação |
| a tentativa é compatível e o alvo não está no ar | adota a tentativa — preserva o momento em que ela começou, marca que foi reconciliada e reaproveita o backup já verificado — e continua a troca |
| o alvo já está no ar e a identidade confere | prova a saúde e a ativação de novo contra o backup da tentativa interrompida e **conclui o registro**: escreve o lock que nomeia o alvo e apaga a tentativa |

**A candidata, o alvo e o ambiente**

| Referência | Digest | Papel |
|---|---|---|
| `0.2.1-921caf9` | `sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b` | candidata A, instalada |
| `phase3c-swap` | `sha256:789b2f0378d2474f2e224294fd06db1ecfa39e9e3abd8cada54aef39c0dc2193` | alvo B, artefato de ensaio |

O alvo B é a mesma camada sobre os bytes de A, com o rótulo
`io.pblabs.rehearsal=phase3c-swap-target`; é um **artefato de
desenvolvimento**, com digest próprio, e não uma candidata de release. O
digest mudou em relação à terceira task
(`sha256:f633f7bd…`): a camada foi reconstruída no dia e o carimbo de tempo
do build entra no digest, mesmo com os bytes da camada iguais.

Engine descartável `percival-fase3c`, `docker:29.10.1-dind` fixado por
digest, Engine ID `381b5c87-82d8-498f-932b-f9e9afde1056`, HOME descartável
em `.worktrees/iac-fase3c/home` e registry interno `127.0.0.1:5000` dentro
do Engine. O ensaio conferiu `HOME`, o marcador descartável, `DOCKER_HOST`, a
versão do Engine, o Engine ID e a ausência de container do Percival antes da
primeira escrita. O ensaio rodou o código real da IaC: pull e probe do
instalador, stage protegido gerado pelo próprio instalador, exclusão do
preflight, gate de saúde, gate de credencial, backup, ativação e registro do
deployment.

**Os itens do ensaio**

81 verificações, 0 falhas.

| Grupo | Resultado |
|---|---|
| Ambiente descartável | 7 verificações: HOME, marcador, socket, versão do Engine, Engine ID e Engine sem container do Percival |
| Identidade e contrato | 8 verificações: as duas imagens puxadas por digest, com digest de manifesto, revisão e versão nos rótulos |
| Instalação de A | 7 verificações: stage protegido concluído, `outcome=activated`, lock com o digest de A, gateway saudável com o provider sintético |
| Falha de pull | 4 verificações: o candidato ausente é recusado no stage `pull`, o último lock saudável sobrevive e nenhum arquivo durável foi perdido |
| Porta ocupada | 5 verificações: o listener descartável ocupa as duas portas canônicas, a ativação é recusada no stage `gateway` (`failed to bind host port 127.0.0.1:8765/tcp: address already in use`), o lock e os dados sobrevivem |
| Health incorreto | 8 verificações: o canal WebSocket desligado faz o gateway responder 200 fora do contrato, a recusa é no stage `health`, a tentativa fica em `stage=health` nomeando o deployment anterior e o lock e os dados sobrevivem |
| Concorrência | 7 verificações: o primeiro run segura o writer, o segundo é recusado pelo writer lock, o run interrompido deixa o writer residual identificado pelos rótulos, removido pelo id, com o claim intacto e o lock ainda nomeando A |
| Interrupção após o estado | 7 verificações: o run é interrompido no marcador `init=`, a tentativa fica em `stage=init`, o backup verificado da geração anterior é **reaproveitado** (`reused=yes`, 27 arquivos) em vez de sobrescrito, o lock e os dados sobrevivem e o writer residual é removido pelo id |
| Interrupção com o alvo no ar | 8 verificações: o run é interrompido no marcador `activation=verified`, a tentativa fica em `stage=activation` nomeando o digest do alvo, o alvo continua no ar, o lock ainda nomeia A e o writer residual é identificado pelos rótulos, sem container anexado, removido pelo id e com o claim intacto |
| Retomada | 17 verificações: os oito itens comparados e nomeados (`attempt`, `claim`, `writer`, `project`, `compose`, `image`, `mounts` e `container`), a reconciliação sem divergência, a ativação provada de novo contra o backup (`data_changed=1`, nada perdido), o registro gravado nomeando o digest do alvo, a tentativa concluída, o writer liberado e o container amarrando o estado |

A retomada comparou, item a item:

```
resume-item=attempt attempt=sha256:789b2f03… observed=sha256:789b2f03… verdict=match
resume-item=claim attempt=f29260bcd78d observed=f29260bcd78d verdict=match
resume-item=writer attempt=f8372a03ff9f observed=9d9859a5b79a verdict=replaced
resume-item=project attempt=percival observed=percival verdict=match
resume-item=compose attempt=…/compose/sha256-789b2f03… observed=…/compose/sha256-789b2f03… verdict=match
resume-item=image attempt=sha256:789b2f03… observed=sha256:789b2f03… verdict=match
resume-item=mounts attempt=…/.percival observed=…/.percival verdict=match
resume-item=container attempt=5877bd702150… observed=5877bd702150… verdict=match
resume=reconciled verdict=resumable
activation=verified container=5877bd702150 data_changed=1 data_added=0 data_consolidated=0
lock=…/deployment.lock digest=sha256:789b2f0378d2474f2e224294fd06db1ecfa39e9e3abd8cada54aef39c0dc2193
```

O writer aparece como `replaced`: o writer do run interrompido foi removido
pelo id, conforme o runbook do preflight, e a retomada correu com um writer
novo da mesma instalação. A tentativa foi reconciliada e não sobrescrita: ela
guarda o claim, o writer, a geração do Compose, o container e o momento em que
começou.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 270 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

No produto: nada mudou nesta task além do registro; os gates do produto
permanecem os da task anterior (`ruff check .` limpo, `pytest
tests/test_state_contract.py` com 6 aprovados, `pytest
tests/cli/test_commands.py` com 163 aprovados e 3 falhas ambientais
(`webui_foreground`, `EACCES` em `nanobot/web/dist/assets`, diretório
ignorado pelo git e de propriedade de `root` desde 30/10) e `basedpyright`
não executado, porque o ambiente do checkout não resolve `typer`).

**O que não foi executado**

A recuperação — reverter para A quando B falha — não existe: a recusa da
ativação pede a reconciliação, e a recuperação automática continua recusada
(`install_bootstrap.py`). A restauração de A com o estado compatível e a
operação do core continuam abertas. O ensaio entre tags públicas fica para a
segunda versão publicada. A ambiguidade da reconciliação — um claim recriado,
um writer de outra instalação, um container que roda outra imagem — é coberta
por fixture, não por ensaio no Engine. A documentação dos contratos novos
(`docs/state-contract.md`, `docs/lifecycle.md`, `docs/state-backup.md`) e a
cadeia completa da Fase 1 para a candidata `921caf9` continuam pendentes. Nada
rodou em Windows ou macOS reais. Nada foi enviado a nenhum remoto: não houve
push, tag nem publicação.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item4.py` | o item executado |
| `.worktrees/iac-fase3c/home/phase3/report-item4.json` | relatório do item, com as diferenças de dados de cada injeção, a tentativa antes do registro e o transcript da retomada |
| `.worktrees/iac-phase3c/prep.sh` e `refs.env` | a preparação do Engine, do registry e dos dois artefatos |
| `.worktrees/artifact-921caf9/` | o tar preservado de A e o artefato de B |

### Fase 3 — Quinta task pelo instalador — 2026-12-13

**O defeito que a task encontrou**

O instalador recusava `--operation recover` antes de qualquer efeito: a
mensagem `automatic recovery is not implemented; preserve the deployment and
attempt records and follow the recovery procedure manually` era uma contenção,
e o módulo da recuperação existia na IaC sem estar ligado nem ao stage
protegido nem ao bootstrap. A task pedia um caminho real, com três saídas:
restaurar A com o estado compatível, restaurar A e o backup juntos, e recusar
com os artefatos preservados quando a identidade é ambígua.

**O que foi entregue**

| Repositório | Arquivo | Papel |
|---|---|---|
| IaC | `scripts/recovery.py` | `plan()` decide o deployment a restaurar pela identidade; `recover()` para os escritores, decide o estado pela evidência, repõe o backup quando precisa, reativa A pela geração de Compose preservada, prova a credencial e a saúde, regrava o lock e limpa a tentativa. |
| IaC | `scripts/installation_record.py` | O stage protegido executa a recuperação e escreve o desfecho `recovered` com a URL e o caminho do registro. |
| IaC | `scripts/install_bootstrap.py` | A recusa antes do pull sai; o desfecho `recovered` vira a saída estável `result=recovered state=recovered`, com código 0. |
| IaC | `scripts/build_install_assets.py` | O módulo entra nos assets publicados, para que o stage gerado fora do checkout o carregue. |
| IaC | `docs/recovery.md` | O runbook que a recusa nomeia: a identidade, os três caminhos, os artefatos e o procedimento manual. |
| IaC | `tests/test_recovery.py`, `tests/test_installation_record.py`, `tests/test_install_assets.py` | As fixtures da identidade, das três recusas, da decisão do estado, dos dois caminhos de sucesso e do desfecho `recovered`. |

O produto não mudou nesta task: a candidata `0.2.1-921caf9` já publicava o
contrato de estado, que a decisão do estado consome.

**A identidade decide o alvo, a evidência decide o estado**

A recuperação compara quatro campos — `installation_id`, `engine_id`,
`project` e `state_path` — entre a instalação, o registro saudável e a
tentativa. A tentativa também tem que substituir o deployment que o registro
saudável nomeia. Uma divergência em qualquer um desses fatos é ambiguidade: a
recuperação recusa, preserva a tentativa, o registro, o backup e o estado, e
nomeia o runbook.

O estado é decidido pela evidência, e não pela escolha do operador:

| Evidência | Decisão |
|---|---|
| um arquivo durável do manifesto do backup sumiu do estado vivo | o backup é reposto: a ativação perdeu dado |
| o alvo que falhou declarou um schema de estado maior | o backup é reposto: o estado vivo pode ter sido migrado |
| o estado difere só nos arquivos que a ativação reescreveu | o estado vivo é mantido: ele ainda é compatível com A |

Um sidecar do SQLite que sumiu com o banco ainda presente é uma consolidação
e não uma perda: o SQLite funde o log de escrita no banco quando a última
conexão fecha.

**Os três caminhos**

| Situação | O que a recuperação faz |
|---|---|
| a identidade é ambígua | recusa com `reconciliation` (código 11), preserva os artefatos e aponta o runbook |
| o estado vivo é compatível | para os escritores, reativa A pela geração de Compose preservada, prova a credencial e a saúde, regrava o lock com o container novo e limpa a tentativa |
| o estado perdeu um arquivo durável, ou o alvo falho declarou um schema maior | o mesmo, com o backup reposto antes da reativação |

A recuperação não faz pull e não executa o payload do bundle: ela restaura o
que o host já tem. A imagem de A e a geração de Compose de A são conferidas
**antes** de qualquer parada; sem elas a recuperação falha e o estado fica
intacto.

**A candidata, o alvo e o ambiente**

| Referência | Digest | Papel |
|---|---|---|
| `0.2.1-921caf9` | `sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b` | candidata A, instalada |
| `phase3c-swap` | `sha256:789b2f0378d2474f2e224294fd06db1ecfa39e9e3abd8cada54aef39c0dc2193` | alvo B, artefato de ensaio |

São os mesmos dois artefatos da quarta task: o ensaio reaproveitou os tars
preservados em `.worktrees/artifact-921caf9/`, e o digest do alvo B não mudou.

Engine descartável `percival-fase3c`, `docker:29.10.1-dind` fixado por digest,
Engine ID `83e7b798-e16d-4e1a-8ccf-6507ac75e25e`, HOME descartável em
`.worktrees/iac-fase3c/home` e registry interno `127.0.0.1:5000` dentro do
Engine. O ensaio conferiu `HOME`, o marcador descartável, `DOCKER_HOST`, a
versão do Engine, o Engine ID e a ausência de container do Percival antes da
primeira escrita. O ensaio rodou o código real da IaC: o stage protegido
gerado pelo próprio instalador, a exclusão do preflight, o gate de saúde, o
gate de credencial, o backup, a reativação e o registro do deployment.

**Os itens do ensaio**

78 verificações, 0 falhas.

| Grupo | Resultado |
|---|---|
| Ambiente descartável | 7 verificações: HOME, marcador, socket, versão do Engine, Engine ID e Engine sem container do Percival |
| Instalação de A e a sessão descartável | 11 verificações: as duas imagens por digest, o stage protegido concluído, o lock com o digest de A, o gateway saudável com o provider sintético, a WebUI aberta e o turno respondido |
| A falha de B | 18 verificações: o alvo sobe e a ativação é provada, o run é interrompido antes do registro, a tentativa nomeia o alvo e o deployment que ele substitui, o registro saudável continua nomeando A, o backup de A e a nota de restauração estão preservados, o writer residual é identificado pelos rótulos e removido pelo id, com o claim intacto |
| A recuperação com o estado compatível | 27 verificações: o desfecho `recovered`, o digest de A no registro, o container que roda a imagem de A, as duas portas canônicas, o bind do estado, a saúde, o login, a mesma sessão descartável com a mensagem de teste, a comparação com o backup de A sem arquivo perdido, o writer liberado, o claim intacto e o log da recuperação |
| A recuperação com o backup reposto | 8 verificações: os arquivos duráveis da sessão foram perdidos de propósito, a recuperação repõe o backup antes de reativar, os arquivos perdidos voltam, a mesma sessão e a mensagem de teste estão lá de novo e a tentativa foi limpa |
| A identidade ambígua | 7 verificações: a recusa com código 11, o runbook nomeado, o registro, a tentativa, o estado e o deployment de A preservados |

A recuperação com o estado compatível:

```
recovery=started digest=sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b
recovery=restored digest=sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b container=44b976d966ba state=compatible restored=no missing=0
```

A recuperação com o backup reposto, depois da perda dos arquivos da sessão:

```
recovery=restored digest=sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b container=fdb4820c8639 state=restore restored=yes missing=3
```

E a recusa pela identidade ambígua:

```
stage=recovery outcome=reconciliation the identity of the recovery is ambiguous (the attempt names installation_id 'another-installation' and this installation names 'percival-fase3'); the attempt, the deployment record and the backup were preserved. Follow the runbook in docs/recovery.md
```

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 292 testes, 10 pulados
(`pwsh`), exit 0; assets em sincronia por `--check`; `ruff check --select
F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

No produto: nada mudou nesta task além do registro; os gates do produto
permanecem os da task anterior (`ruff check .` limpo, `pytest
tests/test_state_contract.py` com 6 aprovados, `pytest
tests/cli/test_commands.py` com 163 aprovados e 3 falhas ambientais
(`webui_foreground`, `EACCES` em `nanobot/web/dist/assets`, diretório
ignorado pelo git e de propriedade de `root` desde 30/10) e `basedpyright`
não executado, porque o ambiente do checkout não resolve `typer`).

**O que não foi executado**

O rollback automático da troca continua aberto: a restauração é uma operação
explícita do operador (`--operation recover`), e não um passo do `update`. A
recuperação com o backup reposto foi exercitada com uma perda causada de
propósito no ensaio, e não por um alvo que apaga arquivo — o caminho de
perda real do produto não foi provado. O procedimento manual do runbook não foi
executado de ponta a ponta: a ambiguidade exercitada no ensaio é a da
identidade da instalação; as demais divergências — outro Engine, outro
projeto, outra geração de Compose — estão cobertas por fixture. A operação
do core foi ensaiada depois, na
[sexta task](#fase-3--sexta-task-pelo-instalador--2026-12-13). Os contratos novos da IaC
(`docs/state-contract.md`, `docs/lifecycle.md`, `docs/state-backup.md`)
continuam pendentes. Nada rodou em Windows ou macOS reais. Nada foi enviado a
qualquer remoto: não houve push, tag nem publicação.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item5.py` | o item executado |
| `.worktrees/iac-fase3c/home/phase3/report-item5.json` | relatório do item, com a tentativa depois da falha, o lock depois da recuperação e os transcripts |
| `.worktrees/iac-phase3c/prep-recovery.sh` | a preparação do Engine, do registry e dos dois artefatos preservados |

### Fase 3 — Sexta task pelo instalador — 2026-12-13

**O que a task pede**

Parar ou retirar somente os recursos do core do projeto identificado, com
recusa diante de labels divergentes; preservar `~/.percival`, a referência de
recuperação e o claim por padrão; a liberação do claim segue o runbook do
preflight; o procedimento manual e a operação automatizada usam as mesmas
verificações de identidade; e as falhas são exercitadas pelo instalador, além
das fixtures do produto e da IaC.

**O defeito que o ensaio encontrou**

A primeira passada do ensaio, no Engine descartável, fez 205 verificações com
9 falhas. A que importa: com um run do instalador **vivo**, segurando a
exclusão do preflight e ainda sem tentativa registrada, a operação automatizada
parou o core (`result=stopped containers=1`) enquanto o procedimento manual
recusava. A operação só olhava a tentativa; o instalador toma a rede
`pblabs-installation-writer-v1` antes de registrar qualquer tentativa, então a
janela entre as duas coisas não tinha cobertura — e, sem cobertura, os dois
procedimentos não provavam a mesma coisa.

A correção está na IaC, no commit `6f76a6f`: `core_service.refuse_writer()` lê
a rede do writer antes de listar os containers e recusa enquanto ela existir,
viva ou residual, nomeando o runbook do preflight. `--interrupted` responde
pela tentativa, não pela exclusão: um writer residual é provado ocioso e
removido pelo runbook, e só então a operação roda.
`docs/core-service.md` ganhou a linha da exclusão na tabela de identidade e o
passo 4 do procedimento manual; as fixtures ganharam quatro testes — a recusa
antes de listar os containers, a recusa na remoção, a tentativa interrompida
que não libera a exclusão e a mensagem que nomeia o runbook.

As outras oito falhas da primeira passada eram do próprio ensaio: duas
comparavam ids curtos do `docker ps` com ids completos do `inspect`, uma
comparava o inventário com um run do instalador que tinha acabado de criar a
rede do writer, uma exigia estado byte a byte igual depois de um `stop` — o
gateway consolida o WAL do SQLite quando a última conexão fecha — e quatro
eram o mesmo defeito da exclusão, contado em grupos diferentes.

**O ensaio**

Engine descartável `percival-fase3c`, `docker:29.10.1-dind`, Engine ID
`741c98fd-28a1-410c-9233-56b93ff0a63e`, HOME de ensaio em
`.worktrees/iac-fase3c/home` e registry interno `127.0.0.1:5000`, com A
`0.2.1-921caf9` (`sha256:4e6a5cfc…`) e o alvo de ensaio B (`sha256:789b2f03…`),
os mesmos dois artefatos das tasks anteriores. A operação automatizada rodou
como processo real do host, `python3 scripts/core_service.py`, e o
procedimento manual rodou como escrito em `docs/core-service.md`.

209 verificações, 0 falhas.

| Grupo | Resultado |
|---|---|
| Ambiente e instalação de A | 19 verificações: o HOME e o Engine descartáveis, a candidata por digest, o stage protegido, o provider sintético, a saúde, o login e a sessão descartável |
| Recusas por label divergente | 72 verificações: quatro variantes reais — outro label de instalação, serviço que não é do core, bind de outro caminho de estado e container sem o bind —, cada uma recusada pela operação automatizada e pelo procedimento manual, com os mesmos fatos divergentes, sem nenhuma mutação e com o core ainda respondendo saúde |
| Stop | 17 verificações: o container para, a porta de saúde deixa de responder, nenhum container é removido, o registro e o claim ficam intactos, nenhuma imagem, volume ou rede é tocado, a referência de recuperação continua em disco, o log registra o evento sem a senha e a geração de Compose preservada reativa o deployment com o login e a mesma sessão |
| Stop manual | 11 verificações: o procedimento manual para exatamente os containers do projeto, verifica os mesmos três fatos e preserva o mesmo |
| Remove | 13 verificações: para antes de remover, nenhum container do projeto sobra, a rede do Compose sobrevive, o estado, o registro e o claim ficam intactos e o deployment volta pela geração preservada |
| Outro ID de instalação | 7 verificações: a recusa nomeia as duas instalações e nada muda |
| Recuperação de um core removido | 14 verificações: com o core removido e sem tentativa, `--operation recover` não inventa sucesso — recusa com `outcome=reconciliation`, nomeia `docs/recovery.md`, não cria container e preserva estado, registro e claim |
| Run vivo do instalador | 23 verificações: o run congelado na leitura do contrato segura o writer e ainda não registrou tentativa; a operação recusa, `--interrupted` não libera a exclusão, o procedimento manual recusa igual e nada muda; depois do kill, o writer residual é identificado pelos labels, está sem container anexado, é removido pelo id e o claim fica intacto |
| Tentativa registrada | 18 verificações: o run congelado depois de parar os escritores deixa a tentativa; a operação recusa nomeando o stage, `--interrupted` ainda recusa enquanto a exclusão está segurada e nada muda |
| Tentativa interrompida | 11 verificações: com o writer liberado pelo runbook e a tentativa preservada, `--interrupted` para o core, e a geração preservada reativa o deployment com a mesma sessão |
| Estado final | 4 verificações: nenhum arquivo durável perdido em toda a sequência e o claim da instalação intacto |

A recusa do run vivo, com a correção:

```
percival-core: result=refused operation=stop the preflight writer lock pblabs-installation-writer-v1 is held (1a0bd4bdfb40); an installer run may still be writing this daemon, so the core resources are not touched. Follow the runbook in docs/preflight.md#runbook----intervening-on-a-residual-writer; nothing was changed
```

A recusa com a tentativa registrada, antes de o runbook liberar o writer:

```
percival-core: result=refused operation=stop an installation attempt is recorded at stage 'state'; an installer run may still hold the preflight exclusion. Reconcile it, or rerun with --interrupted when the attempt is an interrupted one; nothing was changed
```

E a recuperação pedida sobre um core removido, que não inventa sucesso:

```
percival-install: stage=recovery outcome=reconciliation no attempt was recorded and the deployment the record names is not running; the state and the records were preserved. Follow the runbook in docs/recovery.md
```

O que a parada muda no estado, e que é do produto e não da operação:

```
stop state difference: {"added": [], "changed": ["llm_usage.sqlite3"], "removed": ["llm_usage.sqlite3-shm", "llm_usage.sqlite3-wal"]}
```

O gateway consolida o WAL do SQLite quando a última conexão fecha; nenhum
arquivo durável foi perdido. A operação emite apenas `docker stop` e
`docker rm`, e o `remove` só remove o que parou.

**Validação**

Na IaC: `python3 -m unittest discover -s tests` com 296 testes, 10 pulados
(`pwsh`), exit 0; assets regenerados e em sincronia por `--check`; `ruff check
--select F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

No produto: nada mudou nesta task além do registro; os gates do produto
permanecem os da task anterior (`ruff check .` limpo, `pytest
tests/test_state_contract.py` com 6 aprovados, `pytest
tests/cli/test_commands.py` com 163 aprovados e 3 falhas ambientais
(`webui_foreground`, `EACCES` em `nanobot/web/dist/assets`) e `basedpyright`
não executado, porque o ambiente do checkout não resolve `typer`).

**O que não foi executado**

A operação continua sendo um script do host no checkout da IaC: a Fase 5 ainda
não decidiu se ela acompanha as entradas publicadas para a máquina do usuário.
A recusa por outro Engine, por outro ID de instalação no registro e por
registro do deployment ausente continua coberta por fixture, não por ensaio: o
ensaio tem um Engine só. A prova de identidade, que na data desta task ainda
era própria de `core_service.py`, passou a ser compartilhada com `lifecycle.py`
na T3 (`a58c06f`), e o ensaio foi repetido contra a operação delegada com o
mesmo resultado. A recuperação de um core removido foi
exercitada pelo caminho da recusa, e não por um core removido por engano. Os
contratos `docs/state-contract.md`, `docs/lifecycle.md` e
`docs/state-backup.md` da IaC continuam pendentes. Nada rodou em Windows ou
macOS reais. Nada foi enviado a qualquer remoto: não houve push, tag nem
publicação.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item6.py` | o item executado |
| `.worktrees/iac-fase3c/home/phase3/report-item6.json` | relatório do item, com as recusas, a tentativa, o writer residual e o lock |

## Fase 3.1 — T3, identidade compartilhada e reconciliação — 2026-12-13

**O que mudou na IaC** (`a58c06f`, oito commits à frente de `origin/main`, sem
push)

A prova de identidade saiu de `scripts/core_service.py` e passou a viver em
`scripts/lifecycle.py`: `identity()` (o registro da instalação contra o registro
do deployment), `session_for()` (o Engine que responde agora) e
`project_containers()`, `divergences()` e `core_containers()` (cada container
do projeto contra o label da instalação, o serviço do core e o bind do estado).
`core_service.py` ficou sem prova própria: `run()` chama a prova compartilhada e
converte a recusa para o erro da operação, que continua saindo com
`result=refused` e código 2. `stop_writers()` usa a mesma prova e deixou de
importar `core_service`, então o instalador e a operação do core provam os
mesmos fatos. As mensagens de recusa não mudaram.

`reconcile()` passou a ser a entrada única da reconciliação: lê a tentativa em
disco e a compara com a instalação viva, devolvendo `concluded`, `resumable` ou
`ambiguous` com os oito itens e cada divergência. Duas mudanças de contrato:

- `concluded` exige o deployment no ar. Antes bastava o registro saudável
  nomear o alvo da tentativa; com o core parado, a reconciliação devolve
  `resumable` e a operação continua, em vez de concluir um deployment que não
  está rodando.
- o item da imagem nomeia o digest em execução, lido dos `RepoDigests` da
  imagem que o container roda, e a divergência diz qual digest está no ar.

A ambiguidade continua nunca escolhendo entre dois deployments: preserva os
registros, e a recusa do stage protegido nomeia `docs/recovery.md`.

**Prova**

Fixtures da IaC (`tests/test_lifecycle.py`): os três resultados — sem tentativa,
`resumable`; tentativa do mesmo alvo com o deployment anterior no ar,
`resumable`; tentativa que descreve o deployment no ar, `concluded` — e cada
divergência isolada: `installation_id`, `engine_id`, `project`, `state_path`, o
alvo da tentativa e o digest em execução, além da ambiguidade que nomeia as
três de uma vez e da tentativa preservada byte a byte.
`tests/test_core_service.py` prova a delegação: uma recusa da prova
compartilhada recusa a operação sem nenhuma mutação, e a recusa da ambiguidade
no stage (`tests/test_installation_record.py`) nomeia o runbook.

Na IaC: `python3 -m unittest discover -s tests` com 304 testes, 10 pulados
(`pwsh`), exit 0; assets regenerados e em sincronia por `--check`; `ruff check
--select F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

**O ensaio repetido**

O ensaio da sexta task da Fase 3 rodou de novo, no mesmo Engine descartável e
com os mesmos dois artefatos preservados (A `sha256:4e6a5cfc…`, B
`sha256:789b2f03…`), agora contra a operação delegada: **209 verificações, 0
falhas**, com as mesmas recusas por label divergente, o mesmo stop e remove, o
mesmo run vivo do instalador e a mesma recuperação recusada. Engine ID
`e720dfae-c1a4-413f-81e2-4f9f2c9249ed`. O relatório da primeira execução ficou
preservado em `report-item6-run1.json`.

**O que não foi executado**

A reconciliação rodou dentro do stage protegido nas mesmas execuções do ensaio
(tentativa registrada e tentativa interrompida), mas sem um caso de ambiguidade
no Engine descartável: as divergências de identidade são provadas por fixture.
`docs/lifecycle.md` continua pendente (T10): a prova compartilhada está
documentada em `docs/core-service.md` e no docstring do módulo, não em um
contrato próprio. `basedpyright` não é executável neste ambiente. Nada rodou em
Windows ou macOS reais. Nada foi enviado a qualquer remoto: não houve push, tag
nem publicação.

**Arquivos de evidência**, fora do checkout

| Arquivo | Conteúdo |
|---|---|
| `.worktrees/iac-phase3c/item6.py` | o item executado, ajustado para a prova compartilhada |
| `.worktrees/iac-fase3c/home/phase3/report-item6.json` | relatório da repetição contra a operação delegada |
| `.worktrees/iac-fase3c/home/phase3/report-item6-run1.json` | relatório da primeira execução, preservado |

## Fase 3.1 — T5, o registro do deployment com o contrato — 2026-12-13

**O que mudou na IaC** (`4021823`, nove commits à frente de `origin/main`, sem
push)

`scripts/deployment_lock.py` passou a ser quem registra o contrato: `build_lock`
recebe o contrato publicado pela imagem em uso e deriva dele `state_schema` e
`state_contract`, em vez de receber duas strings já formatadas pelo chamador.
`validate_lock` recusa um registro que nomeie outro contrato, um schema que não
seja inteiro positivo e um schema sem o contrato a que pertence — a recusa
acontece antes de qualquer escrita, e o lock saudável anterior sobrevive byte a
byte. `contract_from_record` devolve o contrato que um registro nomeia, para
que a recuperação carregue os dois campos do registro que restaura; um registro
escrito antes do contrato continua legível e não nomeia nenhum dos dois campos.

A tentativa passou a recusar um alvo que não é digest e uma classificação que o
contrato não define, tanto em `begin_attempt` quanto em `update_attempt`: o
registro da tentativa sempre nomeia o digest do alvo, a classificação da troca
e o caminho do backup.

`state_backup.prune` continua mantendo apenas o último backup e passou a remover
somente as gerações que o próprio módulo escreve, deixando intacto o staging de
um backup em andamento. As gerações de Compose seguem guardando a atual e a
anterior, como `prune_generations` já fazia.

O import de `state_contract` ficou dentro das funções que precisam dele: o
stage embutido executa os módulos na ordem publicada e `deployment_lock` vem
antes de `state_contract`.

`docs/deployment-lock.md` documenta os dois campos do contrato, as recusas e os
campos da tentativa.

**Prova**

Fixtures da IaC, sobre as existentes do lock: o registro que nomeia o schema e o
contrato publicado; o registro anterior ao contrato, que continua legível; o
contrato que segue para o próximo registro; as três recusas (contrato não
publicado, schema não inteiro positivo, schema sem contrato); a recusa que
deixa o lock saudável byte a byte; a tentativa que nomeia alvo, classificação e
backup; a tentativa recusada por alvo que não é digest, por classificação
desconhecida e por `update_attempt` com classificação desconhecida. A poda de
backups tem a fixture que mantém o último e preserva o que não é geração.

Na IaC: `python3 -m unittest discover -s tests` com 316 testes, 10 pulados
(`pwsh`), exit 0; assets regenerados e em sincronia por `--check`; `ruff check
--select F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

**O que não foi executado**

A prova desta task é de fixture, como o plano pede: não houve ensaio no Engine
descartável para a T5, e o último ensaio continua sendo o da T3, contra a
operação delegada. `basedpyright` não é executável neste ambiente. Nada rodou
em Windows ou macOS reais. Nada foi enviado a qualquer remoto: não houve push,
tag nem publicação.


## Fase 3.1 — T6, o caminho seguro da operação update, com rollback — 2026-12-13

**O que mudou na IaC** (`0235219`, dez commits à frente de `origin/main`, sem
push)

`scripts/recovery.py` passou a ser dono do rollback: `rollback()` é o passo que
a troca dispara quando falha depois de parar os escritores. Ele para os
escritores, repõe o backup que a troca tomou com os escritores parados,
reativa o deployment anterior pela geração de Compose preservada, prova a
saúde, regrava o lock saudável com o container que está no ar e limpa a
tentativa. O estado é reposto sempre que a troca preservou um backup que
verifica contra o manifesto; uma troca que falhou antes de tomar o backup
nunca escreveu no estado, e o estado vivo é preservado. A recuperação e o
rollback compartilham os mesmos passos por um único helper, e o rollback
decide o que fazer com o estado pela evidência do backup, e não por uma
escolha do chamador.

`scripts/installation_record.py` acompanha o progresso da troca — os
escritores pararam, o backup foi verificado — e dispara o rollback quando a
falha vem depois da parada dos escritores. Um rollback que prova o deployment
anterior reporta a falha da operação: o `update` não aconteceu e a
instalação continua rodando o deployment anterior. Um rollback que não prova
preserva cada artefato e responde `reconciliation`; o status do stage
carrega a operação que retoma a instalação, e o bootstrap passa a mandar
rerodar `--operation recover` em vez da operação que falhou.

`scripts/install_bootstrap.py` usa a operação de retomada que o stage
reportou, e o documento do módulo descreve o rollback da troca.

`docs/recovery.md` documenta o rollback da troca que falhou, os seus passos e
os dois resultados; `docs/deployment-lock.md` diz o que o lock saudável faz
quando a falha vem depois da parada dos escritores; o índice
`docs/README.md` cita o rollback ao lado do runbook da recuperação.

**Prova**

Fixtures da IaC: o rollback que repõe o backup e reativa o deployment
anterior; o lock saudável que continua nomeando o deployment anterior e a
tentativa que é limpa; a troca que não tomou backup e preserva o estado
vivo; a identidade ambígua que preserva os artefatos; o backup que não
verifica e recusa; o rollback que não prova a saúde e recusa. No stage: a
troca que falha depois dos escritores parados e volta sozinha ao deployment
anterior, e a que não consegue voltar e preserva os artefatos. No bootstrap:
o resultado `reconciliation` que manda rerodar `--operation recover`.

Na IaC: `python3 -m unittest discover -s tests` com 326 testes, 10 pulados
(`pwsh`), exit 0; assets regenerados e em sincronia por `--check`; `ruff check
--select F,E9` sobre `scripts/` e `tests/` sem erro; `git diff --check` limpo.

**O que não foi executado**

A prova desta task é de fixture, como o plano pede: não houve ensaio no Engine
descartável para a T6, e o último ensaio continua sendo o da T3, contra a
operação delegada. Os ensaios da segunda e da terceira tasks da Fase 3
continuam sendo a prova da sequência da troca, não a do rollback.
`basedpyright` não é executável neste ambiente. Nada rodou em Windows ou macOS
reais. Nada foi enviado a qualquer remoto: não houve push, tag nem publicação.

## Fase 3.1 — Revisão da classificação e da ativação — 2026-12-13

Revisão do código criado ou alterado na execução deste plano: o contrato de
estado do produto (`921caf91`) e, na IaC, o ciclo de vida, a recuperação, o
rollback, a ativação, o backup, o registro, o lock, a operação do core e os
assets gerados, do `origin/main` até `0235219`.

Três defeitos estavam no caminho da troca. Os outros módulos revisados não
mostraram falha que mudasse o comportamento prometido.

| Defeito | Onde | Efeito | Correção |
|---|---|---|---|
| A classificação usava a interseção das versões escritas com as lidas | `scripts/state_contract.py` | Um alvo que lê só uma das versões que a imagem atual escreve era aceito como compatível e podia perder a outra | Compatível só quando cada versão escrita é legível |
| Dois schemas com o mesmo nome eram fundidos | `scripts/state_contract.py` | A segunda entrada apagava a primeira e a classificação via um contrato menor do que o publicado | O contrato é recusado |
| A prova de ativação ignorava digest vazio e container sem id | `scripts/activation.py` | Uma ativação sem essas duas identidades podia substituir o registro saudável | Os dois casos recusam e o registro anterior permanece |

Os assets `bootstrap/install-percival.sh` e `bootstrap/install-percival.ps1`
foram regenerados com essas correções. A correção está no commit da IaC
`a7024bd` (`fix(state): require every written schema version and a proved activation`).
O produto não mudou nesta revisão. A prova de ativação desse commit recusa
digest observado vazio e container sem id. O digest alvo vazio ficou para a
revisão seguinte.

**Prova**

Na IaC, `python3 -m unittest` sobre `test_state_contract`, `test_activation`,
`test_install_assets`, `test_lifecycle`, `test_recovery`, `test_state_backup`,
`test_deployment_lock`, `test_core_service` e `test_installation_record`:
245 testes, 10 pulados (`pwsh`), exit 0. As fixtures novas cobrem o overlap
parcial, o schema duplicado, o digest ausente e o container sem id.

**O que não foi executado**

A suíte completa `discover -s tests` não foi reexecutada depois da correção.
Não houve ensaio no Engine descartável. Nada foi enviado a qualquer remoto
nesta revisão.

## Fase 3.1 — Revisão do backup e da recuperação — 2026-12-13

Auditoria posterior do instalador, depois da promoção da tag `v0.2.1`.
Quatro falhas estavam no caminho da troca e da recuperação. A classificação
de `a7024bd` e a ordem parar-escritores-depois-backup permaneceram como o
plano pede.

| Defeito | Onde | Efeito | Correção |
|---|---|---|---|
| Uma tentativa retomada reescrevia `backup_path` e `classification` vazios | `scripts/deployment_lock.py` | Uma queda entre `begin_attempt` e o registro do backup fazia a retomada seguinte copiar o estado já alterado por cima do backup verificado | Com retomada e campo vazio, os dois valores já gravados permanecem |
| `backup()` apagava a geração antes do `rename` da cópia nova | `scripts/state_backup.py` | Uma queda nessa janela não deixava backup | A geração atual vai para `.replaced-<pid>` até a cópia nova estar no lugar |
| Um registro ilegível era tratado como instalação ausente | `scripts/installation_record.py` | O stage podia seguir e substituir o arquivo | `invalid` e `unreadable` recusam antes da instalação |
| `verify` pulava o digest quando o alvo vinha vazio | `scripts/activation.py` | Qualquer digest observado passava | Alvo vazio recusa, com o texto `no digest` |
| `recover()` sem diretório de backup lia o estado vivo como compatível | `scripts/recovery.py` | A recuperação podia parar os escritores sem manifesto para comparar | Recusa antes de parar qualquer coisa e nomeia `docs/recovery.md` |

O commit da IaC é `ff67df1` (`fix(install): keep a verified backup and refuse an unproved recovery`). Os dois assets de bootstrap foram regenerados nesse commit. O produto não mudou. A tag `v0.2.1` e os bytes publicados continuam nos hashes da [Fase 4](#fase-4--matriz-no-linux-acessível--2026-12-13), anteriores a este commit.

**Prova**

`python3 -m unittest` sobre `test_activation`, `test_deployment_lock`, `test_state_backup`, `test_recovery`, `test_installation_record` e `test_state_contract`: 150 testes, exit 0. Em seguida `test_install_assets` e `test_lifecycle`: 79 testes, 10 pulados (`pwsh`), exit 0. `build_install_assets.py --check` limpo.

**O que não foi executado**

`discover -s tests` não foi reexecutado. Não houve ensaio no Engine descartável. `basedpyright` não rodou. A tag `v0.2.1` não foi movida e os artefatos publicados não foram substituídos.

## Fase 3.1 — T12, a candidata 0.2.1-51c3375 — 2026-12-13

A candidata saiu da worktree limpa `.worktrees/51c33754`, no SHA
`51c3375482e927517ca21b217a24001b24e794c8` do `main`, com
`python3 scripts/percival-docker-build.py gateway mcp-broker`. Esse SHA já
contém o contrato de estado. A aprovação da candidata exata continua com o
operador. Nada foi enviado a um registry público: não houve `docker push`
para o Docker Hub, tag de release nem publicação.

| Campo | Gateway | Broker |
|---|---|---|
| Tag local | `percival-gateway:0.2.1-51c3375` | `percival-mcp-broker:0.2.1-51c3375` |
| Image ID no host | `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f` | `sha256:70789063f4476cc19de6868d7e17027ed40c15c062b2d5ee64f2127c5160c4f3` |
| Plataforma | `linux/amd64` | `linux/amd64` |
| Versão e revisão | `0.2.1`, `51c3375482e927517ca21b217a24001b24e794c8` | os mesmos |
| Contexto | 22,25 MB | 11,84 kB |

`nanobot --version` na imagem do gateway responde `v0.2.1`. `nanobot state contract --json` publica `pblabs-state-contract/v1`.

**Artefato.** `.worktrees/artifact-51c33754/percival-gateway-0.2.1-51c3375.tar`, 260395008 bytes, SHA-256 `80d22b7a8e8b7d3aa830b6879eea60e143cfb5746a4b3bd519dd3cc40ac1f1c7`. O broker está em `percival-mcp-broker-0.2.1-51c3375.tar`, 69527552 bytes, SHA-256 `ce48b1fd506d80a4be6f53ad9da6fde554cd7910246867d99995ae5263ce240d`.

**Identidades do gateway.** O image ID do host, no Engine 29 com store `containerd`, é o digest do índice. No Engine descartável 27.5.1 a carga do tar e o pull por digest devolvem `sha256:9c48bad2dcae792f65809c68495aec8ea3c3b6a0df7a01907714795f17673edc`, que é o digest da configuração. O manifesto do registry descartável é `sha256:4c600495efe402590bfaabe86da4f9d3d9ccce3c25a0b96bf0da5c091a0cb515`. Esse digest não é uma publicação.

**Contexto.** `scripts/check_docker_context.py --budget-bytes 41943040` passou: 22182667 bytes, 19 canários, zero vazado, diff de origem vazio.

**Manifestos.** `scripts/write_docker_ci_manifest.py` aceitou as duas imagens (exit 0): `gateway-build-manifest.json` e `broker-build-manifest.json` em `.worktrees/artifact-51c33754/`.

**SBOM.** Syft 1.24.0, imagem `anchore/syft@sha256:f65bc0bb…`, `--network none`, lendo o tar. CycloneDX 1.6. Gateway: 5125 componentes (255 library, 4868 file). Broker: 2761 componentes (95 library, 2664 file).

**Scan.** Trivy 0.77.0, `--offline-scan`, `--input` no tar do gateway, scanners `vuln,secret,misconfig`. 646 vulnerabilidades (4 CRITICAL, 162 HIGH, 236 MEDIUM, 226 LOW, 18 UNKNOWN), 0 segredos, 0 misconfigurations. O scan não aprova a promoção. A triagem linha a linha da candidata `fc0fa46` não foi repetida: a base de vulnerabilidades é a de 13/12, e a contagem não é a de 11/12.

**Gates do SHA.** `uvx ruff check .` limpo. `uv build` produziu `dist/percival_ai-0.2.1.tar.gz` e o wheel, e `uvx twine check` aceitou os dois. `pytest tests/test_state_contract.py`: 6 passed. `basedpyright` não foi executado. A suíte completa de `pytest` não foi reexecutada.

**Ensaio de instalação.** `scripts/percival-install-smoke.py` no Engine descartável 27.5.1: 15 checks, todos PASS. A evidência está em `.worktrees/artifact-51c33754/install/install-6hchvr0h/results.json`, fora do checkout.

**O que não foi executado.** O ensaio da WebUI pelas portas canônicas não faz parte desta task. Nada rodou em Windows ou macOS reais. Nada foi publicado.

## Fase 3.1 — T8, a contenção `356b114` revisada item a item — 2026-12-13

`356b114` (`fix(install): refuse unsafe recovery and deployment swaps`)
acrescentou três recusas provisórias e dois guardas que não eram “ainda não
implementado”. A T8 compara cada item do diff com o caminho que existe agora
e com o ensaio que o plano já registra. Nenhuma recusa saiu nesta task por
leitura de código: as três mensagens provisórias já tinham saído quando o
caminho real entrou, e os dois guardas ficam.

| Item do diff | O que `356b114` fazia | Situação agora | Prova que autoriza a saída |
|---|---|---|---|
| `scripts/install_bootstrap.py`, `run_protected` | `--operation recover` recusava antes do pull com `automatic recovery is not implemented` | A mensagem não está no código. `recover` não faz pull e chama o stage, que executa `recover_deployment` | [Quinta task da Fase 3](#fase-3--quinta-task-pelo-instalador--2026-12-13): 78 verificações, 0 falhas, inclusive a recusa de identidade ambígua e os dois caminhos de sucesso |
| `scripts/installation_record.py`, tentativa já gravada | Qualquer tentativa em disco recusava com `an activation attempt is already recorded`, sem comparar identidades | A mensagem não está no código. `lifecycle.reconcile` devolve `concluded`, `resumable` ou `ambiguous`; a ambiguidade preserva os artefatos e nomeia o runbook | [Quarta task da Fase 3](#fase-3--quarta-task-pelo-instalador--2026-12-13): 81 verificações, 0 falhas, com a retomada pelo instalador |
| `scripts/installation_record.py`, digest diferente do registro saudável | A troca recusava com `switching images is not yet supported safely` antes de qualquer escrita | A mensagem não está no código. A troca lê o contrato, classifica, recusa `downgrade` e `incompatible`, faz o backup e, se falha depois de parar os escritores, volta ao deployment anterior | [Segunda task](#fase-3--segunda-task-pelo-instalador--2026-12-13), 56 verificações, e [terceira task](#fase-3--terceira-task-pelo-instalador--2026-12-13), 62 verificações, ambas sem falha. O rollback automático é a T6, provada por fixture |
| Registro do deployment inválido | A recusa `the deployment record … is invalid` foi antecipada para antes da preparação do estado | Permanece em `stage_main`, antes de `recover` e antes da troca | Não é recusa provisória. Sai só com um ensaio próprio, que esta task não tem |
| `report_stage_outcome` com saída 0 | Saída 0 sem `outcome=activated`, e qualquer `recover`, virava `result=refused` | Saída 0 com `outcome=recovered` reporta `recovered`. Saída 0 com `outcome=activated` reporta `activated`, exceto em `recover`. Saída 0 sem a prova da operação continua `refused` | O guarda que impede sucesso sem prova permanece. A quinta task mostrou `result=recovered` só depois da saúde provada |

O ajuste `attempt_started` do mesmo commit — não atualizar uma tentativa que
o stage ainda não começou — deixou de ser um flag e passou a ser a ordem do
stage: a reconciliação acontece antes de `begin_attempt`. Uma tentativa que
contradiz a operação não é reescrita.

Nenhum arquivo da IaC mudou nesta task. As três frases provisórias foram
procuradas em `scripts/` e `tests/` e não aparecem. O produto não mudou.

## Fase 4 — Matriz no Linux acessível — 2026-12-13

A matriz fica amarrada à IaC `819640e` (`main`) e à candidata
`percival-gateway:0.2.1-51c3375`, SHA
`51c3375482e927517ca21b217a24001b24e794c8`. Nada foi publicado.

**Onde cada falha para**

| Falha | Onde a operação para |
|---|---|
| Hash, atestação ou dependência divergentes | Antes de pull, claim e escrita de estado. As fixtures de procedência, preflight e recusa da suíte da IaC cobrem esse corte. |
| Execução da plataforma depois do pull | A configuração e o registro saudável ficam intactos. A fixture de backend não Linux recusa sem claim e sem pull. |
| Falha depois de começar a troca | O último `deployment.lock` saudável permanece, com evidência para retomar ou recuperar. Provado na Fase 3 (tasks 2 a 5) e nas fixtures de rollback e `recover`. |

**Linux x86-64**

| Prova | Comando e ambiente | Resultado |
|---|---|---|
| `bash -n` | `bash -n bootstrap/install-percival.sh` na IaC `819640e` | exit 0 |
| ShellCheck | `koalaman/shellcheck@sha256:c9a9cafadb136460fb5a362f6d111427486be1762adb3493d80a56a53c1cc00f`, `--shell=bash -x`, nos dois scripts shell, `--network none` | exit 0 |
| Assets | `python3 scripts/build_install_assets.py --check` | exit 0. `install-percival.sh` 368015 bytes, SHA-256 `9ce9a51f83a79b831f0e4624dd8f24296906f69d4fc8591711ec4046d81c4518`. `install-percival.ps1` 372221 bytes, SHA-256 `976a8bc2f7cdadc9c9ed3a7a121d74ac051faa165bf69b407e823403c1a3cc54` |
| Fixtures | `python3 -m unittest discover -s tests` | 331 testes, 10 pulados (`pwsh` ausente no PATH), exit 0, 64,5 s |
| Contrato de estado no produto | `UV_PROJECT_ENVIRONMENT=/tmp/nb-phase4-venv uv run --with pytest python -m pytest tests/test_state_contract.py -q` no `main` | 6 passed. O `.venv` do checkout continua apontando para um interpretador inexistente e não foi recriado |
| WebUI, login, restart e portas canônicas | `scripts/percival-webui-smoke.py` com o tar `80d22b7a8e8b7d3aa830b6879eea60e143cfb5746a4b3bd519dd3cc40ac1f1c7`, Engine descartável 27.5.1, HOME `/home/bill/Projects/nanobot/.worktrees/phase4-home` | 18 checks, todos PASS. Image ID no Engine descartável `sha256:9c48bad2dcae792f65809c68495aec8ea3c3b6a0df7a01907714795f17673edc`. Evidência em `.worktrees/phase4-scratch/webui-rk2rqoqr/results.json` |

O ensaio da WebUI recusou a ativação com as portas `127.0.0.1:18790` e
`127.0.0.1:8765` ocupadas por um listener descartável, sem alterar
`~/.percival` nem `~/.nanobot`. Com as portas livres, o fixture publicou o
loopback do host, a Compose de instalação foi conferida antes da ativação, o
core respondeu sem provedor, a sessão abriu pela interface, um turno usou o
provedor sintético e a mesma sessão foi relida depois do restart, com novo
login. A página servida é a empacotada na imagem.

O inventário anterior à remoção autorizada encontrou o gateway
`nanobot-nanobot-gateway-1` e o broker `nanobot-percival-mcp-broker-1` já
ausentes (a parada devolveu código 1) e seis containers `positronic-mcp-*`
em execução. O ensaio removeu esses seis, como a remoção autorizada em 11/12
prevê para a campanha, e o diff do estado do operador ficou vazio. Restaurar
a instância continua sendo decisão do operador, no fim do plano.

A recuperação entre duas candidatas não foi repetida com `0.2.1-51c3375`. A
prova vigente continua a quinta task da Fase 3, com A em `0.2.1-921caf9`.

**macOS arm64, neste host**

Não há runner `macos-15` nem Mac com Docker Desktop. O asset shell foi
exercitado pelo Bash 5.3 do host dentro da suíte (argumentos com espaço,
stdio, código de saída, locale, recusa de backend não Linux e de
compartilhamento simulado). O ensaio antigo de Bash 3.2.57 em container não
foi repetido. Pendem o runner, o `mktemp` BSD e a emulação `linux/amd64` no
Docker Desktop.

**Windows x64, neste host**

Não há runner `windows-2025` e `pwsh` não está no PATH: os 10 testes que
executam o asset continuam pulados. O parser do PowerShell 7.4.6, imagem
`mcr.microsoft.com/powershell@sha256:206a748b34deec1b64553fcfa92294fc871c2df5855e9f340df172756bef201f`,
leu `bootstrap/install-percival.ps1` com `Parser.ParseFile` e saiu sem erro
(`parse-ok`). Uma tentativa de apontar `pwsh` para esse container falhou nos
testes de execução porque o container não tem o Python do host; isso não é
defeito do asset. Pendem drive, `\`, ACL, named pipe, `Zone.Identifier`,
política de execução real e Docker Desktop.

**Critérios que permanecem abertos**

O B13 do histórico público, a descrição pública do repositório e a homologação
em Mac Apple Silicon e Windows 11. A recuperação Linux entre `0.2.1-51c3375` e
`0.2.1-921caf9` foi executada mais tarde, no
[Fechamento no Linux](#fechamento-no-linux--recuperação-percurso-público-e-triagem--2026-12-13).
`AGENTS.md` já registra o repositório público e a conta dona desde 11/12. A
aprovação da candidata exata continua com o operador. Nada foi enviado a
nenhum remoto.

## Fase 5 — Promoção dos artefatos — 2026-12-13

Este pedido executou a promoção. A página em percival.positronicbean.com
não foi alterada. Em 13/12 as tarefas de `Download.astro`, schema, `ptbr.md`,
FAQ, teclado e `pnpm` saíram daqui e foram para
[percival-publicar-comando.md](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md).

| Peça | Resultado |
|---|---|
| Tag descartável | `probe-discard-20261213` publicada e removida, HTTP 204 |
| Imagem | `docker.io/pbeanlabs/percival:0.2.1-51c3375` |
| Manifesto | `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f` |
| Image ID após `docker load` | o mesmo digest; tar `80d22b7a8e8b7d3aa830b6879eea60e143cfb5746a4b3bd519dd3cc40ac1f1c7` |
| Pull anônimo | Engine descartável 27.5.1, `linux/amd64`, `nanobot --version` = `v0.2.1` |
| Bundle | `1929cf2e48ff1b226eecfba3287d335cdd79c87e5365d9681c1dfc2dad6d0efd`, 919 bytes |
| Script sh | `9ce9a51f83a79b831f0e4624dd8f24296906f69d4fc8591711ec4046d81c4518` |
| Script ps1 | `976a8bc2f7cdadc9c9ed3a7a121d74ac051faa165bf69b407e823403c1a3cc54` |
| Sidecar | `75a3fc5817f17c8b905005073cc5933d039eb8c7074967a31526ad65a31f06d0` |
| Tag git | `v0.2.1` = `10b9e69809b35c43b52f15456a41b098ef58014072c936dd24f3c67ff0e82b88` |
| Run | `49181970414`, sucesso |
| Inspect público | `result=inspected` no Engine descartável, bundle pela URL da release |

O `actions/checkout` não lê o repositório SHA-256. A tag `8361f62…` falhou
antes de criar release e foi apagada. A tag que permanece busca o conteúdo
com `git init --object-format=sha256`.

`gh attestation verify` em `GH_CONFIG_DIR` vazio aceitou o sidecar, o
workflow e `refs/tags/v0.2.1`. O `curl` público do script passou no
`sha256sum -c`.

O ambiente protegido e a leitura da política de Actions continuam em 403
para `bill-kopp-ai-dev`. A revisão B13 do histórico e a descrição pública do
repositório continuam abertas. A página do produto tem plano próprio e
continua no aviso de pré-lançamento. A recuperação entre esta candidata e
`0.2.1-921caf9`, o percurso de login da tag pública e a triagem do scan
foram registrados em seguida.

## Fechamento no Linux — recuperação, percurso público e triagem — 2026-12-13

O Engine foi o descartável `percival-close-plan`, imagem
`docker:29.10.1-dind@sha256:7cf9bd36769c77fbcdad6eb3d272dff7036ce951202b264ff24918e361d68671`,
Engine ID `5019f2c4-0885-45c8-8fce-0c4cedaddfd6`. O instalador recusa o
Engine 27.5.1 do fixture padrão. Nenhuma porta foi publicada no host:
`127.0.0.1:18790` e `127.0.0.1:8765` seguiram recusando conexão no host. O
instalador e o login correram no namespace de rede desse Engine. O HOME foi
`.worktrees/close-plan-home`. O Engine foi removido ao final. `~/.percival`
e `~/.nanobot` do operador não foram usados.

**Tag pública `v0.2.1`**

O pull anônimo, com `DOCKER_CONFIG` vazio, trouxe
`docker.io/pbeanlabs/percival:0.2.1-51c3375` com manifesto
`sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f`.
O bundle público `1929cf2e…` passou na atestação e o instalador da IaC
concluiu `result=activated state=healthy`. O prompt do produto gravou a
credencial (`credential=usable`). O login HTTP que se seguiu usou uma
senha nova, gravada no estado descartável por recuperação local, porque o
processo que digitou a primeira senha já tinha terminado. A senha não entra
neste registro.

| Prova | Resultado |
|---|---|
| Login na WebUI | HTTP 200, bootstrap com token |
| Persistência | `workspace/close-plan-marker.txt` permaneceu depois do restart |
| Restart | `percival-nanobot-gateway-1` voltou `status=ok`, `ready=true`; novo login HTTP 200 |
| Reexecução | `result=activated state=healthy`, lock no digest público `sha256:b1896970…` |

**Recuperação entre `0.2.1-51c3375` e `0.2.1-921caf9`**

A imagem `0.2.1-921caf9` foi carregada no Engine e publicada num registry
em `127.0.0.1:5000` interno, sem porta no host. O manifesto obtido foi
`sha256:4e6a5cfc715c1859ff880d793050829df9af1c7ea6fa89bcc01f82f0bc4e633b`,
o mesmo digest da Fase 3. A classificação da troca foi `compatible`.

A primeira interrupção, feita só no processo pai, não segurou o filho: a
troca para `0.2.1-921caf9` terminou e o gateway ficou saudável nessa
imagem. A recuperação contada é a seguinte. Com o lock ainda em
`sha256:4e6a5cfc…`, a troca de volta para o digest público foi interrompida
depois de `writers=stopped` e `backup verified=yes`, e antes de regravar o
lock. A tentativa nomeava o digest público e o deployment anterior
`sha256:4e6a5cfc…`.

| Caminho | Resultado |
|---|---|
| Estado compatível | `result=recovered state=recovered`, `state=compatible restored=no missing=0`, container `a5bb1876f445`, imagem `0.2.1-921caf9`, login HTTP 200 |
| Backup reposto | o marcador durável foi apagado com a tentativa ainda presente; `state=restore restored=yes missing=1`; o marcador voltou; login HTTP 200 |
| Sem nada a recuperar | uma segunda recuperação, com o deployment saudável já no ar e sem tentativa, recusou: `the deployment the record names is still running; there is nothing to recover` |

**Triagem do scan**

Trivy 0.77.0, `--offline-scan`, sobre o tar preservado
`80d22b7a…`. 646 registros (611 `debian`, 35 `python-pkg`), 0 segredos, 0
misconfigurations. A classificação comparou a versão instalada com a versão
corrigida. Não aprova a promoção.

| Situação | Registros |
|---|---|
| Sem correção publicada | 361 |
| Versão instalada anterior à correção | 198 |
| Corrigido na versão instalada | 87 |

A exposição somada é de 559 registros (1 CRITICAL, 138 HIGH, 209 MEDIUM,
193 LOW, 18 UNKNOWN). O único CRITICAL exposto continua
`CVE-2026-60002` em `openssh-client 1:10.6p1-1+local1`, sem correção
publicada. `CVE-2016-1908`, `CVE-2023-28531` e `CVE-2023-38408` estão
corrigidos na versão instalada. Os 35 registros Python continuam em
`filelock 4.2.4`, `lxml_html_clean 0.4.5` e `soupsieve 2.10`, com 2 HIGH
(`CVE-2026-126190`, `CVE-2026-126191`). Em relação ao scan de `fc0fa46`,
entraram dois registros e não saiu nenhum: `CVE-2026-148716` em `libc6` e
`libc-bin`, sem correção publicada. A política D-4 permanece: o scan não
reprova o build nem aprova a release.
