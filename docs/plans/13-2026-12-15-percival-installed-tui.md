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

## Fase 1 — Definir como `percival` encontra e abre a instância

- [ ] **1.1 · Fixar a distribuição.** Validar a proposta de empacotar o
  binário Linux x86-64 da TUI no bundle atestado e instalar um lançador por
  usuário. O cliente roda no terminal do usuário e fala com o gateway por
  HTTP e WebSocket no loopback. Confirmar execução do binário compilado em
  host limpo, com os pré-requisitos atuais do instalador e sem Bun no host.
  Reusar o build, o empacotamento com licenças e o ensaio com terminal
  existentes. [CI da TUI](../../.github/workflows/ci.yml#L272) ·
  [Empacotamento](../../tui/scripts/package-release.py)
- [ ] **1.2 · Selecionar a instalação de forma explícita.** Definir como o
  comando sem argumentos identifica o registro instalado, incluindo IDs
  personalizados. Usar o `deployment.lock` do instalador como registro do
  destino, com validação de esquema, identidade e endpoints esperados em
  loopback. Definir o comportamento após atualização ou recuperação e
  recusar seleção ambígua. Verificar se o listener corresponde ao gateway
  selecionado antes de solicitar a senha. Exercitar o caso de porta ocupada
  por outro processo. [Registro da IaC](../../../positronic-bean-IaC/scripts/deployment_lock.py#L48)
- [ ] **1.3 · Fixar a compatibilidade.** Vincular a origem, versão, plataforma
  e hash do cliente ao bundle e ao digest da imagem qualificada em conjunto.
  Definir quais combinações cliente/gateway são suportadas nas transições
  de atualização e recuperação, com diagnóstico quando o par divergir.
  Para a `v0.2.3` já instalada, qualificar a atualização para a candidata
  pelo instalador. Qualquer distribuição avulsa para a `v0.2.3` depende de
  prova própria de compatibilidade.

### Dependências e ensaios para fechar a Fase 1

O contrato proposto e o ensaio parcial estão registrados ao final deste plano.
Os itens 1.1–1.3 incluem qualificação que depende de entregas das Fases 2 e 3;
essas fases podem avançar antes do fechamento da Fase 1. As tarefas abaixo
explicitam essas dependências e produzem uma única evidência reutilizável na
Fase 5, sem presumir que o contrato já esteja implementado.

- [ ] **1.4 · Preparar o par candidato verificável.** `percival` gera o
  binário Linux x86-64 com a versão de Bun fixada na CI e o pacote com licenças;
  `positronic-apps` inclui o cliente no bundle candidato e vincula, em
  manifesto verificável, origem e revisão, versão, plataforma e SHA-256 do
  cliente ao digest OCI da imagem qualificada em conjunto. A IaC verifica
  manifesto e conteúdo antes de ativar o cliente. Registrar os identificadores
  exatos dos artefatos e a proveniência; build local ou imagem identificada
  apenas por ID não substituem o digest OCI. Esta tarefa alimenta 1.1 e 1.3.
- [ ] **1.5 · Qualificar execução sem Bun e diretório temporário.** Exercitar
  o binário do bundle de 1.4 em host Linux x86-64 descartável e limpo, com os
  pré-requisitos atuais do instalador, sem Bun, em TTY. Reusar o ensaio PTY e
  registrar ambiente, hash e resultados. Investigar a extração da biblioteca
  nativa em diretório temporário: o ensaio parcial falhou com `/tmp` sem
  execução. Definir e implementar comportamento seguro e diagnóstico acionável
  para esse ambiente, sem alterar silenciosamente as opções de montagem do
  host; testar tanto o caminho suportado quanto a falha. O ensaio em container
  já registrado é evidência parcial, não substitui este aceite de 1.1.
- [ ] **1.6 · Implementar e testar a seleção antes da senha.** Na IaC,
  implementar no lançador a leitura e validação do `deployment.lock`, incluindo
  IDs personalizados, esquema, identidade e endpoints de loopback, bem como
  recusas para ausência, divergência ou ambiguidade. Verificar, antes de pedir
  a senha, a correspondência do listener com o gateway selecionado pelo daemon
  e container registrados; definir e testar o limite entre verificação e
  conexão, sem tratar uma resposta de saúde como prova de identidade. Integrar
  ao modo cliente de 2.1 e aos diagnósticos de 2.3. Exercitar um processo
  alheio na porta, gateway parado e registro divergente; comprovar que a senha
  não é solicitada nem enviada nas recusas. Esta evidência fecha o ensaio de
  1.2, respeitados os demais critérios do item.
- [ ] **1.7 · Qualificar atualização e recuperação do par.** Implementar em
  3.1–3.2 a verificação do par cliente/imagem, ativação e troca segura do
  lançador, diagnóstico de incompatibilidade e comportamento explícito ao
  recuperar geração sem TUI. Em instalação descartável real da `v0.2.3`, usar
  o instalador e os artefatos de 1.4 para atualizar à candidata, autenticar com
  a credencial existente e recuperar conversa e projetos de teste. Reexecutar
  o instalador, exercitar recuperação para a geração anterior e par divergente,
  conferindo estado, comando e diagnóstico em cada etapa. Registrar versões,
  revisões, hashes, digest, ambiente e resultados; esta evidência atende 1.3 e
  pode ser referenciada na Fase 5 para o mesmo par e ambiente.

## Fase 2 — Conectar a TUI ao gateway existente

- [ ] **2.1 · Implementar o modo cliente.** Reusar o login interativo da
  instância, o bootstrap autenticado e o transporte WebSocket da TUI. A
  senha entra pelo prompt do terminal e fica fora de argumentos, variáveis
  de ambiente, registros e logs. Escopar os cookies e tokens ao gateway
  selecionado e manter autorização, sessões e execução no gateway.
  [Entrada da TUI](../../tui/src/index.ts) ·
  [Login da instância](../../tui/src/client/instance-login.ts)
- [ ] **2.2 · Respeitar o ciclo de vida do Compose.** Abrir, sair, interromper
  e reconectar a TUI mantendo o gateway em execução, inclusive durante
  uma resposta do agente. Ajustar `/detach`, se disponível nesse modo,
  e as mensagens de retomada ao comando `percival`. Preservar o fluxo do
  checkout e o modo Desktop. Resolver sessões e projetos pelos dados do
  gateway, incluindo a diferença entre `~/Work` no host e
  `/home/nanobot/Work` no container.
- [ ] **2.3 · Tratar falhas na entrada.** Cobrir instalação ausente ou
  ambígua, gateway indisponível ou divergente, autenticação recusada,
  cliente incompatível e execução sem TTY. Emitir diagnóstico acionável e
  retornar ao terminal com código de saída apropriado. Em todos esses
  casos, manter a seleção explícita e o Compose como dono do gateway.

## Fase 3 — Entregar o comando pelo instalador

- [ ] **3.1 · Instalar para o usuário.** Validar o binário antes de ativar o
  lançador. Escolher um destino por usuário, como `~/.local/bin`, e verificar
  a resolução de `percival` no `PATH` de um novo terminal e de um login SSH.
  Para um perfil que não inclui o destino, orientar o ajuste com o comando
  apropriado e indicar o caminho absoluto do executável. Detectar colisões
  com comandos existentes e preservar arquivos alheios. Registrar o
  resultado da instalação do comando separadamente da saúde do gateway.
- [ ] **3.2 · Atualizar e recuperar com segurança.** Fazer a reexecução
  reconhecer o cliente já instalado. Preparar os arquivos antes de trocar
  o lançador e tratar interrupções de modo que ele aponte apenas para uma
  instalação completa e compatível. Qualificar recuperação para a geração
  anterior, inclusive quando ela não tinha TUI, com um resultado explícito
  para o comando após a recuperação. Preservar `~/.percival`, `~/Work`, a
  credencial existente e os fluxos de recuperação dos Planos 10 a 12.
- [ ] **3.3 · Atualizar o guia publicado.** Mostrar `percival` como entrada
  da TUI, incluindo o uso depois de conectar por SSH. Documentar a WebUI
  como acesso pelo navegador e indicar o que fazer quando `PATH`, destino
  ou autenticação impedirem o acesso. [README](../../README.md#install)

## Fase 4 — Tornar a instalação guiada clara e agradável no terminal

Na instalação observada, `guided operation=install` e `continue? [yes/no]`
aparecem antes de o instalador explicar o que fará. O andamento usa sinais
como `stage=state` e `token=token-missing`. Ao terminar, o usuário recebe
a URL e o caminho do registro, mas ainda precisa descobrir como abrir o
agente. A apresentação deve traduzir esses eventos em etapas, decisões e
próximas ações a partir do estado real da instalação.
[Modo guiado atual](../../../positronic-bean-IaC/scripts/install_bootstrap.py#L313) ·
[Contrato de saída](10-2026-12-11-percival-user-machine-install.md#fase-2--modos-do-instalador--2026-12-12)

- [ ] **4.1 · Explicar antes de pedir confirmação.** Abrir com `Percival`, a
  versão e uma frase sobre o que a operação fará. Na primeira instalação,
  dizer que o serviço vai rodar em Docker, onde ficam os dados e que será
  preciso criar uma senha. Informar os caminhos efetivos de dados e projetos
  quando estiverem resolvidos. Usar uma confirmação simples e localizada,
  com Enter para cancelar e uma instrução curta para resposta inválida.
  Preservar as decisões e os pontos de confirmação já exigidos pelo
  instalador. Antes do prompt de senha, explicar para que ela serve e que os
  caracteres digitados ficam ocultos. Ao reutilizar uma credencial, mostrar
  que a senha existente continua válida se a verificação confirmar isso.
- [ ] **4.2 · Dar ritmo e hierarquia visual.** Usar cabeçalho curto, espaço
  entre grupos e uma linha por etapa visível, por exemplo `Verificando os
  requisitos`, `Baixando o Percival` e `Confirmando que o Percival está
  pronto`. Mostrar conclusão somente quando o evento correspondente for
  confirmado. Em operações demoradas, explicar o que está sendo aguardado
  e indicar atividade real ou tempo decorrido, sem percentuais inventados.
  Usar texto para identificar sucesso, espera, aviso e erro, com cor e
  símbolos discretos como reforço. Prever saída legível em tema claro e
  escuro, terminal estreito, `NO_COLOR`, `TERM=dumb`, codificação limitada
  e leitor de tela. Preferir uma sequência de linhas que fique no histórico
  e funcione por SSH, usando a biblioteca padrão do bootstrap.
- [ ] **4.3 · Transformar falhas em próximos passos.** Para cada falha comum,
  dizer o que aconteceu, o que já foi feito e qual ação é segura, com um
  comando de retomada copiável quando for aplicável. Distinguir Docker
  ausente, Docker inacessível, Compose ausente, falha de download ou
  verificação, porta ocupada, senha pendente e problema no lançador.
  Descrever a ausência do token opcional somente se ajudar a explicar uma
  função indisponível. Exibir um diagnóstico técnico sob demanda ou apontar
  para o registro operacional quando ele existir. Manter senha, tokens e
  saídas brutas de subprocessos que possam conter segredos fora desse
  diagnóstico e da tela.
- [ ] **4.4 · Encerrar com uma ação copiável.** Se o gateway e o comando
  estiverem prontos, destacar `percival` e dizer onde executá-lo. Se o
  lançador estiver instalado fora do `PATH`, mostrar o caminho absoluto e
  a instrução pertinente ao shell. Se só o gateway estiver pronto, declarar
  isso e informar como retomar a instalação do comando ou acessar a WebUI.
  Explicar que a URL de loopback funciona no computador onde o Percival
  roda. Para navegador em outro computador, apontar para as instruções de
  túnel SSH. Só pedir que o usuário configure um modelo quando essa etapa
  estiver pendente ou apresentar a configuração como opção condicional.
- [ ] **4.5 · Reusar a apresentação nas entradas do instalador.** Gerar Bash
  e PowerShell pela fonte compartilhada, com o mesmo vocabulário e os
  mesmos estados. Ampliar o catálogo de mensagens que já trata português,
  espanhol e inglês, incluindo confirmação, progresso, erros e resumo.
  Ativar a apresentação guiada conforme o modo da operação e a presença
  de terminal. Preservar as mensagens estáveis em `stdout` e `stderr`, os
  códigos de saída e o comportamento de `--non-interactive`, `--inspect`
  e da saída redirecionada. Manter `result=` e `diagnosis` disponíveis para
  automação e suporte. [Geração dos instaladores](../../../positronic-bean-IaC/scripts/build_install_assets.py) ·
  [Mensagens localizadas](10-2026-12-11-percival-user-machine-install.md#fase-2--avisos-localizados-e-recusas-sem-efeitos--2026-12-12)
- [ ] **4.6 · Validar a jornada sem consultar o log técnico.** Preparar
  transcrições de instalação concluída, instalação com `PATH` pendente e
  falha recuperável. Exercitar Bash em sessão local e SSH, terminal estreito
  e sem cores, entrada ou saída redirecionada e cancelamento antes da
  confirmação. Conferir a apresentação e o contrato de saída na entrada
  PowerShell, registrando as plataformas efetivamente ensaiadas. Em uma
  leitura com uma pessoa sem familiaridade com Docker, verificar se ela
  consegue dizer o que será instalado, quando deve digitar a senha e qual
  comando usar para abrir o agente ou continuar após uma falha. Registrar
  os pontos de confusão e ajustar os textos antes de fechar a etapa.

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

## Fase 5 — Qualificar a candidata

| Percurso | Critério de aceite |
| --- | --- |
| Instalação nova em Linux | Instalar pelos assets candidatos em conta limpa. Em outro terminal, `command -v percival` resolve o lançador. `percival` abre a TUI, autentica com a senha da instalação e recebe resposta de um provedor de teste. |
| Ubuntu Server por SSH | Repetir com Bash em Ubuntu Server descartável, com sessão SSH interativa e TTY, sem ambiente de desenvolvimento. O comando abre a TUI pelo loopback do servidor e restaura o terminal ao sair. |
| Gateway e estado compartilhados | Abrir na WebUI a conversa usada na TUI e confirmar o histórico. Comparar ID do container e saúde antes e depois de abrir, sair, desconectar e reconectar a TUI. Conferir acesso a um projeto de teste sob `~/Work`. |
| Atualização e recuperação | Partir da `v0.2.3`, atualizar, autenticar com a mesma senha e recuperar uma conversa existente. Reexecutar o instalador e exercitar retomada e recuperação. Conferir estado, arquivos de projeto e resultado do comando em cada geração. |
| Falhas relevantes | Exercitar colisão no destino, `PATH` incompleto, listener alheio, gateway parado, senha errada e artefato inválido ou incompatível. Conferir diagnósticos e ausência de segundo gateway, sobrescrita de arquivo alheio ou material de autenticação em saída e logs. |
| Instalação guiada | Usar as transcrições e o ensaio da Fase 4 para comprovar que o resumo reflete o estado real e oferece a próxima ação. Conferir que o instalador continua utilizável sem cor e que a automação mantém a saída e os códigos existentes. |

- [ ] **5.1 · Registrar a evidência.** Rodar CI e os testes afetados no SHA
  candidato. Usar o ensaio existente de pseudoterminal como base e testar
  o percurso pelo comando instalado com os artefatos candidatos. Registrar
  SHAs, hashes, digest, plataformas e resultados. A ativação da `v0.2.3`
  registrada no Plano 10 é a evidência inicial do gateway na VPS.
- [ ] **5.2 · Promover e homologar.** Aplicar B13 à candidata exata. Após
  a publicação autorizada, repetir a instalação a partir dos artefatos
  públicos em conta limpa. Registrar uma única ficha de release e
  referenciá-la nos planos afetados. [Governança B13](../percival-governance.md#b13-release-authority)

### Contrato proposto para a Fase 1 — 2026-12-15

Esta decisão orienta a implementação; os itens 1.1–1.3 continuam abertos até
os ensaios e a qualificação da candidata. O bundle atestado incluirá o cliente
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
1.2. Não enviar credenciais em caso de falha da verificação.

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
produto pretendido. Permanecem abertos 1.1–1.3 até existir esse artefato e
serem executados os ensaios exigidos; não se infere compatibilidade a partir
do binário atual ou da saúde do gateway.
