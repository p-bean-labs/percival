a # Percival 14 — Inicializar e diagnosticar a memória nativa

**Data** 2026-12-27 · **Estado** Fases 1 e 2 concluídas localmente · **Alvo inicial** instalação Docker Linux x86-64

A distribuição 0.2.5 inicia o gateway em modo nativo com CM e AK ausentes. As rotas de saúde do
p-brain retornam 503, enquanto algumas ferramentas informam zeros. A primeira escrita CM também pode
criar um bundle incompleto. O trabalho corrige a semântica no produto, integra a inicialização ao
fluxo de instalação escolhido e protege bundles anteriores.
[Issue confirmada](../issues/2026-12-27-instalador-bundles-kg-nao-inicializados.md)

## Ordem de execução

A baseline comum é a distribuição `v0.2.5`, que combina a IaC `213c6c7` com a
imagem do produto `3b15a6f` (`percival-ai` 0.2.3), reaproveitada da distribuição
anterior. As issues registram as reproduções nessa combinação. Confirmar o
comportamento no checkout antes de alterar o produto.
[Identidade dos artefatos da baseline](../../README.md#install)

| Ordem | Plano                                                                                              | Dependência                                                                                                                                                     |
| ----- | -------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1     | 14 · Memória nativa                                                                                | Primeiro, distinguir ausência de vazio e definir o contrato de diagnóstico do instalador.                                                                       |
| 2     | [15 · Broker MCP Docker](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md)                  | Independente no produto. Na IaC, manter a checagem do token antes da inicialização do estado e usar o mesmo resumo quando a candidata incluir as duas entregas. |
| 3     | [16 · Dependências e consolidação de skills](16-2026-12-27-percival-dependencias-skills-docker.md) | CLIs e catálogo independentes. Os guias CM/AK descrevem o contrato KG presente na candidata.                                                                    |
| 4     | [17 · Projetos de ~/Work na WebUI](17-2026-12-27-percival-descoberta-projetos-webui.md)            | Independente. Usa o contrato do bind já entregue pelo Plano 11.                                                                                                 |

A ordem prioriza alterações que afetam estado persistente e o primeiro uso da instalação. As etapas
independentes podem avançar enquanto decisões ou integrações estiverem pendentes. Se houver uma
candidata compartilhada, usar o mesmo registro de evidência e ensaio para a combinação exata,
com os cenários específicos de cada entrega. Candidatas independentes seguem o mesmo fluxo.
[Registro e ensaio da candidata](#fase-3--aceite-e-evidência)

## Decisão de produto

Bill aprovou o provisionamento automático de CM e AK em instalações novas do perfil padrão com
`kg.mode=native` e raízes padrão sob o workspace operacional. A etapa de KG exige os dois bundles
prontos antes da ativação. Se um falhar, identificar o bundle e manter a tentativa retomável.
O grafo pode permanecer pendente.

Na adoção, na atualização, em instalações existentes e em raízes personalizadas, o instalador
diagnostica KG em modo somente leitura. A única retomada elegível para provisionamento automático
é a da mesma tentativa de instalação nova, conforme 2.2. Em modo `mcp`, reportar a memória nativa
como desativada. Em `both`, o instalador observa o estado sem iniciar escritores KG nem alterar
os bundles. O provisionamento padrão cobre o workspace operacional. Cada projeto selecionado
segue sua própria resolução de raízes. [Guia de migração KG](../kg-migration.md)

## Fase 1 — Contrato de prontidão no Percival

- [x] **1.1 · Unificar a interpretação do bundle.** Resolver a raiz e aplicar a política de acesso
  antes da inspeção. Preservar a precedência ambiente → configuração → workspace e a diferença
  entre o workspace padrão da ponte e o escopo de cada turno do agente. Distinguir ausente,
  inacessível, incompleto e pronto. Um bundle pronto pode estar vazio ou ter grafo pendente.
  Inventariar bundles legados suportados e documentar quais layouts podem ser usados sem
  conversão. Verificar o layout e a capacidade necessária para cada operação. Avaliar a ausência
  de diretórios auxiliares à luz do contrato legado e dos dados existentes.
- [x] **1.2 · Aplicar a prontidão nas interfaces.** Usar a mesma regra nas ferramentas CM/AK, na
  ponte HTTP e no diagnóstico CLI, respeitando a semântica de leitura e escrita de cada
  operação. Preservar sucesso com zero notas no bundle pronto e o código HTTP
  `bundle_uninitialized` para o ausente. Inspecionar os caminhos nativos de escrita que hoje
  inicializam armazenamento incidentalmente e recusar a operação antes do primeiro efeito em uma
  raiz ausente ou incompleta. Preservar CAS, locks e histórico dos bundles válidos. Tratar a
  prontidão do grafo como resultado próprio. Fornecer um resultado estruturado ao instalador
  pelo CLI com modo efetivo, estado por bundle e grafo. Preservar a interface de `doctor` para
  os consumidores existentes. Distinguir um diagnóstico válido de um erro ao executar o CLI ou
  interpretar o resultado.
- [x] **1.3 · Preservar e orientar recuperação.** Distinguir bundles parciais de dados válidos já
  gravados, inclusive quando uma primeira nota criou `.git/` e `notes/`. Orientar inspeção,
  backup e reconciliação explícita. A rotina de inicialização deve publicar um layout válido ou
  deixar um estado identificável e recuperável. Reutilizar `bundle init` e as proteções atuais.
  Revalidar as condições de inicialização sob a proteção de concorrência antes de gravar o layout.
  Testar concorrência, falha intermediária e reexecução, preservando conteúdo existente.

[Resolução de raízes](../../nanobot/agent/kg/roots.py) · [CLI KG](../../nanobot/cli/kg.py) ·
[Manutenção](../../nanobot/agent/kg/maintenance.py) · [Ponte HTTP](../../nanobot/webui/kg_http.py)

### Verificação local da Fase 1

- O checkout de base `6b8264c2` reproduziu as contagens zeradas nas duas raízes
  ausentes e a primeira escrita CM com Git e notas sem `diary/` e `assets/`.
- `nanobot kg --config <config> readiness --json` fornece o resultado de diagnóstico
  para a integração da Fase 2. O guia registra a forma do resultado, os layouts
  aceitos e o procedimento para uma inicialização interrompida.
  [Contrato e recuperação](../kg-migration.md#prontidão-de-cm-e-ak)
- `pytest tests/kg tests/cli/test_commands.py` passou com 300 testes e dois skips
  opcionais de paridade com o core upstream e de browser com a SPA externa. A
  verificação incluiu os `healthz` autenticados, a ingestão pela ferramenta AK,
  CAS, histórico, escopo do turno e concorrência e falha durante `bundle init`.
  `ruff check .` e `basedpyright nanobot` passaram. O smoke do wheel construído
  a partir do sdist verificou a transição de ambos os bundles de `absent` para
  `ready`, grafo `missing` e `doctor` com saída 0.
- A suíte ampla teve 9.385 testes aprovados, 50 skips e sete falhas reproduzidas
  em `6b8264c2`, seis no canal WebSocket e uma no contexto do agente. Os gates
  locais acima cobrem a implementação da Fase 1. A candidata de distribuição
  segue o ensaio da Fase 3.

## Fase 2 — Instalação e p-brain

- [x] **2.1 · Consumir o diagnóstico na IaC.** Em `positronic-bean-IaC`, integrar à etapa protegida
  de `scripts/installation_record.py` após o preparo do workspace e antes da ativação.
  Preservar a checagem do token antes de preparar o workspace. Executar o diagnóstico com a
  imagem pinada, ambiente, configuração, binds pertinentes e UID/GID efetivos da candidata.
  Montar os binds somente para leitura e evitar o entrypoint que exige estado gravável.
  Consumir o resultado estruturado do produto e informar cada bundle no resumo. Ausência,
  indisponibilidade ou erro de diagnóstico são informativos nos fluxos de somente leitura para
  KG. O gate de saúde do core e a recuperação conservam seus contratos.
- [x] **2.2 · Provisionar CM e AK no perfil padrão.** Executar somente em instalação nova com
  `kg.mode=native` e as duas raízes padrão sem overrides e contidas no bind de estado após
  resolução. Registrar a elegibilidade antes de criar a configuração, pois
  `config.json` já existe na próxima execução. Na retomada, exigir que o registro comprove a
  mesma instalação nova e revalidar as condições atuais. Inicializar cada raiz ausente com a
  rotina do produto e preservar a já pronta. Uma raiz parcial exige reconciliação explícita.
  Conferir a prontidão das duas raízes antes de ativar. O grafo pode ficar pendente.
- [x] **2.3 · Ajustar a documentação e a interface p-brain.** Explicar `kg bundle path`,
  `kg bundle init` e `kg doctor` usando o ambiente, a configuração e o usuário do gateway. No
  p-brain, apresentar memória desativada, bundle ausente, incompleto, inacessível ou pronto,
  com a condição do grafo e a orientação aplicável.
  Alterar a SPA no repositório indicado pelo manifesto de origem e incorporar assets com hashes
  e revisão verificados. Atualizar o README, o guia de KG e as instruções da distribuição.
  [Origem da SPA](../../nanobot/web/kg-interface/SOURCE.json) ·
  [Atualização do snapshot](../kg-snapshot-workflow.md#spa) ·
  [Instalação Percival](../../README.md#install)

### Verificação local da Fase 2

- A IaC `57700a41e0445064bf731885dcd5226f52142ee3` registra a origem da
  instalação e a elegibilidade na tentativa antes de criar a configuração. Os
  testes simulados cobrem a ordem do token, inicialização, falha e retomada,
  bundle parcial, modos somente leitura e falha de diagnóstico. A suíte afetada
  teve 135 testes aprovados e 11 skips; 14 testes específicos passaram após o
  último ajuste. Os dois scripts de instalação foram regenerados e conferidos.
- A SPA `1583afea2f767247a36592c7e887eb56386fc8e2` passou 260 testes, lint e
  build. O snapshot tem revisão limpa e nove hashes; o wheel criado a partir do
  sdist foi conferido. O checkout local da fonte está em `.worktrees/plan14-spa`.
- O ensaio de distribuição com imagem e Engine reais, saúde autenticada e dados
  sintéticos permanece na Fase 3; os testes locais não o substituem.

## Fase 3 — Aceite e evidência

- [x] **3.1 · Testar o produto — gates locais executados.** Os gates KG afetados
  passaram no SHA candidato. Os testes exercitam CM/AK ausentes, vazios e parciais,
  healthz autenticado, doctor/readiness e grafo pendente. Os nove hashes dos assets
  incorporados conferem.
- [x] **3.1 · Cobertura de bundles e healthz na imagem.** Exercitados bundles
  com dados anteriores, raízes personalizadas, acesso recusado e resolução
  no projeto selecionado com e sem raiz explícita. Os dois healthz
  autenticados retornaram HTTP 200 na imagem candidata. Resultados abaixo.
  [Testes HTTP](../../tests/kg/test_gateway_f6.py) ·
  [Testes do CLI](../../tests/kg/test_cli_kg.py)
- [x] **3.1 · Diagnosticar o 401 e concluir o aceite HTTP.** Subir o gateway
  candidato com um volume sintético novo e provisionar a credencial pela CLI.
  Conferir o volume, o diretório de estado e a configuração efetiva usados
  pela CLI e pelo gateway, sem registrar segredos. Se a CLI validar a
  credencial e `/auth/login` continuar retornando 401, isolar a causa e
  corrigir o fixture ou a integração de autenticação conforme o diagnóstico.
  Registrar o diagnóstico e o resultado no candidato verificado. O aceite
  exige login bem-sucedido, HTTP 200 nos `healthz` autenticados de CM e AK,
  escrita sintética por WebSocket autenticado e leitura por HTTP, conforme
  o [contrato da interface KG](../kg-migration.md).
- [ ] **3.2 · Ensaiar instalação e retomada.** Em ambiente descartável, usando a combinação
  candidata, verificar a instalação nova do perfil padrão, a atualização com dados
  anteriores, adoção, modos `mcp` e `both`, raízes personalizadas e falha de diagnóstico.
  No perfil com provisionamento, interromper entre CM e AK e retomar a mesma instalação.
  Exercitar também a recusa de uma raiz parcial. Na ativação bem-sucedida, conferir prontidão
  dos dois bundles antes de ativar, obter HTTP 200 em ambos os `healthz` autenticados e executar
  uma leitura e uma escrita com dados sintéticos. Conferir preservação de configuração,
  caminhos, notas e Git nas variantes de atualização.
  Rodar o instalador e a ativação Compose completos. O ensaio pode avançar em
  paralelo ao diagnóstico do 401 até os pontos que exigem autenticação.
  Usar estados sintéticos separados para atualização, adoção e retomada, e
  registrar o estado antes e depois de cada cenário. Na adoção, comprovar
  que os bundles existentes foram preservados. Na retomada, comprovar que
  AK foi inicializado sem reinicializar o CM já pronto.
- [x] **3.3 · Registrar evidência local.** SHAs, revisão SPA, image ID, plataforma,
  Engine e resultados locais estão registrados abaixo. O plano 14 contém o vínculo
  desta evidência para a entrega.
- [ ] **3.3 · Ficha canônica da candidata de distribuição.** Usar as issues como referência
  da baseline. Na candidata de distribuição, usar a ficha canônica da IaC indicada na tarefa recorrente do instalador. Identificar SHAs do produto e da IaC, revisão da SPA quando aplicável, digest e plataforma da
  imagem, hash do bundle, Engine/Compose, testes e resultados por mudança. Vincular a ficha
  nos planos cobertos. Reusar evidência conforme o contrato e a combinação testados. O ensaio
  local usa dados sintéticos. B6/B7, publicação e operações em VPS seguem decisões próprias de Bill.
  [Ficha da candidata na IaC](../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#candidata-do-plano-14--2026-12-27) ·
  [Fluxo e ficha da distribuição](recurring-tasks/ATUALIZAR_INSTALADOR_PERCIVAL.md#contrato-da-distribuição) ·
  [Reuso de evidência](../../.agent/workflow.md) ·
  [Stage-2 §8.1](closed/01-2026-10-27-stage-2-remediation-plan.md#81-regras-de-execução-e-fronteiras)
  · [Governança de release](../percival-governance.md#b13-release-authority)
- [ ] **3.3 · Verificar a imagem publicada quando houver autorização de release.**
  Para o ensaio local, registrar SHA, plataforma e image ID. Após publicação
  autorizada, registrar na ficha canônica o digest do manifesto no registry,
  fazer um pull anônimo em ambiente limpo pelo digest e executar o smoke na
  plataforma candidata. Vincular o resultado ao mesmo digest. O aceite local
  pode ser registrado antes dessa verificação de distribuição. A ficha já
  reúne a evidência local. A revisão candidata aguarda autorização B13,
  publicação e homologação pelo digest de registry.

### Evidência da Fase 3 — 2026-12-27

- Produto `d570fc9f1b89382f57cea3150678a57cba09a855`, IaC
  `57700a41e0445064bf731885dcd5226f52142ee3` e SPA
  `1583afea2f767247a36592c7e887eb56386fc8e2`. Nove hashes dos assets
  conferidos. `pytest -q tests/kg` passou (134, dois skips); os testes
  específicos `test_gateway_f6.py` e `test_cli_kg.py` passaram (15). Ruff passou.
- A execução combinada de KG e CLI teve 296 testes aprovados, dois skips e
  quatro falhas: uma envolvendo repositório Git ancestral de `/tmp`, duas
  por permissão negada ao reconstruir assets WebUI e uma interrompida durante
  essa reconstrução. Não são evidência de aprovação da suíte combinada.
- A imagem local `percival-plan14-phase3:local` foi construída de
  `d570fc9f1b89382f57cea3150678a57cba09a855` como `linux/amd64`; image ID
  `sha256:97f88704e93be1ccfd437db3179ff68f4d4ab3d3a3f430f6fc383d186c033c2d`.
  Labels de versão `0.2.3` e revisão conferem. No DinD descartável 27.5.1,
  `onboard` criou o estado sintético. `readiness --json` observou CM/AK
  ausentes; `bundle init` inicializou ambos; readiness final reportou ambos
  `ready` e grafo `missing`. Os endpoints HTTP autenticados têm cobertura
  nos 15 testes citados.
- A ativação Compose completa, health check autenticado no container, escrita
  e leitura sintéticas pela interface HTTP, atualização, adoção e retomada
  entre CM e AK não foram ensaiadas. Esses cenários da 3.2 e a ficha canônica
  da 3.3 seguem pendentes. Não há digest de registry porque a imagem não foi
  publicada. Host Docker 29.10.1 e Compose 5.8.1; Engine do ensaio 27.5.1.
- Continuação local: o gateway candidato iniciou no DinD e `/health` retornou
  HTTP 200 (`ready=true`, websocket `running`). A tentativa de login HTTP
  sintético em `/auth/login` respondeu 401 `invalid password`, embora a
  credencial verifique como válida pela CLI no mesmo volume. Após reiniciar
  o gateway, o 401 persistiu. Assim, healthz CM/AK autenticados e operações
  HTTP no gateway candidato seguem sem resultado; os testes de fixture
  `test_gateway_f6.py` e `test_cli_kg.py` passaram (15). Ciclo de vida IaC e
  digest de registry seguem pendentes.

### Complemento da evidência de 3.1

- A repetição de `pytest -q tests/kg tests/cli` no snapshot gravável da
  candidata, com diretório temporário em `/dev/shm` fora da árvore de
  `/tmp/.git`, terminou com 784 aprovados e quatro skips.
- A partir do snapshot de `d570fc9f`, passaram 21 testes direcionados,
  incluindo dois cenários descartáveis de resolução para CM e AK. Os testes
  da CLI leram a nota de CM anterior e migraram notas de AK com histórico
  Git. Para cada bundle, a resolução usou o projeto selecionado sem raiz
  explícita, respeitou a raiz explícita interna e recusou a raiz externa
  sem criá-la.
- No gateway sintético do DinD, a imagem `linux/amd64` carregada do arquivo
  local tem ID de configuração
  `sha256:3bcbd3289dc8ae815bf2a8836605984cd1b4ec5a6d46e500eab9e17e8439867c`.
  O arquivo vincula essa configuração ao índice OCI local
  `sha256:97f88704e93be1ccfd437db3179ff68f4d4ab3d3a3f430f6fc383d186c033c2d`,
  referido acima como image ID. Após recuperar a credencial descartável no
  mesmo volume, healthz sem autenticação retornou 401, login e bootstrap
  retornaram 200, e os healthz autenticados de CM e AK retornaram 200
  com `bundle=ready` e `graph=missing`. O resultado supera o bloqueio
  observado no primeiro ensaio para esses endpoints.

### Aceite da interface KG em volume novo

- A mesma imagem candidata rodou no DinD com rede externa desabilitada e
  volume novo `p14-http31-state`, montado em `/home/nanobot/.percival`.
  Após `onboard`, gateway e CLI usaram
  `/home/nanobot/.percival/config.json`, com workspace sob o mesmo volume.
  `auth status` reportou o verificador ausente antes do provisionamento.
- O login retornou 401 antes do provisionamento. O comando interativo
  `nanobot auth init --config` foi concluído via PTY sem registrar a senha
  sintética. A verificação local confirmou a senha recém-provisionada no
  mesmo volume. Com uma senha diferente, o login retornou 401. Com a senha
  provisionada pela CLI, retornou 200 sem reiniciar o gateway. O 401
  anterior com senha validada pela CLI não se reproduziu nesse ensaio.
  A causa histórica permanece indeterminada e nenhuma alteração de código
  foi necessária para o aceite.
- Após login e bootstrap, os dois `healthz` autenticados retornaram 200
  com `bundle=ready`. A ação autenticada `kg.memory.notes.body` alterou
  uma nota sintética de CM por WebSocket. O GET autenticado retornou 200
  com o novo conteúdo e o mesmo hash retornado pela mutação. A API HTTP
  do KG atende leituras. As mutações usam WebSocket.

### Ensaio parcial de 3.2

- Combinação local: produto `d570fc9f`, IaC `57700a41e`, imagem candidata
  `linux/amd64` com ID de configuração já registrado acima. O Docker
  Compose 5.8.1 validou a receita renderizada para gateway e CLI. O
  pré-requisito do instalador recusou o Engine descartável 27.5.1 antes da
  ativação: para o core, a IaC exige Engine Linux 28.0.0 ou superior.
- Os testes da IaC para o registro de instalação, KG e receita Compose
  somaram 102 aprovações e três skips. O ensaio com Docker chamou
  `prepare_kg` da mesma revisão sobre a CLI da imagem candidata, com
  binds descartáveis separados. Ele verifica a etapa de KG, sem passar
  pelo bootstrap nem pelo registro de instalação.

| Cenário da etapa de KG | Antes → depois |
| --- | --- |
| Instalação nova padrão | CM e AK ausentes → ambos prontos, com diagnóstico final após o provisionamento. |
| Atualização e adoção | Em fixtures separados, ambos os bundles prontos antes e depois. Configuração, caminhos, hashes das notas e commits Git de CM e AK preservados. Nenhum comando de provisionamento. |
| Modos `mcp` e `both` | Em `mcp`, ambos desabilitados. Em `both`, ambos ausentes. Os estados permaneceram iguais após o diagnóstico, sem provisionamento. |
| Raiz personalizada | O diagnóstico resolveu a raiz explícita de CM dentro do workspace. Ambos os bundles continuaram ausentes e a configuração foi preservada. |
| Retomada entre CM e AK | A interrupção foi injetada antes do comando de AK, após CM ficar pronto. Na segunda passagem pelo mesmo estado sintético, só AK foi inicializado. CM manteve caminho e identidade no filesystem, e ambos ficaram prontos. |
| Raiz parcial | CM ausente e AK incompleto antes e depois. A etapa recusou o estado antes de iniciar qualquer bundle. |
| Diagnóstico inválido | Com `kg.mode` inválido, a etapa recusou o caminho elegível para provisionamento. No caminho inelegível, registrou o erro e retornou sem provisionar. A configuração e o estado dos bundles permaneceram iguais. |

- Em Linux descartável com Engine 29.10.1 e Compose 5.8.1, a etapa
  protegida do instalador após aquisição ativou o Compose no perfil padrão.
  CM e AK ficaram prontos antes da ativação. O registro terminou em
  `activated` e o `deployment.lock` registrou o digest OCI local.
  Após ativar, login e ambos os healthz autenticados retornaram 200.
  A mutação por WebSocket e o GET HTTP confirmaram o conteúdo e o hash.
- O percurso completo pelo bootstrap público depende da imagem no registry
  e do bundle atestado. Atualização, adoção e retomada têm evidência da
  etapa de KG acima. O ciclo completo dessas variantes segue pendente.
