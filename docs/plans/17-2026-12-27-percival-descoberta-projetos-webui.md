# Percival 17 — Descobrir projetos de ~/Work no seletor WebUI

**Data** 2026-12-27 · **Estado** Fases 1–3 aceitas no checkout; sem candidata compartilhada com o Plano 14 · **Alvo inicial** WebUI com gateway Percival, incluindo a instalação Docker Linux x86-64

Um subdiretório imediato elegível da raiz de projetos deve aparecer no seletor, mesmo quando foi
criado no host e ainda não tem sessão. A seleção inicia o chat no escopo escolhido e mantém o
agrupamento de sessões existente. Chats sem escolha continuam no workspace operacional, conforme o
Plano 11. A entrega reaproveita o bind `~/Work` → `/home/nanobot/Work` e a configuração instalada.
[Issue confirmada](../issues/2026-12-27-webui-diretorio-projetos-nao-e-padrao-e-subdiretorios-nao-viram-projetos.md)
· [Plano 11](closed/11-2026-12-13-percival-broker-token-install.md#decisões-e-limites) ·
[Ordem de execução](14-2026-12-27-percival-inicializacao-memoria-nativa.md#ordem-de-execução)

## Fase 1 — Descoberta no gateway

- [x] **1.1 · Expor a capacidade opcional.** Estender a API autenticada de workspaces, reutilizando
  `resolve_project_root()` e o contexto de configuração do gateway. Anunciar a descoberta
  como capacidade opcional no protocolo em uso. Escolher o contrato de
  listagem que permita consulta ao abrir o seletor sem carregar o inventário no bootstrap de
  todos os clientes. Manter a seleção manual e o escopo padrão quando a capacidade estiver
  ausente. Aplicar a autorização de seleção do gateway antes de consultar a raiz, inclusive
  quando a rota for chamada diretamente. Sessões sem essa autorização não recebem nomes,
  caminhos ou diagnósticos que exponham a raiz.
  [Contrato do cliente](../../nanobot/webui/client_contract.py) ·
  [Controlador](../../nanobot/webui/workspaces.py) ·
  [Raiz efetiva](../../nanobot/config/project_root.py)
- [x] **1.2 · Enumerar diretórios elegíveis.** Listar apenas os filhos imediatos reais da raiz,
  incluindo pastas criadas fora do Percival. Retornar os metadados mínimos para o seletor, com
  ordenação, resposta limitada e paginação ou sinal de truncamento. Excluir symlinks antes
  de resolver o caminho e distinguir raiz válida sem projetos, desativada, ausente e
  inacessível conforme o diagnóstico efetivo. Aplicar o limite no gateway. A listagem deve
  ler diretórios sem criar registro de projeto, escanear conteúdo ou sair da raiz.
- [x] **1.3 · Revalidar a escolha.** Reutilizar a autoridade que valida o escopo e o modo de acesso.
  Identificar a escolha oriunda da lista no fluxo de seleção e na aplicação ao chat. Nesses
  pontos o gateway revalida a raiz efetiva e confirma que o filho original continua elegível
  antes de normalizar o caminho. Se a raiz mudar ou a pasta for removida ou substituída por
  link, retornar um erro acionável, preservar o rascunho e impedir o envio para outro escopo.
  A seleção manual e as sessões já vinculadas seguem o contrato vigente. A descoberta concede
  leitura de nomes para a seleção autorizada. O acesso a arquivos e a execução continuam
  sujeitos à política da sessão.
  [Validação de escopos](../../nanobot/security/workspace_access.py) ·
  [Guia de segurança do workspace](../../.agent/security.md)

A capacidade opcional é `webui.workspaces.discovery.v1`, no protocolo 1, sem elevar o piso.
A listagem não entra no bootstrap: `GET /api/workspaces/projects?limit=&offset=` exige token e
a autorização de seleção antes de resolver a raiz; sem essa autorização a resposta é 403, sem
nomes, caminhos ou diagnóstico. O gateway usa `resolve_project_root()` sobre a configuração da
própria instância, inclusive o override do instalador. O payload traz `status`
(`ok`, `disabled`, `missing`, `invalid`, `inaccessible`), `root`, `projects` (`name`, `path`),
`total`, `offset`, `limit`, `truncated` e `next_offset`. O limite é aplicado no gateway
(padrão 50, máximo 200). A ordenação é por nome, sem diferenciar maiúsculas. Só entram filhos
imediatos reais; symlinks e arquivos ficam de fora antes de qualquer resolução, e a listagem
não cria sessão nem lê o conteúdo das pastas.

A escolha da lista viaja em `workspace_scope.discovery` (`root`, `name`). O gateway revalida a
raiz efetiva e o filho, com `lstat` no diretório aberto, antes de normalizar o caminho. Raiz
alterada, pasta removida ou substituída por link devolve 409 acionável; `project_path` que não
corresponde ao filho devolve 400. Uma conversa ainda não vinculada guarda a escolha e a
revalida na primeira mensagem, mesmo sem o escopo no envelope, para não enviar a outro escopo.
Seleção manual e sessão já vinculada seguem o contrato vigente.
[Descoberta](../../nanobot/webui/project_discovery.py) ·
[Rota](../../nanobot/webui/ws_http.py)

Verificação local em 2026-12-28: `ruff check .` limpo; `basedpyright` sem erros nos arquivos
alterados; testes novos e os de workspaces, contrato, raiz de projeto e rotas HTTP de
workspaces passaram. A suíte completa (`pytest -q`) teve 8981 aprovados e 12 falhas já
reproduzidas em `main` ou por ambiente desta sessão (`nh3` ausente, `web/dist` sem permissão
de escrita, stub de ferramenta sem `has`, e asserções de `revision` no canal WebSocket).
Fases 2 e 3 permanecem abertas.

## Fase 2 — Seletor do compositor

- [x] **2.1 · Buscar ao abrir e exibir o estado.** Reusar o seletor existente. Mostrar os diretórios
  em **Projetos**, distinguindo o estado vazio, indisponível ou truncado. Atualizar ao
  reabrir e descartar resultados de consultas anteriores ao trocar de host, encerrar a sessão
  ou abrir uma consulta mais recente. A seleção deve dar feedback imediato e suportar os
  controles atuais de teclado.
- [x] **2.2 · Preservar os caminhos existentes.** Manter **Default workspace**, o campo manual e o
  picker nativo quando autorizado. Explicar no campo manual que o caminho e `~` são resolvidos
  no gateway. Documentar o mapeamento Docker de `~/Work`. A primeira mensagem persiste
  `workspace_scope.project_path` pelo fluxo atual e o sidebar agrupa a sessão pelo mesmo valor.
  Preservar sessões já vinculadas a outros caminhos e a criação por `create_project`.
  [Compositor](../../webui/src/components/thread/WorkspaceControls.tsx) ·
  [Índice de sessões](../../nanobot/webui/session_list_index.py) ·
  [Uso de workspace](../use/webui.md#workspace-and-access)

O seletor existente busca `GET /api/workspaces/projects` só ao abrir, e de novo a cada reabertura.
Sem `webui.workspaces.discovery.v1` a lista não aparece. A seção **Projetos** distingue raiz vazia,
indisponível e lista truncada. Uma consulta mais recente, uma troca de `gatewayId` ou o fim da
sessão descarta o resultado anterior antes de mostrar nomes. A escolha da lista fecha o seletor na
hora, atualiza o rótulo e envia `project_path` com `discovery`. O campo manual explica que o
caminho e `~` são resolvidos no gateway e não carrega o marcador. **Default workspace** e o picker
nativo, quando autorizado, permanecem. O sidebar continua agrupando por `project_path`. Sessões já
vinculadas e `create_project` não mudam.
[Lista](../../webui/src/components/thread/ProjectDiscoverySection.tsx) ·
[Contrato do cliente](../../webui/src/lib/project-discovery.ts)

O guia de uso registra o mapeamento Docker: `~/Work` no host é `/home/nanobot/Work` no gateway.

## Fase 3 — Aceite e evidência

- [x] **3.1 · Testar a autoridade do gateway.** Exercitar raiz válida, ausente e inacessível, lista
  vazia ou truncada, raiz desativada, chamada direta sem autorização de seleção e escolha
  obsoleta, inclusive entre a seleção e a primeira mensagem. Conferir a exclusão de arquivos
  comuns e symlinks, contenção e preservação do modo de acesso. Testar clientes e hosts com e
  sem a capacidade nova no intervalo suportado do protocolo.
  [Testes de workspaces](../../tests/utils/test_webui_workspaces.py) ·
  [Guia de compatibilidade WebUI](../../.agent/review-guide.md)
- [x] **3.2 · Exercitar o fluxo instalado.** Criar `~/Work/exemplo` no host descartável, abrir o
  seletor e escolher a pasta sem sessão anterior. Enviar a primeira mensagem, verificar o escopo
  efetivo dentro do bind e conferir o agrupamento após recarregar. Remover uma pasta entre
  listagem e seleção e verificar o erro com rascunho preservado. Testar também chat sem projeto,
  caminho manual, troca de host durante a listagem e remoção entre a seleção e o envio. Em
  candidata compartilhada com o Plano 14, usar a mesma sessão de projeto para verificar a
  resolução KG do turno, mantendo a prova do p-brain no workspace operacional.
  [Testes do compositor](../../webui/src/tests/thread-composer.test.tsx)
- [x] **3.3 · Registrar o aceite.** Atualizar o guia WebUI e o README com o comportamento validado.
  Rodar os checks do gateway e da WebUI afetados. Referenciar a evidência do bind do Plano 11
  quando a receita e o contrato de montagem permanecerem aplicáveis. Se a candidata de
  distribuição for compartilhada, usar o mesmo registro de SHA, digest e ensaio do
  [Plano 14](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-3--aceite-e-evidência).

Aceite em 2026-12-28, sobre `8563bc77` mais os testes deste registro. Não houve
candidata compartilhada com o Plano 14: a ficha de distribuição e o ensaio de
instalação desse plano continuam abertos, então a resolução KG e a prova do
p-brain não foram repetidas aqui.

**3.1.** `ruff check` limpo nos arquivos alterados. Pytest direcionado: 34
aprovados (`test_project_discovery.py`, contrato do cliente e as rotas de
workspaces/bootstrap). A raiz válida, vazia, ausente, inválida, inacessível e
desativada foi exercitada; a lista exclui arquivo e symlink; nome com `..`,
barra ou NUL é recusado com 400 antes de sair da raiz; escolha obsoleta entre
a listagem e a seleção, e entre a seleção e a primeira mensagem, devolve 409 e
não cria sessão. Chamada direta sem token é 401; sem autorização de seleção é
403, sem nomes nem diagnóstico. O bootstrap anuncia
`webui.workspaces.discovery.v1` no protocolo 1 e não traz o inventário. Um host
só com `webui.core.v1` continua compatível e o seletor mantém o campo manual.

**3.2.** Engine 29.10.1. Container descartável
`percival-plan17-phase3`, removido ao final, usando a imagem publicada
`pbeanlabs/percival:0.2.5-3b15a6f` só como runtime Python. O código executado
foi este checkout, por `PYTHONPATH=/src`, com `PERCIVAL_PROJECT_ROOT=/home/nanobot/Work`
e o diretório descartável montado nesse destino. O `~/Work` do operador e o
gateway `percival-nanobot-gateway-1` não foram alterados. A receita do
instalador não foi reexecutada; o contrato de montagem continua o do
[Plano 11](closed/11-2026-12-13-percival-broker-token-install.md).

No processo dentro do bind, `exemplo` apareceu como `/home/nanobot/Work/exemplo`.
Arquivo e symlink ficaram de fora. A primeira mensagem, pelo comando WebSocket
que o seletor usa, foi aceita; uma segunda leitura de `/api/sessions` agrupou
a sessão nesse caminho, em modo restrito, e o arquivo da sessão no container
guardou o mesmo caminho. `~/Work/manual` resolveu para
`/home/nanobot/Work/manual`. Chat sem projeto ficou no workspace operacional.
Remover a pasta entre a listagem e a seleção, e entre a seleção e o envio,
devolveu `workspace_scope_rejected` e não gravou a mensagem. Outro host, com
outra raiz, listou só o próprio filho. A troca de host durante a listagem e a
preservação do rascunho no compositor foram conferidas nos testes da WebUI
(`workspace-project-picker`, `project-discovery` e o teste de envio rejeitado
do compositor): 12 testes do seletor aprovados. Não houve clique de browser
contra esse container.

**3.3.** O guia de uso e o README descrevem a lista, o caminho do bind e a
recusa com rascunho preservado. Não há digest novo de registry.
