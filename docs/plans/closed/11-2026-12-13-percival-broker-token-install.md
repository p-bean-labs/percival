# Percival 11 — Validar o token MCP Docker e preparar `~/Work` na instalação

**Data** 2026-12-13 · **Estado** fechado em 2026-12-26. Fases 0 a 5 concluídas no código e no ensaio Linux. A divergência de bind de uma candidata já registrada passou a ser recusada antes de concluir a ativação ([Recusa da divergência](#recusa-da-divergência--2026-12-26)). Windows, macOS e a página de instalação não foram exercitados e não foram declarados homologados. O instalador publicado não mudou. **Arquivado em 2026-12-26.**

Uma instalação por Docker deve detectar um token MCP Docker ilegível para o gateway antes de ativar
a candidata. O mesmo instalador deve preparar `~/Work` como raiz padrão dos projetos. Na WebUI e no
TUI, o usuário poderá pedir um projeto pelo nome, gravar arquivos nele já no primeiro turno e
retomá-lo na mesma conversa após reiniciar o gateway.

## Diagnóstico da instalação publicada

| Fato | Valor |
| --- | --- |
| Instalador | `install-percival.sh` da tag `v0.2.1`, SHA-256 `9ce9a51f83a79b831f0e4624dd8f24296906f69d4fc8591711ec4046d81c4518` |
| Comando | `--non-interactive --adopt-state --installation-id host-percival --version 0.2.1` |
| Resultado | `result=activated state=healthy`, `credential=usable`, `init=sync config=preserved` |
| Imagem | `docker.io/pbeanlabs/percival:0.2.1-51c3375`, manifesto `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f` |
| Token | `~/.percival/mcp-docker/broker-token`, modo `0640`, UID `1000`, GID `1999` |
| Gateway | `percival-nanobot-gateway-1`, UID `1000`, GID `1000`. Sem `PERCIVAL_BROKER_TOKEN_GID`, o cliente usa `65532` para o grupo do token. |
| Configuração e senha | `config.json` e `auth/verifier.json` conservaram data e tamanho. |

A WebUI recusou o token com `token-permissions` e a mensagem “Broker token owner, group or mode does
not match this gateway.” `BrokerClient.token()` lê o arquivo e valida o conteúdo e os metadados no
contexto do gateway. Um token válido em modo `0600` do UID do gateway passa. Quando há leitura de
grupo, a regra exige o GID dedicado. Por isso o arquivo observado, em modo `0640` e GID `1999`, foi
recusado antes da requisição de rede. [Regra do cliente](../../../nanobot/mcp_docker/client.py#L78)

A etapa de estado prova o bind, executa `onboard` ou `workspace sync` e verifica a credencial da
WebUI. Hoje ela deixa a leitura do token para o gateway. O comando `nanobot mcp-docker doctor`
também tenta consultar a saúde do broker, que fica fora do Compose de distribuição.
[Etapa protegida](../../../../positronic-bean-IaC/scripts/installation_record.py#L822) ·
[Comando doctor](../../../nanobot/cli/mcp_docker_f1.py#L24)

## Decisões e limites

- **Token MCP Docker.** Executar a mesma leitura do gateway na etapa protegida, com a imagem pinada,
  o usuário do Compose e o bind de estado. A ausência do arquivo permite prosseguir. Uma recusa de
  leitura ou validação impede a ativação da candidata. O arquivo permanece com seu dono, grupo, modo
  e conteúdo. A disponibilidade do broker continua fora do critério de instalação.
- **Raiz de projetos aprovada por Bill em 2026-12-14.** Na instalação, adoção, atualização e
  reexecução, localizar `Work` no perfil do usuário do host. Criar somente se estiver ausente.
  Reutilizar o diretório existente, vazio ou preenchido, preservando seus arquivos, subpastas,
  propriedade e permissões. Cada projeto novo ocupa uma subpasta própria, como `~/Work/orcamento`.
  No container, a mesma raiz fica em `/home/nanobot/Work`.
- **Estado da instância.** `~/.percival` mantém configuração, credenciais, sessões e memória global.
  `agents.defaults.workspace` continua sendo o workspace operacional, usado para inicialização e
  memória. Projetos antigos permanecem onde estão e continuam selecionáveis conforme o fluxo atual.
  Transferir projetos existentes requer uma migração explícita. O backup de estado cobre
  `~/.percival` e o usuário administra o backup de `Work` separadamente.
  [Contrato de runtime](../../agent-runtime-contract.md#2-config-filesystem-and-credentials) ·
  [Backup de estado](../../../../positronic-bean-IaC/docs/state-backup.md#what-the-copy-carries)
- **Orientação do agente.** O gateway anuncia a raiz efetiva ao modelo e disponibiliza a ferramenta
  de criação. O `AGENTS.md` distribuído ganha uma orientação curta para workspaces novos. Arquivos
  instalados e personalizados são preservados. Uma skill fica reservada para procedimentos
  reutilizáveis de inicialização, como convenções de README, estrutura de diretórios ou configuração
  de Git.
- **Operação e distribuição.** O trabalho usa fixtures e ambientes descartáveis. A intervenção sobre
  o token deste host, sua rotação, a criação ou alteração do grupo do broker e a operação dos
  contêineres `percival-mcp-*` e `percival-fase3` ficam fora do plano. A tag `v0.2.1` permanece com
  os bytes publicados. A próxima candidata segue o fluxo versionado do
  [Plano 10](10-2026-12-11-percival-user-machine-install.md#fase-5--promover-os-artefatos-e-habilitar-a-página).

As escolhas de interface nas tarefas abaixo são propostas técnicas para implementação. Os caminhos,
a preservação de dados e o comportamento aprovados acima são os critérios da entrega.

## Ordem de implementação

| Entrega | Responsável | Dependência |
| --- | --- | --- |
| Fase 0 · Checagem do token | Percival e IaC | A etapa da IaC consome a interface do produto. Segue em paralelo com o contrato de projetos. |
| Fase 1 · Contrato da raiz | Percival | Define a configuração que o runtime e o Compose compartilham. |
| Fases 2 e 3 · Criação, sessão e instruções | Percival | Usam a raiz efetiva da Fase 1. O prompt acompanha a disponibilidade da ferramenta da Fase 2. |
| Fase 4 · Preparação e montagem no host | IaC | Pode começar com o contrato da Fase 1. A integração exige a imagem com as interfaces do token e da raiz. |
| Fase 5 · Verificação e documentação | Percival e IaC | Exercita a mesma combinação de imagem, bundle e scripts candidata à distribuição. |

## Fase 0 — Validar o token antes da ativação

- [x] **0.1 · Expor a checagem local no produto.** Acrescentar uma operação de diagnóstico do CLI
      que resolva `mcp-docker/broker-token` a partir da configuração selecionada, como o gateway, e
      chame `BrokerClient.token()`. Definir um resultado estável com status e código de saída.
      Distinguir `token-missing`, que permite prosseguir, de `token-permissions`,
      `token-unreadable` e `token-invalid`, que recusam a candidata. Descartar o valor lido e
      manter o segredo fora de argumentos, saída e logs. Reutilizar a regra do cliente e o GID
      efetivo em vez de reproduzir a política na IaC.
      [CLI MCP Docker](../../../nanobot/cli/mcp_docker_f1.py) ·
      [Testes atuais do token](../../../tests/mcp_docker/test_broker_token.py)
- [x] **0.2 · Integrar à etapa protegida do instalador.** Após provar o bind de estado e antes de
      `onboard`/`workspace sync`, da credencial e da partida da candidata, executar a operação em
      um contêiner efêmero da imagem pinada. Usar o mesmo usuário e os mesmos parâmetros efetivos de
      configuração e de grupo do gateway, com o estado montado para leitura e sem rede. Resultado
      desconhecido ou falha na execução da checagem gera recusa com diagnóstico. Para token presente
      e recusado, registrar `stage=state` e o motivo e orientar a reconciliação externa. Em uma
      troca que já parou os escritores, propagar a falha ao rollback existente.
      [Ordem da ativação](../../../../positronic-bean-IaC/scripts/installation_record.py#L822) ·
      [Recuperação](../../../../positronic-bean-IaC/docs/recovery.md)
- [x] **0.3 · Provar a decisão nos dois pontos de entrada.** Exercitar no produto `0600` aceito,
      `0640` aceito com GID dedicado, `0640` com outro GID recusado, ausência, leitura impossível e
      conteúdo inválido. Provar que o comando conclui sem requisição de rede. Na instalação, usar
      estado adotado e provar que a ausência e o token privado válido permitem a ativação com o
      restante da etapa em ordem. Reproduzir a recusa por GID com fixture e verificar
      `result=refused`, candidata fora de execução e token intacto. Na atualização, verificar a
      preservação ou restauração do gateway anterior conforme a etapa da recusa.
      Provado em 2026-12-14 nos testes do produto, na fixture da etapa protegida e na
      checagem em contêiner real no Engine descartável
      ([Registro de execução](#registro-de-execução)).

## Fase 1 — Configurar a raiz de projetos no gateway

- [x] **1.1 · Fixar o contrato de configuração.** Definir no schema um campo opcional para a raiz de
      projetos e sua forma de injeção pelo Compose. A receita da distribuição fornece
      `/home/nanobot/Work` em tempo de execução, preservando os bytes de `config.json` adotado. Uma
      forma de implementação é um override do instalador lido explicitamente pelo carregador com
      precedência sobre o valor de arquivo nessa receita. Provar o caso de configuração já
      existente. Esse caminho do carregador usa `Config.model_validate(data)` e precisa de teste
      próprio para o override. Registrar campo, precedência e resolução de caminho no contrato de
      runtime. [Schema](../../../nanobot/config/schema.py#L120) ·
      [Carregador](../../../nanobot/config/loader.py#L46)
- [x] **1.2 · Resolver a raiz efetiva no runtime.** Validar o caminho no filesystem que o gateway
      vê. Exigir um diretório existente, acessível ao processo e distinto das árvores operacionais e
      de estado, sem sobrepor suas fronteiras. O instalador prepara a raiz do host. O gateway
      consome a raiz existente. Uma sessão sem projeto selecionado começa no workspace operacional.
      O gateway retorna um diagnóstico de configuração ou acesso se ela foi configurada e está
      indisponível. Usar a mesma raiz validada para registrar a ferramenta, montar o prompt e
      resolver destinos. Uma falha de acesso posterior deve produzir erro da operação, inclusive se
      o bind desaparecer.
- [x] **1.3 · Preservar a configuração anterior.** Exercitar arquivo legado sem a nova opção,
      execução com a raiz desabilitada e imagem nova com receita antiga. Nesses casos, o agente
      mantém o workspace atual e o seletor de projetos existentes. Exercitar também configuração
      adotada com a raiz injetada pela receita nova e verificar que `onboard` e `workspace sync`
      continuam trabalhando no workspace de estado.
      [Inicialização do estado](../../../../positronic-bean-IaC/scripts/installation_record.py#L587)

## Fase 2 — Criar projetos e vincular a sessão

- [x] **2.1 · Registrar a ferramenta no gateway.** Expor uma operação de criação que recebe apenas o
      nome do projeto, como `orcamento`. Aceitar um único componente de diretório. Definir limites
      e recusar nomes vazios, caminhos absolutos, separadores, travessia e nomes incompatíveis com
      os hosts suportados. A resposta informa o nome e o caminho efetivo em caso de sucesso ou um
      motivo acionável em caso de recusa. Registrar a ferramenta somente quando o contexto do turno
      oferecer a capacidade e puder aplicar o escopo. A WebUI e o TUI conectados ao gateway usam o
      mesmo runtime. A ação cria a pasta e seleciona o projeto. A escrita de README e demais
      arquivos segue pelas ferramentas existentes.
      [Registro de ferramentas](../../../nanobot/agent/loop.py#L618)
- [x] **2.2 · Conter a criação e tratar concorrência.** Validar o pai efetivo contra a raiz
      configurada e as regras existentes de acesso. Criar exclusivamente um diretório filho, com uma
      operação atômica que distingue criação de colisão. Tratar diretório, arquivo e link
      preexistentes como colisão, preservando o destino. A criação também precisa respeitar a
      fronteira da raiz quando o diretório ou destino é substituído durante a operação. Em repetição
      ou disputa pelo mesmo nome, só a chamada que criou a pasta seleciona o projeto. A outra recebe
      a orientação para abrir o projeto existente ou escolher outro nome. Manter o modo de acesso do
      turno e as proteções de filesystem, shell e sandbox.
      [Política de escopo](../../../nanobot/security/workspace_access.py#L239) ·
      [Regras de caminho](../../../.agent/security.md#workspace-restriction)
- [x] **2.3 · Trocar o escopo antes das próximas ferramentas.** Hoje o turno fixa o escopo na
      entrada, e o executor pode paralelizar chamadas independentes. Usar a divisão existente de
      lotes para que a criação rode isolada e as chamadas posteriores só comecem após a transição.
      Atualizar o contexto do turno no executor antes de criar tarefas filhas. A escrita relativa e
      o shell devem usar o projeto novo, e a próxima invocação do modelo deve refletir esse projeto.
      Se a criação falhar, manter o escopo anterior e devolver ao modelo o erro sem executar as
      escritas ou o shell que dependiam da criação naquela resposta. Provar que outro turno
      simultâneo conserva seu próprio escopo.
      [Escopo inicial do turno](../../../nanobot/agent/loop.py#L1207) ·
      [Particionamento de lotes](../../../nanobot/agent/tools/execution.py#L294)
- [x] **2.4 · Salvar e publicar o escopo.** Usar os metadados existentes de sessão para registrar o
      caminho e o modo de acesso quando a política permite persistência. Seguir o ciclo de gravação
      do gateway, inclusive checkpoints e encerramento. Se a criação já foi confirmada e uma escrita
      posterior falhar, conservar o projeto criado e seu escopo para a próxima tentativa. Turnos sem
      persistência seguem sua política de sessão, e permissões enviadas por outro turno ou cliente
      continuam passando pela validação existente. Conferir que uma mensagem enfileirada ou uma
      atualização tardia do cliente não sobrescreve a seleção com um caminho antigo. Publicar o
      escopo efetivo pelo transporte existente de atualização da sessão, preservando o seletor para
      projetos antigos. [Escopo por turno](../../../nanobot/security/workspace_access.py#L128) ·
      [Coordenador WebSocket](../../../nanobot/session/webui_turns.py#L569) ·
      [Metadados na WebUI](../../../nanobot/webui/workspaces.py#L363)

## Fase 3 — Orientar o modelo e atualizar o template

- [x] **3.1 · Incluir a instrução no prompt de sistema.** Quando a ferramenta estiver disponível
      naquele turno, informar a raiz efetiva que o modelo e as ferramentas veem. Orientar o modelo a
      chamar a ferramenta em pedidos de projeto novo sem pasta indicada, a aguardar o resultado
      antes de escrever e a continuar no diretório ativo em pedidos de retomada. Preservar a seleção
      explícita de um projeto existente. Quando houver troca de escopo, refletir o caminho novo no
      bloco de projeto ativo e nos caminhos relativos. Conferir que instrução e ferramenta são
      habilitadas juntas e que o prompt não anuncia um caminho do host inacessível ao gateway.
      [Montagem do prompt](../../../nanobot/agent/context.py#L101)
- [x] **3.2 · Atualizar a cópia distribuída de `AGENTS.md`.** Mencionar brevemente a ferramenta e
      `~/Work` como padrão no host da instalação Docker. O texto usa a raiz efetiva informada pelo
      gateway quando disponível e preserva o padrão de outros runtimes. Exercitar instalação nova,
      reexecução com o template antigo e atualização com arquivo personalizado, sem substituir
      cópias instaladas. O carregador pode omitir a cópia que coincide com o template atual. Por
      isso a instrução necessária ao modelo vem do prompt e funciona também para sessões com
      `AGENTS.md` antigo. Conferir se a mudança do template altera o tratamento da cópia padrão
      anterior pelo carregador e validar a instrução resultante.
      [Template do agente](../../../nanobot/templates/AGENTS.md) ·
      [Carregamento de documentos](../../../nanobot/agent/context.py#L194) ·
      [Sincronização de templates](../../../nanobot/utils/helpers.py#L967)

## Fase 4 — Preparar, montar e preservar `Work` na instalação

- [x] **4.1 · Resolver e preparar no host.** Resolver uma vez o caminho absoluto do perfil nativo da
      conta, pelas fontes Python compartilhadas entre Bash e PowerShell. No Windows, usar o perfil
      nativo entregue ao Docker Desktop. Manter a resolução e a renderização sem efeitos e limitar a
      criação à etapa protegida. Criar a pasta sob a conta da instalação apenas se estiver ausente e
      revalidar se outro processo a criar no intervalo. Reutilizar diretórios existentes com seu
      conteúdo e metadados de acesso. Tratar arquivo, link ou junction em `Work` como conflito de
      caminho quando desviarem da raiz esperada, preservando o objeto encontrado. A inspeção do
      instalador continua somente leitura.
      [Bootstrap compartilhado](../../../../positronic-bean-IaC/scripts/install_bootstrap.py) ·
      [Preparação protegida](../../../../positronic-bean-IaC/scripts/installation_record.py#L822)
- [x] **4.2 · Renderizar e validar a receita.** Substituir a validação que hoje exige um único bind
      pela validação dos dois binds esperados, de estado e de projetos, em gateway e perfil CLI.
      Para `Work`, exigir origem absoluta do host, destino `/home/nanobot/Work`, leitura e escrita
      e `create_host_path: false`. Manter a pinagem de imagem, o usuário e os outros limites do
      Compose. Injetar a configuração definida na Fase 1 apontando para o destino interno. Verificar
      que caminhos com espaços, drive e barras do Windows preservam a origem prevista após
      `docker compose config`.
      [Renderização e validação](../../../../positronic-bean-IaC/scripts/distribution_compose.py)
- [x] **4.3 · Provar acesso efetivo antes da troca.** Usar a imagem pinada, o Engine selecionado e o
      UID:GID efetivo da receita. Provar que o container lê um dado escrito pelo host e que o host
      lê o dado gravado pelo container em `Work`. Reservar arquivos ou diretório temporário
      exclusivos para a prova e remover apenas o que a prova criou, inclusive em falha. Recusar
      caminho inválido, bind indisponível ou acesso insuficiente antes de iniciar a candidata e,
      numa atualização, antes de parar o gateway anterior quando a prova independe da parada.
      Informar se o problema está no caminho, nas permissões ou no acesso do Docker ao diretório.
      Preservar os arquivos existentes e usar o bind de estado para a checagem do token.
      [Prova atual do bind de estado](../../../../positronic-bean-IaC/scripts/installation_record.py#L498)
- [x] **4.4 · Correlacionar ativação e retomada com a receita.** Estender a prova de saúde para
      conferir no contêiner inspecionado origem, destino e escrita do bind de projetos esperado para
      a candidata. Aplicar a verificação à instalação normal, à candidata em execução sem registro
      concluído e ao caso em que o registro já nomeia a candidata. Divergência pede reconciliação e
      impede concluir a tentativa como ativada. Preservar a receita validada por geração e usar essa
      receita como fonte da expectativa no rollback ou `recover`. A receita antiga com apenas o
      bind de estado continua recuperável. A recuperação com receita nova valida também o bind de
      projetos. Preservar `Work` na troca, na restauração de `~/.percival` e na retirada do core.
      [Conferência do contêiner](../../../../positronic-bean-IaC/scripts/health_gate.py#L345) ·
      [Retomada](../../../../positronic-bean-IaC/scripts/installation_record.py#L1044) ·
      [Receitas por geração](../../../../positronic-bean-IaC/docs/deployment-lock.md)
- [x] **4.5 · Gerar e verificar as duas entradas.** Regenerar os assets Bash e PowerShell no fluxo
      da IaC. Rodar `build_install_assets.py --check` e os testes afetados de Compose, etapa
      protegida, saúde, registro, recuperação e assets. Exercitar as entradas com perfis
      descartáveis, com espaço no caminho e com resolução nativa no runner Windows. Conferir que os
      dois assets e o bundle invocam o mesmo contrato do produto.
      [Gerador de assets](../../../../positronic-bean-IaC/scripts/build_install_assets.py) ·
      [Testes do instalador](../../../../positronic-bean-IaC/tests/test_installation_record.py)

## Fase 5 — Verificar e documentar a candidata

- [x] **5.1 · Exercitar o gateway pelos pontos de entrada normais.** Usar um provedor de teste
      determinístico para emitir criação e escrita no mesmo lote, validar o diretório efetivo das
      ferramentas e verificar a instrução de sistema antes e depois da troca. Cobrir colisão,
      destino inválido, escopo anterior após falha, isolamento entre sessões e reabertura de sessão
      persistida. Conferir seleção de projeto existente, execução sem a opção e o comportamento com
      `AGENTS.md` padrão anterior, atual e personalizado. Reusar as suítes afetadas de configuração,
      executor, escopo, prompt e sessão.
      [Testes do executor](../../../tests/agent/test_runner_tool_execution.py) ·
      [Escopo de mensagens enfileiradas](../../../tests/agent/test_queued_workspace_authority.py)
- [x] **5.2 · Fazer o ensaio ponta a ponta.** Na candidata instalada em perfil descartável, pedir
      “Crie um projeto chamado orcamento e escreva um README”, sem fornecer caminho. Conferir que o
      gateway chamou a ferramenta, registrou o escopo da conversa e gravou
      `~/Work/orcamento/README.md` no host no mesmo turno. Recriar o gateway e reexecutar o
      instalador. Na mesma conversa, pedir “Atualize o README” e conferir o mesmo arquivo do host. A
      WebUI e o TUI devem exibir ou retomar o escopo retornado pelo gateway pelo transporte
      existente. Fazer uma criação real e comprovar a retomada em ambos os clientes sem duplicar a
      instalação.
- [x] **5.3 · Executar os cenários de instalação e recuperação abaixo.** Capturar antes e depois o
      conteúdo e a identidade do diretório e dos arquivos sentinela, a propriedade e as permissões
      ou ACLs disponíveis no host. Verificar que sobras de probes, caminhos extras e alterações nos
      arquivos preexistentes estão ausentes. Usar o resultado da prova para documentar as diferenças
      observadas por plataforma.
- [x] **5.4 · Vincular evidência à candidata.** Registrar revisões de Percival e IaC, manifesto OCI
      e plataforma, identificação do bundle, hashes dos dois scripts e host/Engine de cada ensaio.
      Reusar a
      [matriz do Plano 10](10-2026-12-11-percival-user-machine-install.md#fase-4--matriz-e-critérios-de-liberação)
      . O Engine Linux descartável prova bind, atualização e rollback reais. Runners Bash e
      PowerShell provam os adaptadores e assets. Em hosts Docker Desktop disponíveis, provar o bind
      real com perfil nativo, registrar backend e indicar pendências quando não houver ambiente.
      Reusar a mesma evidência quando ela cobre o mesmo artefato e contrato.
- [x] **5.5 · Atualizar a documentação da candidata.** Registrar a checagem do token no contrato de
      estado e a raiz, a ferramenta e as regras de persistência no contrato de runtime. Atualizar o
      guia de instalação com exemplos de criação e retomada, os caminhos do host e do container, a
      preservação de `Work`, o diagnóstico de falhas e o escopo de backup. O README e a página de
      instalação passam a anunciar essas capacidades quando houver uma versão publicada que as
      entregue.
      [Contrato de estado da IaC](../../../../positronic-bean-IaC/docs/installation-record.md) ·
      [Contrato de runtime do Percival](../../agent-runtime-contract.md)

### Cenários da candidata

| Cenário | Resultado a demonstrar |
| --- | --- |
| Primeira instalação com `Work` ausente | Cria o diretório no perfil correto, prova o acesso pelo uid/gid da receita e ativa o gateway com os dois binds. |
| Primeira instalação com `Work` vazio e, em outra fixture, com `Work` preenchido | Reutiliza o diretório. Na fixture preenchida, todos os sentinelas, subpastas e permissões observadas são preservados. |
| Adoção de estado com token ausente, válido e recusado | Os dois primeiros prosseguem quando as outras condições passam. A recusa identifica o motivo na etapa de estado, deixa a candidata fora de execução e conserva o token. |
| `Work` ocupado por arquivo ou inacessível ao usuário do Compose | Recusa antes de ativar a candidata, preserva o caminho e fornece diagnóstico de correção. |
| Atualização de receita anterior com `Work` preenchido | Ativa a receita nova usando a mesma pasta, mantém os sentinelas e preserva configuração, credencial e sessões. Abrir um projeto antigo continua funcionando para os caminhos acessíveis ao runtime. |
| Reexecução e retomada de candidata já em execução | Conserva os projetos e comprova o bind da receita esperada antes de concluir ou confirmar a ativação. Exercitar também a divergência do bind. |
| Falha após interromper os escritores e rollback | Recupera a receita anterior, comprova sua saúde e preserva `Work`. Cobrir recuperação com receita de um bind e com receita de dois binds. |

Fechar o plano com os resultados das Fases 0 a 5 e as pendências por plataforma. A promoção da
versão usa o registro e o fluxo do Plano 10.

## Registro de execução

### Fase 0 — Checagem do token antes da ativação (2026-12-14)

**Base:** Percival `36b145a4` e IaC `c17d5f0`, ambos com árvore limpa no início. Nenhum contêiner vivo
(`percival-nanobot-gateway-1`, `positronic-mcp-*`), token real de `~/.percival` ou tag publicada foi
alterado.

**Interface entregue no produto (0.1).** `nanobot mcp-docker check-token [--config <config.json>] [--json]`
em `nanobot/cli/mcp_docker_f1.py` resolve `<pai da config>/mcp-docker/broker-token` como `doctor` e o
gateway, chama `BrokerClient.token()` e descarta o valor lido. Com `--json`, emite uma linha
`{"status": ..., "token": ...}`; sem `--json`, emite `token=<status> path=<caminho>` (mais a mensagem
estática do cliente na recusa). Códigos de saída: `0` para `ok` e `token-missing`; `1` para
`token-permissions`, `token-unreadable` e `token-invalid`; `2` para falha inesperada (por exemplo, erro
ao resolver o caminho da configuração).

**Integração na etapa protegida (0.2).** `check_broker_token` em
`scripts/installation_record.py` roda em `activate_deployment` logo após `prove_bind` e
`foreign_write_allowed` e antes de `update_attempt("init")` / `initialize_state`, da credencial e da
partida da candidata. Usa a imagem pinada, `--user` do Compose, `--network none`, `--config
/home/nanobot/.percival/config.json` e bind de estado `readonly`. Status ausente/desconhecido, saída sem
JSON ou falha do contêiner geram recusa com `stage=state`. Token recusado gera `RecordError` com
`stage=state`, nomeia o status e orienta reconciliação externa sem alterar dono, grupo, modo ou conteúdo.
Numa troca que já parou os escritores, a exceção segue para o rollback automático existente. Assets
`bootstrap/install-percival.sh` e `bootstrap/install-percival.ps1` regenerados; contrato documentado em
`docs/installation-record.md` e `docs/recovery.md` da IaC.

**Achados e ajustes de implementação:**

1. **`entrypoint.sh` exige estado gravável.** Com usuário não-root, o entrypoint da imagem aborta se
   `$HOME/.percival` não for gravável, o que impediria montar o bind `readonly`. A checagem usa
   `--entrypoint nanobot` no contêiner efêmero para executar somente a CLI de leitura.
2. **GID efetivo do gateway.** A receita de distribuição (`distribution_compose.render()`) não injeta
   `PERCIVAL_BROKER_TOKEN_GID` no serviço do gateway; portanto o gateway sempre aplica o fallback
   `65532` do cliente. Repassar o `PERCIVAL_BROKER_TOKEN_GID` do shell do host ao contêiner de checagem
   criaria um falso positivo (aprovando um `0640` que o gateway recusaria). A checagem não herda essa
   variável do host, reproduzindo o contexto efetivo do gateway — inclusive recusando o caso observado
   (`0640`, UID `1000`, GID `1999`).
3. **Retomada de tentativa na fixture.** Na suíte da IaC, reutilizar a mesma instalação após uma recusa
   faz o `lifecycle.reconcile` concluir a tentativa em andamento sem repetir `activate_deployment`. Os
   testes de falha da checagem usam instalações independentes para exercitar o caminho de recusa.

**Verificação executada:**

| Repositório | Comando | Resultado |
| --- | --- | --- |
| Percival | `pytest tests/mcp_docker/test_broker_token.py -q --no-cov` (venv `.worktrees/venv-main`) | 27 passed: `0600` aceito, `0640` com GID dedicado aceito, `0640` com outro GID (fallback e explícito) recusado, ausência, `chmod 000`, UTF-8 inválido, conteúdo curto/vazio, `--config` explícito e proibição de rede |
| Percival | `nanobot mcp-docker check-token` real (venv) sobre fixtures temporárias | `token-missing`/`0`, `ok`/`0` (`0600` e `0640` com GID dedicado), `token-permissions`/`1` (`0640` sem GID dedicado), `token-invalid`/`1` |
| Percival | `ruff check .` | limpo |
| Percival | `basedpyright --pythonpath .worktrees/venv-main/bin/python nanobot/cli` | 0 erros, 0 avisos (o `.venv` do checkout continua apontando para `/usr/local/bin` inexistente) |
| IaC | `python3 -m unittest discover -s tests -p "test_installation_record.py" -q` | 60 passed: ordem `token-check → init → credential → gateway` na adoção sem token e com `0600`, recusa por GID sem vazar GID do host e com token intacto, falha/saída desconhecida/silenciosa e rollback com gateway anterior restaurado |
| IaC | `python3 -m unittest discover -s tests -p "test_install_assets.py" -q` | 52 passed, 10 skipped (`pwsh` ausente) |
| IaC | `python3 scripts/build_install_assets.py --check`, `bash -n bootstrap/install-percival.sh`, `ruff check --select F,E9 scripts/ tests/` | limpos e em sincronia |

**Ensaio em contêiner real (0.3), no mesmo dia.** O ensaio anterior falhou porque o HOME ficava em
`/tmp`, árvore que `docker:27.5.1-dind` cobre com tmpfs. A retomada usou
`scripts/percival-disposable-env.sh up --home /var/tmp/percival-fase0-rehearsal --name percival-fase0-dind`
e o Engine `27.5.1` respondeu pelo socket do ensaio. A imagem pinada
`pbeanlabs/percival:0.2.1-51c3375` foi carregada só nesse Engine. Ela ainda não contém o comando
`check-token`; o módulo `nanobot/cli/mcp_docker_f1.py` do commit `437c9807` foi montado, somente
leitura, sobre
`/app/.venv/lib/python3.12/site-packages/nanobot/cli/mcp_docker_f1.py`, que é o arquivo que o
interpretador do `nanobot` importa. `BrokerClient.token()` permaneceu o da imagem. O contêiner efêmero
usou `--user 1000:1000`, `--network none`, `--pull never`, bind de estado `readonly` em
`/home/nanobot/.percival` e não recebeu `PERCIVAL_BROKER_TOKEN_GID`. O token de prova tinha 64 bytes e
não é o de `~/.percival`.

| Caso | Resultado |
| --- | --- |
| Arquivo ausente | exit `0`, `token-missing` |
| `0600`, UID `1000` | exit `0`, `ok`; SHA-256 do arquivo inalterado |
| `0640`, UID `1000`, GID `65532` | exit `0`, `ok` |
| `0640`, UID `1000`, GID `1999` | exit `1`, `token-permissions`; modo, dono, grupo, tamanho e SHA-256 iguais |
| Conteúdo curto em `0600` | exit `1`, `token-invalid` |
| Modo `000` | exit `1`, `token-unreadable` |
| Inspeção do contêiner | `NetworkMode=none`, usuário `1000:1000` |

A saída JSON nomeou só o caminho do token. O fixture foi removido com `down --purge-home`. Nenhum
contêiner permaneceu no Engine descartável, e o daemon do host não recebeu a imagem nem o estado de
prova. A ativação completa do instalador continua exigindo Engine >= 28; essa versão não foi necessária
para a checagem isolada, que é o que a etapa protegida executa.

### Fase 1 — Raiz de projetos no gateway (2026-12-14)

`agents.defaults.projectRoot` é opcional. Ausente, nulo ou em branco, a raiz fica
desabilitada e a sessão sem projeto continua no workspace operacional. A receita injeta
`/home/nanobot/Work` por `PERCIVAL_PROJECT_ROOT`. O carregador lê a variável depois de
`Config.model_validate(data)`, com precedência sobre o arquivo, e não a grava de volta.
`resolve_project_root` exige um diretório existente, legível, gravável e atravessável,
sem coincidir nem conter o workspace operacional ou o estado, e sem estar dentro deles.
Diretório ausente, arquivo, acesso negado ou sobreposição devolvem diagnóstico. `onboard
--refresh` e `workspace sync` seguem no workspace de estado; o sync não altera os bytes
adotados. Contrato em `docs/agent-runtime-contract.md`. A montagem no Compose fica na Fase 4.

### Fase 2 — Criar projetos e vincular a sessão (2026-12-14)

`create_project` recebe só o nome e aparece no turno quando a raiz efetiva está
disponível, o canal é `websocket` e a sessão não desabilitou a ferramenta. A
criação usa `mkdir` no descritor da raiz. Diretório, arquivo ou link já
existentes ficam intactos e a chamada perdedora não seleciona o projeto. Se a
raiz muda durante a operação, o diretório criado é removido e o escopo anterior
permanece. A ferramenta roda sozinha no lote. Depois do sucesso, o executor
rebinda o escopo antes das ferramentas seguintes, a escrita relativa cai no
projeto novo e o bloco `Current Project` da próxima invocação aponta para ele.
Se a criação falha, `write_file`, `edit_file`, `apply_patch` e `exec` posteriores
da mesma resposta não rodam. Outro turno conserva o próprio escopo.

A seleção grava `workspace_scope` com `revision` crescente quando a sessão
permite persistência, segue o checkpoint do gateway e sai em `session_updated`
com o escopo efetivo. Mensagem ou `set_workspace_scope` com revisão mais antiga
não substitui essa seleção. O seletor continua valendo quando envia a revisão
atual. Turno sem persistência não grava a sessão. O prompt de orientação e o
`AGENTS.md` ficam na Fase 3.

### Fase 3 — Orientar o modelo e atualizar o template (2026-12-14)

O prompt de sistema ganha a raiz efetiva e a orientação de `create_project` só
quando o turno registra a ferramenta. O texto pede a ferramenta para um projeto
novo sem pasta, espera o resultado antes de escrever, continua no diretório
ativo na retomada e preserva a seleção de um projeto existente. A troca de
escopo atualiza o bloco `Current Project`, que é a base dos caminhos relativos.
A raiz anunciada é a que `resolve_project_root` entrega ao gateway.

`nanobot/templates/AGENTS.md` menciona `create_project` e `~/Work` no host da
instalação Docker, e mantém o workspace ativo nos outros runtimes. `sync_workspace_templates`
continua sem substituir arquivo existente. A cópia idêntica ao template atual é
omitida pelo carregador. Uma cópia do template anterior deixa de coincidir e
passa a entrar no prompt. A orientação obrigatória permanece no prompt de
sistema, também para `AGENTS.md` antigo ou personalizado.

### Fase 4 — Preparar, montar e preservar `Work` (2026-12-14)

A resolução do perfil fica em `profile_text`, sem criar diretório. No Windows o
perfil é `USERPROFILE`, o caminho nativo que o Docker Desktop recebe. A criação
de `Work` ocorre só na etapa protegida: ausente cria, diretório existente é
reusado com conteúdo e modo intactos, e arquivo, link ou junction é conflito
de caminho com o objeto preservado. A inspeção continua somente leitura.

A receita passa a ter dois binds, estado e projetos, no gateway e no perfil
CLI. O destino dos projetos é `/home/nanobot/Work`, com origem absoluta,
leitura e escrita e `create_host_path: false`. `PERCIVAL_PROJECT_ROOT` aponta
para esse destino. `docker compose config` conserva origem com espaço, drive e
barras do Windows.

A prova de `Work` usa a imagem pinada e o usuário da receita, antes de parar o
gateway anterior. Ela grava e apaga só os dois nomes exclusivos da prova. A
recusa distingue caminho, permissão e acesso do Docker. O bind de estado
continua sendo o da checagem do token.

A saúde da candidata exige o bind de projetos gravável quando a receita o
nomeia. Receita antiga, só com o bind de estado, continua recuperável. Rollback
e `recover` leem a receita da geração. A retirada do core não apaga `Work` nem
`~/.percival`. Os assets Bash e PowerShell foram regenerados.

Pendência em 2026-12-14: este host não tem runner Windows. A resolução nativa
foi exercitada no teste com `USERPROFILE`, e o caminho com espaço e drive foi
conferido por `docker compose config`. O ensaio ponta a ponta ficou para a Fase
5 e foi executado em 2026-12-26
([Ensaio descartável](#ensaio-descartável--2026-12-26)).

### Fase 5 — Verificar e documentar a candidata (2026-12-14)

**5.1.** As suítes de criação, prompt, executor, escopo enfileirado, contexto e
raiz passaram: 96 testes. Cobrem criação e escrita no mesmo lote, colisão,
falha sem trocar o escopo, isolamento entre turnos, revisão antiga, seleção
explícita, raiz ausente e `AGENTS.md` anterior, atual e personalizado.

**5.2 e 5.3.** Em 2026-12-14 não houve instalação da candidata num perfil
descartável. A imagem publicada `0.2.1-51c3375` não contém `create_project` nem
`PERCIVAL_PROJECT_ROOT`. O daemon deste host é Engine `29.10.1`
(`3ff6ad9a-7b61-4001-847a-8bffd1742cc7`) e não foi usado para ativar a
candidata. Naquela data, os cenários da tabela seguiam cobertos pelas fixtures
da etapa protegida, não por sentinelas num Engine descartável. WebUI e TUI não
foram abertos. O ensaio posterior está em
[Ensaio descartável](#ensaio-descartável--2026-12-26): 5.2 passou e 5.3
permanece aberta só pela divergência de bind.

**5.4.** Revisões locais antes desta documentação: Percival `3c95b9cd`, IaC
`97c64c4`. Assets regenerados na Fase 4, ainda não publicados:

| Asset | Bytes | SHA-256 |
| --- | --- | --- |
| `bootstrap/install-percival.sh` | 383839 | `110afebe860f0b6c8dcc4b39ed245f2db1091b4b026a6e03affc9c9affa25bd6` |
| `bootstrap/install-percival.ps1` | 388045 | `9ed6eaa5eed712d3ba91cfaf3a35b1837538d282a278f95f19cf3e5cb9e8973c` |

Não há manifesto OCI novo. A tag `v0.2.1` permanece com os bytes publicados.
Bash foi conferido com `bash -n` e os testes de asset. PowerShell não rodou:
`pwsh` ausente. Não há Docker Desktop neste host.

**5.5.** O contrato de runtime registra a raiz, `create_project` e a revisão do
escopo. O contrato de instalação registra a checagem do token, `Work`, o
diagnóstico e o limite do backup. Em 2026-12-14, o README e a página de
instalação não anunciavam a capacidade. A conferência de 2026-12-26 corrige o
estado posterior: o README do fonte publicado já anuncia `~/Work` e
`create_project`; a página de instalação ainda não. Ver
[Auditoria contra o código](#auditoria-contra-o-código--2026-12-26).

### Instalação real em VPS Ubuntu Server (2026-12-15)

O ensaio em VPS registrado no Plano 10 usou o asset Bash `v0.2.3`, cuja
integridade SHA-256 foi conferida, e concluiu com `credential=usable` e
`result=activated state=healthy`. O instalador reportou
`token=token-missing`; isso é permitido e confirma apenas a instalação sem
arquivo de token. Não houve validação de token presente, permissões do token,
conectividade ou prontidão do broker. A preparação de `Work` foi reportada
como `bind=ok`; este log não registra preservação de conteúdo preexistente ou
após reinício. Os detalhes e limites da execução estão no
[registro do Plano 10](10-2026-12-11-percival-user-machine-install.md#instalação-real-em-vps-ubuntu-server--2026-12-15).

### Ensaio descartável — 2026-12-26

O ensaio usou o instalador público `v0.2.4`, SHA-256
`b5689bdb8f4ed00b6624ccb589dd4ed0a997b054679136e8ace5dee4aa451c96`, e a imagem
`docker.io/pbeanlabs/percival:0.2.4-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`,
plataforma `linux/amd64`. O Engine foi
`docker:29.10.1-dind`, id `f49757da-d812-40af-9097-f8bb874f7c13`, sem publicar
`127.0.0.1:18790` nem `127.0.0.1:8765` no host. O gateway vivo
`e276d9fb79a4` permaneceu saudável. Os perfis ficaram sob
`/var/tmp/percival-plan11/homes`, não no HOME do operador. Nada foi publicado.

**5.2.** Num perfil descartável, a WebUI pediu “Crie um projeto chamado
orcamento e escreva um README”, sem caminho. O provedor foi sintético, não um
modelo real. O gateway chamou `create_project`, publicou `session_updated` com
`/home/nanobot/Work/orcamento` e gravou
`Work/orcamento/README.md` no host no mesmo turno. O fixture reemitiu
`write_file` nos pedidos seguintes até o fim do turno; isso é limite do
fixture, não um segundo pedido do usuário. O gateway foi recriado e o
instalador reexecutado: `work=reused`, `credential=usable`,
`result=activated`. Na mesma conversa, “Atualize o README” alterou o mesmo
arquivo. O TUI instalado no perfil descartável listou a sessão, retomou a
conversa e também gravou nesse arquivo. A WebUI usou a porta publicada do
ensaio, não a do gateway vivo.

**5.3.** Resultados no mesmo Engine:

| Cenário | Resultado |
| --- | --- |
| `Work` ausente | Criou `Work` em `0700`, UID/GID `1000`, sem filhos. Os dois binds ficaram graváveis. `result=activated`. O contêiner usou `1000:1000`. |
| `Work` vazio | Reusou o diretório em `0750`, sem filhos e sem sobra de prova. `result=activated`. |
| `Work` preenchido | Sentinela, subpasta e hashes permaneceram iguais, inclusive modos `0640`, `0750` e `0600`. `result=activated`. |
| Adoção sem token | `token=token-missing` e `result=activated`. |
| Adoção com token válido | `token=ok`. Modo `0600`, UID/GID `1000` e SHA-256 inalterados. `result=activated`. |
| Adoção com token recusado | `token-permissions`, `result=refused`, candidata fora de execução. Modo `0640`, UID `1000`, GID `1999` e SHA-256 inalterados. |
| `Work` ocupado por arquivo | `result=refused` antes da ativação. O arquivo e o SHA-256 permaneceram. Diagnóstico de caminho. |
| `Work` inacessível | `result=refused`. Diretório `root:root` `0755` inalterado. Diagnóstico de permissão. |
| Rollback de um bind | Instalação `0.2.1` interrompida depois de `writers=stopped` e `backup verified=yes`. `result=recovered` na imagem `0.2.1-51c3375`, só com o bind de estado, sentinela inalterado e gateway saudável. |
| Rollback de dois binds | Instalação `0.2.2` com os dois binds, interrompida no mesmo ponto. `result=recovered` na imagem `0.2.2-4fd3fbf`, com os dois binds, sentinela inalterado e gateway saudável. |
| Reexecução | A reexecução de 5.2 reportou `work=reused`, `bind=ok` e conservou o projeto. |
| Divergência de bind | Não passou. Com o registro já nomeando o digest, um contêiner em execução da mesma imagem e com outra origem de `Work` recebeu `result=activated`. A prova de saúde não rodou. O contêiner continuou no diretório divergente. Uma tentativa anterior recusou por conflito de nome e não ativou, mas o diagnóstico não nomeou o bind. |

Naquele ensaio a caixa 5.3 ficou aberta por essa divergência. A recusa posterior
está em [Recusa da divergência](#recusa-da-divergência--2026-12-26). Windows,
macOS e a página de instalação não foram exercitados. Nenhuma suíte foi
reexecutada por este ensaio.

### Limites que não fecharam a Fase 5.3

| Plataforma | Limite |
| --- | --- |
| Linux | Fechado pela recusa de 2026-12-26. A divergência de bind não conclui mais a ativação. |
| Windows | Runner e Docker Desktop ausentes. A decisão do Plano 10 não homologou o host e não era critério de 5.3. |
| macOS | Docker Desktop ausente. A mesma decisão não era critério de 5.3. |
| Página | O README publicado anuncia `~/Work` e `create_project`. A página de instalação ainda não anuncia nenhum dos dois. Isso não era critério de 5.3. |
| Publicação | O instalador publicado `v0.2.4` não contém a recusa. Este fechamento não promove artefato nem muda tag. |

### Auditoria contra o código — 2026-12-26

Conferência de leitura do código atual do Percival e da IaC, anterior ao ensaio
descartável do mesmo dia. Nenhuma suíte foi reexecutada. Naquele momento as
caixas 5.2 e 5.3 estavam abertas. O ensaio posterior marcou 5.2 e manteve 5.3
aberta. Nada foi publicado por esta auditoria.

O diagnóstico do topo descreve a instalação `v0.2.1`, não a árvore atual. No
código atual, `nanobot mcp-docker check-token` chama `BrokerClient.token()`,
descarta o valor lido e distingue `ok`, `token-missing`, `token-permissions`,
`token-unreadable` e `token-invalid`. Na IaC, `check_broker_token` roda depois
da prova do bind e antes de `onboard`, da credencial e da partida. O contêiner
é efêmero, sem rede, com estado somente leitura, e não recebe
`PERCIVAL_BROKER_TOKEN_GID`.

`agents.defaults.projectRoot` é opcional. `PERCIVAL_PROJECT_ROOT` entra depois
da validação, tem precedência e não volta para o `config.json`.
`resolve_project_root` exige diretório existente, acessível e sem sobrepor o
workspace operacional nem o estado. `create_project` recebe só o nome, cria um
filho no descritor da raiz e trata colisão sem alterar o destino. A ferramenta
entra num turno `websocket` com raiz utilizável e sessão que não a desabilitou.
Ela roda isolada. Se falha, `write_file`, `edit_file`, `apply_patch` e `exec`
posteriores da mesma resposta não rodam. A seleção grava `workspace_scope` com
revisão crescente e sai em `session_updated`. O prompt anuncia a raiz só quando
a ferramenta está disponível. O template distribuído cita `create_project` e
`~/Work` sem substituir cópia instalada.

No instalador, `Work` só é criado se estiver ausente. Arquivo, link ou junction
permanecem intactos. A receita tem os dois binds, destino
`/home/nanobot/Work`, `create_host_path: false` e a variável de ambiente. A
prova de acesso ocorre antes de parar o gateway anterior. A saúde exige o bind
gravável quando a receita o nomeia.

O fonte `3b15a6fc` é ancestral do HEAD e contém `check-token` e
`create_project`. O README desse commit, e o README atual, anunciam `~/Work` e
`create_project`. A busca no fonte de `pblabs-landing-pages/percival/src` não
encontrou esses anúncios na página de instalação.

Os hashes de 5.4 são o snapshot local de 2026-12-14, ainda não publicado naquela
data. Em 2026-12-26, a árvore local da IaC tinha outros bytes, medidos no
worktree e não identificados como asset de uma tag publicada:

| Asset local | Bytes | SHA-256 |
| --- | --- | --- |
| `bootstrap/install-percival.sh` | 428976 | `b5689bdb8f4ed00b6624ccb589dd4ed0a997b054679136e8ace5dee4aa451c96` |
| `bootstrap/install-percival.ps1` | 433182 | `9eba15c0ba761ca0e3bb9a62b900609d482a2fe1f001247d471eaaec1045e55a` |

A instalação real da `v0.2.3` no VPS não fecha 5.2 nem 5.3. Ela reportou
`token=token-missing` e `bind=ok`, sem token presente, preservação de conteúdo,
criação, retomada ou rollback. O ensaio descartável posterior fechou 5.2 e
deixou 5.3 aberta apenas pela divergência de bind. A recusa posterior fechou
essa caixa sem publicar o instalador.

### Recusa da divergência — 2026-12-26

A IaC `e8cb46d` correlaciona o gateway em execução com a origem de `Work` da
receita antes de aceitar `concluded`. Se a origem, o destino ou a escrita
divergem, a etapa recusa em `stage=health`, conserva o lock e a tentativa, e
não reporta ativação. Receita só com o bind de estado continua sem essa
exigência.

O ensaio repetiu só esse cenário. O Engine foi `docker:27.5.1-dind`, id
`caae2f11-39f7-4a10-bc82-aa3ab4150188`, contêiner `percival-plan11-bind-dind`,
sem publicar `127.0.0.1:18790` nem `127.0.0.1:8765`. O gateway vivo
`e276d9fb79a4` permaneceu saudável. O perfil ficou em
`/var/tmp/percival-plan11-bind`. A imagem foi
`docker.io/pbeanlabs/percival:0.2.4-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`.
No Engine descartável o id da imagem foi
`sha256:58b2f178f6565e9299ff15f74ecbbc21fd2ea79e5ba7a051cf25aa5c98d80774`.
Nada foi publicado.

O registro já nomeava o digest. O contêiner da mesma imagem montava
`Work-divergente` em `/home/nanobot/Work` e usava `python` adormecido. A
retomada da etapa local reportou `verdict=concluded` e, em seguida,
`stage=health outcome=refused`. O diagnóstico nomeou a origem esperada
`/var/tmp/percival-plan11-bind/Work` e o destino `/home/nanobot/Work`. O lock
não mudou. A tentativa permaneceu, em `stage=health`. Os sentinelas dos dois
diretórios não mudaram. O contêiner continuou no diretório divergente. O
payload não rodou.

A suíte local da IaC
`python -m unittest tests.test_installation_record tests.test_lifecycle tests.test_health_gate`
terminou com 120 testes aprovados. O produto Percival não mudou e a suíte
dele não foi reexecutada. O fixture foi removido. O HOME do ensaio foi
conservado. O gateway vivo não foi alterado.
