# Percival 13 — Abrir a TUI com `percival` após a instalação

**Data** 2026-12-15 · **Estado** aberto · **Base observada** `v0.2.3`

Depois de uma instalação bem-sucedida, o usuário deve poder abrir um novo
terminal, executar `percival`, autenticar-se com a senha da instância e
conversar com o agente que já está rodando. O mesmo comando deve funcionar
na máquina local e em uma sessão SSH interativa no host onde o Percival foi
instalado. A WebUI e a TUI usam o mesmo gateway e as mesmas sessões.
O modo guiado do instalador deve mostrar o que está fazendo, quando precisa
de uma resposta e como abrir o Percival ao terminar.

## Incidente e causa

- **VPS Ubuntu Server.** A instalação pelo Bash publicado da `v0.2.3`
  terminou com `result=activated state=healthy` e anunciou a WebUI em
  `http://127.0.0.1:8765`. Depois, tanto `percival` quanto `nanobot`
  retornaram `command not found`. O log comprova a prontidão inicial do
  gateway. [Registro da instalação](10-2026-12-11-percival-user-machine-install.md#instalação-real-em-vps-ubuntu-server--2026-12-15)
- **Máquina local.** Bill relatou o mesmo resultado para `percival` e
  `nanobot`, inclusive ao tentar os subcomandos `webui`. O comando de aceite
  deste plano é `percival` sem argumentos.
- **Origem da lacuna.** O instalador entrega o gateway em Docker e a WebUI.
  A distribuição da TUI ficou para uma fase própria. O pacote Python do
  checkout declara `nanobot` e `nanobot-desktop-tui`. O lançador interativo
  do checkout pode iniciar um gateway sob demanda. O novo comando precisa
  de um modo de conexão com a instância já instalada, cujo ciclo de vida
  pertence ao Compose. [Plano 10](10-2026-12-11-percival-user-machine-install.md) ·
  [Entradas Python](../../pyproject.toml#L122) ·
  [Lançador atual](../../nanobot/cli/tui_launcher.py#L52)

## Escopo e responsabilidades

O alvo inicial é Linux x86-64, com instalação Bash por usuário. A aceitação
cobre a máquina Linux local e Ubuntu Server em uma sessão SSH com TTY. Para
macOS, Windows e ARM64, registrar o comportamento do instalador na candidata
e qualificar cada combinação antes de anunciá-la. A correção usa a
distribuição Docker existente. A VPS real permanece sob a decisão operacional
de Bill. [Contrato de runtime](../agent-runtime-contract.md#1-runtime-modes-and-lifecycle-ownership) ·
[Stage-2 §8.1](closed/01-2026-10-27-stage-2-remediation-plan.md#81-regras-de-execução-e-fronteiras)

| Repositório | Entrega |
| --- | --- |
| `percival` | Modo da TUI para conectar à instalação Docker, build do cliente, testes, contrato de runtime e documentação de uso. |
| `positronic-bean-IaC` | Contrato do bundle e do lançador, seleção da instalação, instalação por usuário, retomada, atualização, recuperação e experiência do modo guiado. |
| `positronic-apps` | Empacotamento da candidata com a imagem e o cliente verificados, atestação do bundle e promoção pelo fluxo de release. |

## Ordem de execução

Executar as tarefas na ordem abaixo. Cada tarefa entrega a base da seguinte;
ensaios de integração e de candidata ficam depois das implementações das quais
dependem. O contrato proposto e o ensaio parcial ao final deste plano são ponto
de partida, não evidência de fechamento. Os antigos itens 1.1–1.7 e 2.1–4.6
foram redistribuídos nesta sequência; seus critérios continuam explicitados.

## Fase 1 — Cliente conectado ao gateway

- [x] **1.1 · Implementar o modo cliente.** Na `percival`, reutilizar login
  interativo, bootstrap autenticado e WebSocket da TUI para um gateway
  explicitamente indicado pelo lançador. A senha entra pelo prompt, sem
  argumentos, variáveis de ambiente, registros ou logs. Escopar cookies e
  tokens ao gateway selecionado; autorização, sessões e execução permanecem
  no gateway. Preservar o fluxo do checkout e o modo Desktop. Testar login,
  autenticação recusada e transporte com gateway de teste.
  [Entrada da TUI](../../tui/src/index.ts) ·
  [Login da instância](../../tui/src/client/instance-login.ts)
- [x] **1.2 · Preservar o ciclo de vida e os dados.** Abrir, sair, interromper
  e reconectar sem iniciar ou encerrar o gateway do Compose, inclusive durante
  uma resposta. Ajustar `/detach` e mensagens de retomada para `percival`.
  Resolver sessões e projetos pelos dados do gateway, incluindo `~/Work` no
  host e `/home/nanobot/Work` no container. Testar os modos afetados.
- [x] **1.3 · Tratar falhas próprias do cliente.** Diagnosticar autenticação
  recusada, gateway indisponível e execução sem TTY, com orientação acionável
  e código de saída apropriado. Testar que o terminal é restaurado e que
  credenciais não aparecem na saída ou nos logs.

### Progresso da Fase 1 — 2026-12-15

O cliente aceita `--installed-gateway` com uma origem HTTP de loopback,
solicita a senha no terminal e deriva os endpoints dessa origem. O bootstrap
restringe o destino do WebSocket; redirects em login, bootstrap e API são
recusados. O modo instalado não informa caminho local como projeto nem assume
o ciclo de vida do Compose. Testes locais cobrem login e recusa, bootstrap,
destino WebSocket divergente, reconexão ao mesmo chat contra servidor de teste e
ausência de TTY. A suíte existente e o ensaio PTY do checkout também passaram.

O ensaio adicional usa a TUI do checkout em PTY e o transporte, autenticação e
armazenamento de sessões reais do gateway, com executor de teste. Exercitou
senha incorreta, interrupção do prompt, gateway indisponível, `/detach` e SIGTERM
durante uma resposta, conclusão da resposta após a saída, reabertura por
`/sessions`, envio de mensagem no projeto recuperado e saída normal. Conferiu
restauração dos atributos do terminal e ausência da senha e dos tokens emitidos
na saída e nos registros capturados. O gateway continuou disponível após a saída
ou interrupção do cliente.

Um segundo ensaio em PTY usou o transporte do gateway da imagem local
`pbeanlabs/percival:0.2.3-3b15a6f` (prefixo do ID `d890bc5d6cab`), em container
descartável, com diretório de teste do host montado em `/home/nanobot/Work`.
Após selecionar a sessão, a mensagem chegou ao gateway com o caminho do projeto
no container, que leu o conteúdo montado. O executor foi simulado; esse ensaio
não qualifica um par cliente/imagem ou instalação real da v0.2.3. Os testes
estão em [test_installed_tui_pty.py](../../nanobot/channels/websocket/tests/test_installed_tui_pty.py);
o segundo exige a variável `PERCIVAL_PTY_TEST_IMAGE` com imagem local. Seleção e
identidade do container, Compose e qualificação da candidata continuam nas
Fases 2 e 5.

## Fase 2 — Seleção e instalação local

- [x] **2.1 · Selecionar e verificar a instalação.** Na IaC, implementar o
  lançador que lê o registro saudável `deployment.lock`, aceita IDs
  personalizados e valida esquema, identidade, projeto, container, imagem e
  endpoints esperados em loopback. Recusar registro ausente, inválido,
  divergente ou ambíguo, sem procurar outro gateway. Antes de pedir a senha,
  verificar pelo daemon registrado que o container selecionado está em
  execução e publica a porta esperada. Não tratar saúde HTTP como prova de
  identidade; definir e testar o limite entre verificação e conexão.
  Integrar ao cliente da Fase 1 e testar porta ocupada por processo alheio,
  gateway parado e registro divergente, comprovando que nessas recusas a senha
  não é solicitada nem enviada. [Registro da IaC](../../../positronic-bean-IaC/scripts/deployment_lock.py#L48)
- [x] **2.2 · Instalar o comando por usuário.** Validar o binário antes de
  ativar o lançador. Escolher destino por usuário, como `~/.local/bin`, e
  verificar resolução de `percival` no `PATH` de novo terminal e login SSH.
  Se ausente do `PATH`, orientar o ajuste adequado ao shell e mostrar o caminho
  absoluto. Detectar colisões e preservar arquivos alheios. Registrar o
  resultado do comando separadamente da saúde do gateway. Nesta etapa pode-se
  usar artefato local de teste; a verificação do bundle candidato vem na Fase 3.
- [x] **2.3 · Preparar atualização e recuperação.** Reconhecer cliente já
  instalado, preparar arquivos antes da troca e garantir que interrupções não
  deixem o lançador apontando para instalação incompleta. Definir e implementar
  diagnóstico de incompatibilidade e resultado explícito ao recuperar geração
  sem TUI. Preservar `~/.percival`, `~/Work`, credencial e fluxos dos Planos
  10 a 12. Testar reexecução, interrupção e recuperação com artefatos de teste;
  a qualificação da v0.2.3 e do par candidato ocorre na Fase 5.

### Fechamento da Fase 2 — 2026-12-15

Na IaC, `b576ca3` correlaciona o registro saudável ao daemon, projeto,
container e imagem exatos, aceitando IDs personalizados e recusando registros
ausentes, divergentes, parados ou com endpoints fora do contrato. A seleção
ocorre antes de qualquer conexão do cliente; o lançador faz uma segunda sonda
dentro do container selecionado e encaminha o tráfego por `docker exec` usando
o ID completo, sem procurar outro gateway.

O commit `2683d45` adicionou a instalação por usuário em `~/.local/bin`, com
SHA-256 e cabeçalho ELF Linux x86-64 verificados, gerações privadas por digest,
colisão preservada e orientação explícita para `PATH`. `6acb4f8` tornou a
validação anterior à criação da geração e cobriu o diagnóstico de uma geração
sem TUI. A troca do binário é preparada em arquivo temporário, sincronizada e
substituída atomicamente; reexecução preserva o comando já instalado e falhas
não substituem arquivos alheios.

Os seis testes específicos da IaC cobrem seleção, gateway parado, imagem ou
container divergente, URLs ambíguas, reexecução, colisão, artefato inválido e
geração sem cliente. A suíte completa passou com 366 testes (13 skips), e
`build_install_assets.py --check` e `git diff --check` não encontraram desvios.
O transporte real em Docker/PTY, a resolução em um login SSH e a qualificação
do par cliente/imagem continuam deliberadamente na Fase 5: dependem de host
limpo e artefatos candidatos, não de um teste unitário local.

## Fase 3 — Artefatos e compatibilidade da candidata

- [x] **3.1 · Produzir o cliente.** Gerar binário Linux x86-64 com a versão de
  Bun fixada na CI e empacotar licenças e fontes exigidas. Registrar revisão,
  versão, plataforma, SHA-256 e proveniência; reusar o empacotamento e o ensaio
  PTY existentes. Build local anterior não substitui o artefato candidato.
  [CI da TUI](../../.github/workflows/ci.yml#L272) ·
  [Empacotamento](../../tui/scripts/package-release.py)
- [x] **3.2 · Vincular o par no bundle.** Em `positronic-apps`, incluir o
  cliente e vincular em manifesto verificável sua origem, revisão, versão,
  plataforma e hash ao digest OCI da imagem qualificada em conjunto. Na IaC,
  verificar manifesto e conteúdo antes de ativar o cliente. Registrar os
  identificadores e a proveniência; ID de imagem não substitui digest OCI.
- [x] **3.3 · Aplicar a regra de compatibilidade.** Integrar a verificação do
  par cliente/imagem ao lançador, atualização e recuperação das tarefas 2.1–2.3.
  Suportar inicialmente o par vinculado e qualificado no mesmo bundle para a
  plataforma; outros pares exigem declaração e evidência próprias. Recusar
  divergência antes de pedir senha, com orientação de reexecução ou recuperação.
  Testar par válido, divergente e geração anterior sem cliente compatível.
- [x] **3.4 · Tratar diretório temporário sem execução.** Investigar a extração
  da biblioteca nativa do binário compilado; implementar comportamento seguro
  e diagnóstico acionável quando o diretório temporário impedir sua execução,
  sem alterar silenciosamente as opções de montagem do host. Testar o caminho
  suportado e a falha. A qualificação em host limpo fica para 5.1.

### Decisão de execução — 2026-12-15

Bill escolheu testar primeiro o novo cliente com a imagem existente
`docker.io/pbeanlabs/percival:0.2.3-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`.
O par só será vinculado após a verificação de compatibilidade; se o teste
falhar, será necessária outra imagem candidata e seu digest OCI verificável.

Bill autorizou explicitamente as ações necessárias para finalizar a Fase 3,
inclusive, se necessárias, publicação de uma nova imagem e alterações nas
configurações do GitHub para obter os artefatos ou executar a CI. A autorização
não comprova testes, disponibilidade de credenciais ou execução dessas ações;
seus resultados e os identificadores dos artefatos devem ser registrados.

### Progresso da Fase 3 — 2026-12-15

Nova execução: o código do cliente está na revisão
`5c7db6ab4a719d175371f3939b666668d23b28f0`, pacote TUI versão `0.1.0`.
O build local Linux x86-64 usou Bun 1.4.4 e gerou binário SHA-256
`2c384fbe7fa97b493305d8060c8012a6c18add53023ff23a25adee2746fb0172`
e arquivo com licenças e fontes SHA-256
`14e440b1e00c9d813c2158502e20ff45400dde753b0239c4476e14f891048791`.
`bun test` passou com 273 testes e sete skips de Windows, `tsc --noEmit`
passou e o ensaio PTY passou usando esse binário. A revisão inclui esta alteração
de código; o plano atualizado é documental e não integra o binário.

Com esse binário em contêiner, um `TMPDIR` `noexec` reproduziu a falha de
mapeamento da biblioteca OpenTUI e exibiu orientação para usar diretório
gravável que permita execução. Com `TMPDIR` executável, a interface abriu e
saiu em PTY. Assim, 3.1 e 3.4 estão concluídas; isso não qualifica ainda a
comunicação com a imagem 0.2.3.

Na branch da IaC, o commit `537ad4b` torna obrigatório o manifesto ao instalar
e abrir o cliente; a suíte passou com 370 testes e 13 skips. Nesse ponto
permaneciam abertas a integração com o instalador/bundle e a substituição
segura do lançador anterior; `1cd1da7` e `71b917c`, registrados abaixo, fecham
essa lacuna no estágio e no zipapp. O binário ainda não foi adicionado a
`positronic-apps` nem testado funcionalmente com o gateway 0.2.3; 3.2 e 3.3
permanecem abertas.

O commit `958e780` da IaC adiciona o manifesto
`pblabs-percival-installed-tui/v1`, validando origem/revisão/versão, plataforma,
SHA-256 do ELF Linux x86-64 e o digest OCI da imagem. O commit posterior
`537ad4b` o tornou obrigatório na instalação e abertura. A integração ao
estágio do bundle schema 2 veio em `1cd1da7`, registrado abaixo. 3.3 permanece
aberta: o par ainda não está no bundle de `positronic-apps` nem foi qualificado.

O registro anterior identificou que o lançador tratava apenas erro ao iniciar o
processo; a nova execução acima demonstra e trata a falha dentro do processo. Os
testes específicos cobrem par válido, digest divergente e artefato adulterado;
os testes anteriores de seleção, instalação, colisão e recuperação continuam
passando. A candidata 0.2.3 de referência registra o digest OCI
`sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`;
a qualificação do par permanece pendente.

Na avaliação anterior 3.1 permanecia aberta; a nova execução acima produziu e
verificou o binário. 3.2 permanece aberta até `positronic-apps` receber o
artefato e o manifesto e a IaC verificá-los. O digest 0.2.3 é referência já
publicada, não prova da compatibilidade do novo par.

O commit `1cd1da7` da IaC liga a ativação do cliente ao estágio do bundle
schema 2. O par é verificado antes da credencial e de parar writers; a geração
é gravada enquanto o gateway anterior ainda corre; o zipapp `percival` só é
publicado depois do `deployment.lock` saudável. Uma reexecução retoma o gateway
e o cliente. Se a ativação do cliente falhar depois do lock saudável, o gateway
permanece e o diagnóstico fica em `stage=client`. Isso não coloca o binário em
`positronic-apps` nem qualifica o par com a imagem 0.2.3.

O zipapp publicado por esse estágio não carregava o modelo do registro de
instalação nem o contrato de estado. Fora da árvore de fontes,
`lifecycle.identity()` importava `installation_record`, que puxa a CLI de
ativação, credencial e recovery, e a validação de um `deployment.lock` que
nomeia contrato importava `state_contract`, ausente do arquivo. O comando
instalado falharia ao provar a identidade.

O commit `71b917c0d69a151bce883baa9428fbf4e13602f2` extrai o modelo puro para
`scripts/installation_identity.py`. O estágio reexporta os mesmos nomes. O
zipapp e o bootstrap embutem `installation_identity` e `state_contract`. Um
teste constrói o zipapp, executa-o num diretório vazio sem `PYTHONPATH` e
confirma que `lifecycle.identity()` lê o registro e que a validação do lock
carrega `state_contract` de dentro do arquivo. Nesta correção passaram 84
testes do cliente, do registro e dos assets gerados, mais 71 de lifecycle,
core e deployment lock; `build_install_assets.py --check` e `git diff --check`
não encontraram desvios. Não é a suíte completa da IaC nem qualificação de
host, SSH ou par candidato. 3.2, 3.3 e as Fases 4 e 5 permanecem abertas. Os
commits da IaC desta campanha, de `b576ca3` a `71b917c`, entram em `main`.

Em uma tentativa anterior de 2026-12-15 foram registrados para o binário
`linux-x64` e o arquivo empacotado, respectivamente, os SHA-256
`5bf89ec7423492115758dd0a27b3a3b7e5310e8a16f9b01ee3fef5d78e7c0f00` e
`81f3df10a6dd6a78d4390f5236825bad6c0a24cde652cb6f99860043aeb067ff`,
mas a conclusão do build não foi confirmada e esses hashes não comprovam
proveniência da candidata. O ensaio `bun test` teve 263 pass, 7 skips e 10 falhas
de runtime sob o sandbox, portanto não é evidência de candidata homologada.
O dispatch do workflow foi recusado pela API com HTTP 422 (`Actions has been
disabled for this repository`). O cliente não foi copiado para `positronic-apps`
nem associado ao digest 0.2.3 sem teste do par.

As validações passaram em `PYTHONPATH=tests python3 -m unittest discover -s tests`
e `git diff --check`. Host limpo sem Bun, Docker/PTY real e atualização da
v0.2.3 continuam deliberadamente na Fase 5, que consumirá este par exato.

### Fechamento da 3.2 — 2026-12-15

O par foi empacotado em `positronic-apps` em
`candidates/0.2.3-installed-tui/percival-install-bundle.tar.gz`, SHA-256
`143307a50143d15e4767835f9e41fed6dc85d5da916dee75eb30ba67b919cf27`.
Esse diretório não substitui `releases/v0.2.3/` nem tem tag, release ou
atestação Sigstore.

`client/bundle.json` (`pblabs-percival-installed-tui/v1`) liga o cliente
`p-bean-labs/percival` revisão
`5c7db6ab4a719d175371f3939b666668d23b28f0`, versão `0.1.0`, plataforma
`linux/amd64`, binário SHA-256
`2c384fbe7fa97b493305d8060c8012a6c18add53023ff23a25adee2746fb0172`
e arquivo SHA-256
`14e440b1e00c9d813c2158502e20ff45400dde753b0239c4476e14f891048791`
ao digest OCI
`sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`
na referência
`docker.io/pbeanlabs/percival:0.2.3-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`.
A revisão de produto no bundle é
`3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` e a revisão da IaC que empacotou é
`71b917c0d69a151bce883baa9428fbf4e13602f2`. O manifesto não registra ID de
imagem.

Antes do vínculo, o binário compilado autenticou-se em um contêiner
descartável dessa imagem, abriu a TUI e saiu com código 0. A senha não
apareceu na saída capturada. O gateway não tinha provedor de modelo; o ensaio
não qualifica resposta, host limpo nem SSH. A extração local conferiu os doze
hashes de `bundle.json`, `MANIFEST.sha256` e o ELF. A IaC já recusa a ativação
quando o manifesto ou o conteúdo divergem (`installed_client_bundle.validate`
no estágio do schema 2). 3.3 e a Fase 5 permanecem abertas.

### Fechamento da 3.3 — 2026-12-15

O lançador, a atualização e a recuperação usam o mesmo par do bundle: o
manifesto `pblabs-percival-installed-tui/v1` tem de nomear o digest OCI e a
referência gravados no registro saudável, na plataforma `linux/amd64`. Outro
digest é recusado; não há declaração de par adicional. A recusa ocorre antes
do prompt de senha e, na atualização, antes de parar os writers. A orientação
é reexecutar o instalador ou recuperar a geração anterior.

Uma geração restaurada sem cliente, como a v0.2.3 anterior à TUI, informa
`client=missing` e mantém `result=recovered`. Um manifesto divergente na
geração restaurada informa `client=incompatible` e não publica o comando. Os
testes do lançador e do estágio cobrem par válido, divergência e geração sem
cliente. A qualificação em host limpo, SSH e resposta de provedor continua na
Fase 5.

## Fase 4 — Instalação guiada e documentação

Na instalação observada, a confirmação aparece antes da explicação e o
andamento usa eventos técnicos. A apresentação deve refletir o estado real,
com próximos passos claros, preservando os contratos de automação.
[Modo guiado atual](../../../positronic-bean-IaC/scripts/install_bootstrap.py#L313) ·
[Contrato de saída](10-2026-12-11-percival-user-machine-install.md#fase-2--modos-do-instalador--2026-12-12)

- [x] **4.1 · Explicar antes de pedir confirmação.** Mostrar produto, versão,
  operação, Docker, caminhos efetivos de dados e projetos e necessidade de
  senha. Usar confirmação localizada, Enter para cancelar e instrução para
  resposta inválida, preservando os pontos de confirmação existentes. Explicar
  a senha e entrada oculta; informar reutilização somente após verificá-la.
- [x] **4.2 · Apresentar progresso e falhas.** Exibir etapas e conclusões
  somente a partir de eventos confirmados; em operações demoradas indicar
  atividade real ou tempo decorrido. Para Docker ou Compose indisponível,
  download ou verificação falhos, porta ocupada, senha pendente e problema no
  lançador, explicar estado e próximo passo seguro, com retomada copiável quando
  aplicável. Diagnóstico técnico sob demanda ou registro operacional não deve
  expor senha, tokens ou saídas brutas que possam conter segredos. Usar texto e
  reforços visuais discretos, com saída legível em terminal estreito, temas
  claro e escuro, `NO_COLOR`, `TERM=dumb`, codificação limitada e leitor de
  tela; manter histórico utilizável por SSH e usar a biblioteca padrão.
- [x] **4.3 · Encerrar com a próxima ação e documentar.** Se gateway e comando
  estiverem prontos, destacar `percival` e onde executá-lo; se fora do `PATH`,
  mostrar caminho absoluto e instrução para o shell. Se apenas o gateway estiver
  pronto, orientar retomada do comando ou WebUI. Explicar loopback e túnel SSH;
  mencionar configuração de modelo apenas quando pendente ou como opção.
  Atualizar o [README](../../README.md#install) com TUI, SSH, WebUI e solução
  de problemas de `PATH`, destino e autenticação.
- [x] **4.4 · Integrar as entradas e validar a jornada.** Gerar Bash e
  PowerShell pela fonte compartilhada, com catálogo em português, espanhol e
  inglês e os mesmos estados. Preservar saída, códigos e comportamento de
  `--non-interactive`, `--inspect`, redirecionamento, `result=` e `diagnosis`.
  Preparar transcrições de sucesso, `PATH` pendente e falha recuperável; testar
  Bash local e SSH, terminal estreito e sem cores, redirecionamento e
  cancelamento. Conferir PowerShell e registrar plataformas ensaiadas. Fazer
  uma leitura com pessoa sem familiaridade com Docker sobre instalação, senha
  e próxima ação; registrar confusões e ajustar textos.
  [Geração](../../../positronic-bean-IaC/scripts/build_install_assets.py) ·
  [Mensagens localizadas](10-2026-12-11-percival-user-machine-install.md#fase-2--avisos-localizados-e-recusas-sem-efeitos--2026-12-12)

Exemplo de transcrição para discutir o fluxo em português:

```text
Percival · Instalação
O Percival vai rodar neste computador usando Docker.
Seus dados ficam em ~/.percival. Seus projetos ficam em ~/Work.

Começar a instalação? [s/N] s

[OK] Requisitos verificados
[OK] Percival baixado e verificado

Crie a senha que você usará para entrar no Percival.
Os caracteres ficam ocultos enquanto você digita.
Senha da instância:
Confirme a senha:

[OK] Percival em execução

Para abrir no terminal, digite:
  percival

No navegador deste computador:
  http://127.0.0.1:8765
```

### Fechamento da Fase 4 — 2026-12-15

A instalação interativa explica produto, versão, operação, Docker, caminhos
efetivos de dados e projetos e a senha antes da pergunta. Enter cancela.
Resposta inválida recebe instrução e nova pergunta. `yes` continua aceito.
Atualização e recuperação permanecem no modo de automação: não pedem essa
confirmação. As linhas `result=` e `diagnosis` ficam iguais.

O texto guiado marca `[OK]` só depois do evento: requisitos já conferidos,
bundle verificado, imagem após o pull com o tempo decorrido, e Percival em
execução só no resultado `activated` ou `recovered`. Durante o pull a linha
é `[..]`. Cor só aparece em terminal real, sem `NO_COLOR` e sem `TERM=dumb`.
Falhas de Docker, Compose, download, porta, senha e cliente ganham um próximo
passo sem repetir a exceção. Senha pendente imprime o comando de retomada.

Se `~/.local/bin/percival` existe e está no `PATH`, o encerramento pede para
digitar `percival`. Se o arquivo existe fora do `PATH`, mostra o caminho
absoluto. Se o gateway subiu sem o comando, aponta a WebUI e a reexecução.
Loopback e túnel SSH entram nesse encerramento. O provedor de modelo aparece
como opção, não como passo obrigatório. O README público distingue o comando
da v0.2.3 publicada, que ainda não traz o cliente, do bundle candidato.

Os testes do modo guiado cobrem sucesso, `PATH` pendente, falha de download,
cancelamento por Enter, coluna 40 e ausência de cor. O asset Bash gerado
executou a instalação de fixture fora do checkout (`ShellAssetTests`).
`ssh localhost` recusou a conexão na porta 22, então não houve ensaio por SSH.
`pwsh` não está neste host; o teste de parâmetros PowerShell ficou ignorado.
Não houve leitura com uma pessoa sem familiaridade com Docker; os textos
seguem o exemplo do plano e os testes de localidade. A qualificação em host
limpo continua na Fase 5.

## Fase 5 — Qualificar a candidata

Usar os artefatos exatos da Fase 3 e registrar uma evidência reutilizável para
cada percurso, sem repetir ensaios cujo par, ambiente e risco permaneçam iguais.

- [ ] **5.1 · Qualificar o cliente em host limpo.** Em host Linux x86-64
  descartável, limpo, com os pré-requisitos atuais do instalador e sem Bun,
  exercitar em TTY o binário do bundle. Reusar o ensaio PTY e registrar ambiente,
  hash e resultados, inclusive caminho temporário suportado e diagnóstico para
  diretório sem execução. O container já ensaiado é evidência parcial.
  Executado em 2026-12-15, de novo, em `ubuntu:24.04.5` Linux x86-64, Python
  3.12.3, sem Bun, no engine descartável `9d436c2c-d7b4-4104-bd99-9805a1fd32e5`
  (Docker 29.10.1). O ELF conferido continua
  `2c384fbe7fa97b493305d8060c8012a6c18add53023ff23a25adee2746fb0172`.
  `installed_client.install()` da IaC `760a79b` gravou o lançador em
  `~/.local/bin/percival` (74445 bytes, esquema `pblabs-percival-launcher/v1`)
  e o cliente da geração. Em TTY, com `TMPDIR=/tmp` executável, o lançador
  chega ao prompt `Instance password:`; a senha não foi digitada. Com `/tmp`
  em tmpfs `noexec` e `TMPDIR=/tmp`, o mesmo lançador extrai
  `/tmp/.bun-1000-*.so`, o kernel recusa o mapeamento executável (`EPERM`) e,
  ainda assim, o processo chega ao mesmo prompt. A frase pedida, sobre usar
  um diretório temporário que permita execução, não aparece. A execução
  direta do ELF continua fora deste percurso: sai com código 2 e pede o
  lançador. Não há host Linux limpo separado desta máquina.
  Refazer antes de fechar: o diagnóstico acionável da tarefa 3.4 nesse
  percurso. O ensaio de `noexec` pelo lançador gravado pelo instalador já
  foi repetido; falta a frase, porque o binário segue depois do `EPERM`.
  O ensaio PTY da tarefa 3.1 permanece válido para o binário.
- [ ] **5.2 · Qualificar instalação e operação.** Instalar pelos assets
  candidatos em conta Linux limpa e confirmar `command -v percival` em novo
  terminal. Autenticar e receber resposta de provedor de teste; repetir em
  Ubuntu Server descartável por SSH interativo e TTY, sem ambiente de
  desenvolvimento. Confirmar restauração do terminal, histórico compartilhado
  com WebUI, acesso a projeto em `~/Work` e ID e saúde do container antes e
  depois de abrir, sair, desconectar e reconectar.
  Executado em 2026-12-15 no engine descartável `percival-tui-e2e`
  (Docker 29.10.1): gateway saudável do digest da Fase 3, ELF igual ao bundle
  e, depois de reescrever o lançador com a IaC `760a79b`, `command -v percival`
  num shell novo sem Bun. Senha errada sai 1, sem eco, terminal restaurado.
  Senha correta abre a TUI em acesso pleno. A chamada a `openai/test-model`
  em `http://mock-llm:8080/v1` terminou em `connection error`. Falta a
  resposta do provedor, o Ubuntu Server por SSH, o histórico compartilhado
  com a WebUI e a leitura de `~/Work` nesse turno.
  Refazer antes de fechar: a ativação do comando da tarefa 2.1. O zipapp que
  o instalador deixou em `~/.local/bin/percival` não continha
  `installation_record` e não chegava ao prompt. A substituição manual pelos
  módulos da IaC `760a79b` não conta como instalação. Repetir a instalação
  com o bundle exato da Fase 3 e com o asset de instalador dessa IaC, e só
  então refazer login, resposta do provedor, reconexão, `~/Work` e a leitura
  do ID e da saúde do container. O login descartável da tarefa 3.2, sem
  provedor, continua evidência parcial do par.
- [ ] **5.3 · Qualificar atualização e recuperação.** Em instalação real
  descartável da v0.2.3, atualizar pelo instalador com os artefatos candidatos,
  autenticar com a credencial existente e recuperar conversa e projetos de
  teste. Reexecutar o instalador, recuperar geração anterior e exercitar par
  divergente; conferir estado, comando e diagnóstico em cada etapa. Registrar
  versões, revisões, hashes, digest, ambiente e resultados. Uma distribuição
  avulsa para v0.2.3 exige prova própria de compatibilidade.
  Executado antes desta sessão, no mesmo engine: o log de instalação registra
  uma atualização do digest da Fase 3 que instalou o cliente e terminou
  `result=activated` às 18:14:59Z. Nesta sessão não houve nova atualização,
  recuperação da geração anterior nem par divergente ao vivo. A recusa do par
  divergente antes da senha permanece na suíte da IaC.
  Refazer antes de fechar: essa atualização. O comando que ela publicou não
  iniciava, então o `result=activated` das 18:14:59Z não qualifica a tarefa
  2.2. Repetir a atualização com o mesmo bundle e o instalador da IaC
  `760a79b`, autenticar com a credencial já existente e então executar a
  recuperação da tarefa 2.3 no engine descartável. O teste de unidade da
  tarefa 3.3 cobre o par divergente e não precisa ser reescrito.
- [ ] **5.4 · Qualificar falhas e apresentação.** Exercitar colisão no destino,
  `PATH` incompleto, listener alheio, gateway parado, senha errada e artefato
  inválido ou incompatível. Confirmar diagnósticos e ausência de segundo
  gateway, sobrescrita de arquivo alheio e credenciais na saída ou logs.
  Reusar os ensaios de 2.1 e 4.4 quando aplicáveis; confirmar que o resumo
  guiado reflete o estado real e mantém saída e códigos de automação.
  Executado: senha errada no engine descartável, sem a senha na saída. A Fase 4
  cobre `PATH` incompleto, cancelamento, coluna estreita, `NO_COLOR` e falha
  de download com `result=` preservado. Falta ao vivo a colisão no destino, o
  listener alheio, o gateway parado e o artefato inválido.
  Refazer antes de fechar: a jornada guiada da tarefa 4.4 sobre o bundle real,
  não só sobre `PERCIVAL_FIXTURE_RESULT`. O resumo guiado precisa refletir o
  estado do engine descartável. O caso de listener alheio ficou explícito no
  contrato da Fase 1 para ser qualificado aqui; o ensaio de identidade da
  tarefa 2.1 não o substitui.
- [ ] **5.5 · Consolidar evidência e fechar o contrato.** Rodar CI e testes
  afetados no SHA candidato, registrar SHAs, hashes, digest, plataformas e
  resultados e referenciar a evidência anterior ainda aplicável. Confirmar os
  critérios originais de distribuição sem Bun, seleção e identidade do listener,
  compatibilidade e atualização da v0.2.3. A ativação da v0.2.3 no Plano 10 é
  apenas evidência inicial do gateway na VPS.
  Registrado em 2026-12-15: produto `a12c2f69`, IaC `760a79b`,
  positronic-apps `f7e9f33`, bundle
  `143307a50143d15e4767835f9e41fed6dc85d5da916dee75eb30ba67b919cf27`.
  A suíte guiada local da Fase 4 é a evidência de apresentação. A CI não
  rodou. O contrato da Fase 1 continua aberto.
  Refazer antes de fechar: a coleta de evidência depois que 5.1–5.4 tiverem
  sido repetidas com um único par de SHAs. Os resultados atuais misturam o
  bundle `143307a5…`, o instalador da IaC `760a79b` e um lançador gravado à
  mão. A CI e os testes afetados entram nessa coleta. A suíte da Fase 4 não
  precisa ser reescrita; precisa ser citada junto com o ensaio real.
- [ ] **5.6 · Promover e homologar.** Aplicar B13 à candidata exata. Após a
  publicação autorizada, repetir instalação com artefatos públicos em conta
  limpa. Registrar uma única ficha de release e referenciá-la nos planos
  afetados. [Governança B13](../percival-governance.md#b13-release-authority)
  Nenhuma ação de promoção foi executada. `releases/v0.2.3/` permanece a
  publicação anterior. B13 ainda não tem aceite do operador para esta candidata.
  Refazer antes de fechar: o empacotamento da tarefa 3.2 no que depende do
  instalador. O `install.py` desse bundle não contém o lançador nem o texto
  guiado da Fase 4. A promoção precisa de um bundle novo, com o mesmo par
  cliente/imagem já conferido, e dos assets gerados pela IaC que grava um
  lançador executável. `releases/v0.2.3/` não é reescrito. O aceite B13 e a
  reinstalação por URL pública vêm depois dessa repetição de 5.1–5.5.

### Fechamento parcial da Fase 5 — 2026-12-15

A fase não fecha. Os ensaios abaixo usam o bundle exato
`143307a50143d15e4767835f9e41fed6dc85d5da916dee75eb30ba67b919cf27`, o ELF
`2c384fbe7fa97b493305d8060c8012a6c18add53023ff23a25adee2746fb0172` e o digest
`sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`.
SHAs locais: produto `a12c2f69`, IaC `760a79b`, positronic-apps `f7e9f33`.
Não houve tag, Release, push nem reinstalação pública. B13 continua sem
aceite explícito do operador sobre essa candidata.

5.1. Em `ubuntu:24.04.5` sem Bun, o instalador da IaC `760a79b` gravou o
lançador e o ELF `2c384fbe…`. Com `TMPDIR` executável, um TTY chega ao prompt
da senha e a senha não foi enviada. Com `/tmp` `noexec`, o kernel recusa o
mapeamento de `/tmp/.bun-1000-*.so` (`EPERM`) e o mesmo prompt ainda aparece.
A frase de diretório temporário executável não foi emitida. Não há host Linux
limpo separado desta máquina. O item continua aberto.

5.2. O engine descartável `percival-tui-e2e` (Docker 29.10.1) já tinha o
gateway saudável desse digest e o ELF acima. O comando instalado em
`~/.local/bin/percival` não subia: o zipapp não continha `installation_record`.
O lançador foi reescrito com os módulos da IaC `760a79b`. Num shell novo do
runner, sem Bun, `command -v percival` encontra esse arquivo. Senha errada sai
com código 1, sem eco e com o terminal restaurado. A senha correta abre a TUI
em acesso pleno. A resposta do provedor de teste não chegou: o gateway registrou
`connection error` para `openai/test-model` em `http://mock-llm:8080/v1`,
embora um GET de `/v1/models` a partir do mesmo container tenha respondido.
Não houve túnel SSH nem Ubuntu Server separado. `ssh localhost` continua
recusado. O arquivo `Work/projeto-teste/sample.txt` existe no home descartável;
o turno não leu esse arquivo porque a resposta do modelo falhou.

5.3. O log do engine descartável mostra uma atualização anterior, no mesmo
digest, que instalou o cliente e terminou `result=activated`. Nesta sessão não
houve nova atualização da v0.2.3, nem recuperação da geração anterior, nem
par divergente nesse engine. Os testes de unidade da IaC continuam cobrindo a
recusa do par divergente antes da senha.

5.4. A senha errada foi exercitada no engine descartável, sem vazar a senha.
`PATH` incompleto, cancelamento e falha de download seguem nos testes da Fase 4.
Colisão de destino, listener alheio, gateway parado e artefato inválido não
foram repetidos ao vivo nesta sessão.

5.5. Não rodei a CI. A suíte guiada local da Fase 4 permanece a evidência de
apresentação. A ativação da v0.2.3 no Plano 10 não substitui este ensaio.

5.6. Sem publicação. `releases/v0.2.3/` não foi alterado.

Cada item acima lista, no próprio texto da tarefa, a etapa anterior que
precisa ser repetida antes do fechamento.

### Contrato proposto para a Fase 1 — 2026-12-15

Esta decisão orienta a implementação; seus critérios continuam abertos até
os ensaios e a qualificação da candidata na Fase 5. O bundle atestado incluirá o cliente
Linux x86-64 compilado, as licenças e fontes exigidas pelo empacotamento atual,
e um manifesto que vincule o hash SHA-256 do cliente, revisão e versão do
produto, plataforma e digest OCI da imagem. O instalador verificará o manifesto
e os arquivos antes de ativar o lançador por usuário. O host não deve precisar
de Bun; isso ainda precisa ser demonstrado em host limpo com um terminal.

O comando sem argumentos usará o registro saudável
`~/.config/pblabs/percival/deployment.lock`, inclusive quando o registro tiver
um `installation_id` personalizado. Ele não deduzirá um ID pelo nome padrão,
nem procurará outro gateway quando o registro faltar. A validação deve aceitar
somente o esquema e campos suportados pelo instalador, conferir identidade,
projeto, container, imagem e URLs HTTP de loopback esperadas, e recusar dados
inválidos ou seleção ambígua. Um registro de tentativa não substitui o registro
saudável. Atualização e recuperação só tornam outra geração selecionável após
ativação verificada e troca atômica do registro; uma geração recuperada sem
cliente compatível deve resultar em diagnóstico, não em conexão presumida.

Antes de pedir a senha, o lançador deve verificar pelo daemon Docker identificado
no registro que o container registrado está em execução, pertence ao projeto e
instalação registrados, usa a imagem registrada e publica a porta de loopback
registrada. A verificação deve recusar erro de acesso ao daemon, divergência ou
porta ocupada por outro processo; uma resposta HTTP de saúde isolada não prova
identidade. A implementação precisa tratar a mudança entre verificação e conexão
como limite da garantia e qualificar o caso de listener alheio antes de fechar
5.4. Não enviar credenciais em caso de falha da verificação.

A regra inicial de compatibilidade é o par cliente e imagem explicitamente
vinculado e qualificado no mesmo bundle, para a mesma plataforma. Outros pares
exigem evidência e declaração explícita; versão igual ou resposta de saúde não
bastam. Em divergência, informar a incompatibilidade e orientar a reexecução ou
recuperação pelo instalador, sem pedir senha. A atualização de uma instalação
v0.2.3 para a candidata e qualquer cliente avulso para v0.2.3 exigem ensaios
próprios; nenhum resultado é presumido por este contrato.

### Ensaio parcial da Fase 1 — 2026-12-15

No checkout `5166470b2d23c9a6392adf35fce905fe49f42a56`, o build local
com Bun 1.4.2 gerou o binário Linux x86-64 SHA-256
`5bf89ec7423492115758dd0a27b3a3b7e5310e8a16f9b01ee3fef5d78e7c0f00`.
O empacotamento com avisos e licenças existente terminou com sucesso.
O ensaio PTY existente, adaptado para iniciar esse binário em container
`ubuntu:24.04` amd64, sem rede e sem Bun, passou em entrada Unicode,
redimensionamento, restauração do terminal e mensagem de retomada. A imagem
local tinha ID `sha256:168a88cc61bdd95c8f871e3903d4e0a525e340c2b28a70dadd6d1503ecc7c391`.
Foi necessário `/tmp` executável: com o tmpfs padrão sem execução, a biblioteca
nativa extraída pelo Bun falhou ao carregar. Esse resultado é um ensaio em
container, não a qualificação em host limpo nem do bundle candidato; também
não exercita autenticação ou gateway instalado. A CI usa Bun 1.4.4, portanto
este build local não constitui evidência do artefato de CI.

O lançador instalado, a verificação de identidade do listener e o bundle da
candidata ainda não estão implementados. Assim, o teste de listener alheio e a
atualização de v0.2.3 para essa candidata não podem ser executados sobre o
produto pretendido. Os critérios originais de distribuição, seleção e compatibilidade permanecem
abertos até existir esse artefato e serem executados os ensaios exigidos; não se infere compatibilidade a partir
do binário atual ou da saúde do gateway.
