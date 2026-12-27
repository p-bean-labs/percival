# Seletor da WebUI não descobre os projetos de `~/Work`

| Campo | Valor |
| --- | --- |
| Data | 2026-12-27 (UTC) |
| Reportado por | Agente Percival, a pedido do operador |
| Status | Aberto · ausência de descoberta confirmada |
| Impacto | Médio · o operador precisa conhecer o caminho que o gateway enxerga para escolher um projeto existente |
| Componentes | Compositor e API de workspaces do Percival, bind de projetos no instalador |
| Base | Instalador `v0.2.5`, IaC `213c6c7da4609bedd1eb71d1a7d95b6866e0d72d`, produto `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` (`percival-ai` 0.2.3) |
| Plano de execução | [Percival 17](../plans/17-2026-12-27-percival-descoberta-projetos-webui.md) |

## Diagnóstico

`~/Work` já é a raiz padrão **dos projetos na distribuição Docker**. O instalador monta o diretório do perfil do operador em `/home/nanobot/Work` e define `PERCIVAL_PROJECT_ROOT` no ambiente do gateway. O comando do agente `create_project` usa essa raiz para criar uma subpasta e vincular a sessão. O [Plano 11](../plans/closed/11-2026-12-13-percival-broker-token-install.md#decisões-e-limites) também define o workspace operacional, normalmente `~/.percival/workspace`, para chats sem projeto e para a inicialização do agente e da memória. A expectativa registrada pelo operador é descobrir, por padrão, cada subdiretório de `~/Work` como projeto selecionável. [Configuração da raiz](../../nanobot/config/schema.py) · [Ferramenta de criação](../../nanobot/agent/tools/create_project.py) · [README da distribuição](../../README.md#install)

A rota autenticada `GET /api/workspaces` devolve o escopo padrão e as permissões de seleção. Seu controlador recebe o workspace operacional. A API carece da raiz efetiva e de uma listagem de diretórios, e o compositor oferece **Default workspace**, **Paste path** e, quando disponível, o seletor nativo. O sidebar agrupa os chats pelo caminho salvo em `workspace_scope.project_path`. Um diretório já usado numa sessão pode aparecer no sidebar sem aparecer no seletor. [Controlador de workspaces](../../nanobot/webui/workspaces.py) · [Rotas HTTP](../../nanobot/webui/ws_http.py) · [Seletor do compositor](../../webui/src/components/thread/WorkspaceControls.tsx) · [Índice de sessões](../../nanobot/webui/session_list_index.py)

**Use Path** resolve o caminho no sistema de arquivos do gateway. Na instalação observada, o host usa `/home/bill-bot/Work` e o gateway enxerga `/home/nanobot/Work`. A validação expande `~` no gateway e pede um diretório existente. O picker nativo depende de sessão gráfica e ferramenta de seleção no Linux, além dos controles da WebUI. O Docker sem sessão gráfica oferece apenas a entrada manual. [Validação do escopo](../../nanobot/security/workspace_access.py) · [Picker nativo](../../nanobot/webui/native_folder_picker.py)

## Evidência e reprodução

- **Instalação reportada.** O bind de `Work` estava presente e a raiz efetiva apontava para `/home/nanobot/Work`. Em **Select project**, apenas **Default workspace** e **Paste path** apareciam, embora a raiz já contivesse um subdiretório. A validação aceitou `/home/nanobot/Work/issues` e `~/Work/issues` e recusou `/home/bill-bot/Work/issues` com `project_path must be an existing directory`.
- **Reprodução isolada na imagem publicada.** Com uma raiz efetiva acessível contendo `exemplo/`, `resolve_project_root()` retornou a raiz configurada. Uma chamada autenticada a `GET /api/workspaces` no gateway de teste recebeu HTTP 200 com `schema_version`, `default_access_mode`, `default_scope` e `controls`. A raiz e `exemplo/` ficaram ausentes do payload. `default_scope.project_path` apontou para o workspace operacional. A origem da UI foi localizada no checkout. O Dockerfile compila `webui/` e copia a saída para `nanobot/web/dist`. [Resolução da raiz](../../nanobot/config/project_root.py) · [Dockerfile](../../Dockerfile) · [Testes do seletor](../../webui/src/tests/thread-composer.test.tsx)

## Correção recomendada

1. **Gateway.** Usar `resolve_project_root()` para expor a raiz efetiva e descobrir seus subdiretórios imediatos elegíveis, com uma lista ordenada, resposta limitada e paginação ou indicação de truncamento. Aceitar pastas criadas pelo operador ou por outras ferramentas, sem marcador Git, registro próprio ou sessão prévia. Restringir a descoberta às sessões já autorizadas a escolher projeto, devolver somente metadados de diretórios e excluir symlinks. Revalidar o diretório e seu escopo na seleção, inclusive se tiver sido removido ou substituído desde a listagem.
2. **Compositor.** Mostrar os diretórios sob **Projetos**, atualizar a listagem ao abrir o seletor e oferecer um estado de lista vazia ou raiz indisponível. Preservar **Default workspace** para chats sem projeto e **Paste path** para projetos que já vivem em outros locais. Identificar a entrada manual como caminho no gateway e explicar que `~` é o diretório inicial do gateway. Na distribuição Docker, documentar o mapeamento `~/Work` no host → `/home/nanobot/Work` no gateway. A seleção da lista elimina a necessidade de traduzir caminhos do host automaticamente.
3. **Compatibilidade.** Tratar a descoberta como capacidade opcional do protocolo WebUI. Consumir apenas dados do host selecionado e usar a seleção atual quando o host não anuncia a capacidade. A possibilidade de criar pastas pela WebUI pode ser decidida em outra etapa. A criação via agente já reaproveita a validação do nome e a criação atômica do diretório. [Contrato WebUI](../../.agent/review-guide.md) · [Criação de projetos](../../nanobot/agent/projects.py)

## Critérios de aceitação

- [ ] Criar um subdiretório em `~/Work` no host e reabrir o seletor torna a pasta selecionável sem reiniciar o gateway ou iniciar uma sessão nela. Uma remoção aparece na próxima consulta, e uma seleção obsoleta recebe um erro acionável.
- [ ] Selecionar um item inicia um chat no escopo autorizado e a primeira mensagem persiste `workspace_scope.project_path`. A sessão aparece no agrupamento esperado do sidebar. Chats sem seleção continuam no workspace operacional.
- [ ] A seleção mantém as permissões vigentes para cada modo de acesso. Um cliente sem permissão de seleção não recebe o inventário. Symlinks para fora da raiz não aparecem, e a troca de host invalida a listagem do host anterior.
- [ ] Sem raiz configurada ou com host anterior, a WebUI preserva os controles compatíveis. Na distribuição Docker, a entrada de um caminho do host recebe orientação para escolher o projeto na lista ou informar o caminho do gateway.
