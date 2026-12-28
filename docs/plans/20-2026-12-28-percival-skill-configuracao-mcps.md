# Percival 20 — Entregar configuração guiada dos MCPs incluídos

**Data** 2026-12-28 · **Estado** planejado · **Primeiro alvo** WebUI e gateway da instalação padrão

Incluir uma skill nativa que ajuda o cliente a configurar, testar, desativar e reativar Notes,
Khan Calendar, AgentMail e Deep Research. A skill vem na própria imagem e pode ser invocada na
primeira conversa. O template `AGENTS.md` ensina como pedir ajuda. O gateway informa o estado
observado de cada integração para que o cliente saiba o que falta antes de tentar usá-la.

O Plano 18 confirma os perfis dos quatro servidores e dá ao gestor o modelo de estado e as
operações. O Plano 19 os provisiona pelo instalador. Usar fixtures dos perfis conferidos na
fase 1 do Plano 18 e o contrato tipado do gestor para desenvolver a WebUI e a skill.
Entregar ambos na imagem de core usada pelo bundle do Plano 19. O aceite integrado usa
as imagens fixadas nesse bundle e a sessão de homologação correspondente. Reusar o empacotamento de skills do Plano 16 e as configurações autenticadas
do gestor. [Conferência inicial do Plano 18](18-2026-12-28-percival-runtime-mcps-incluidos.md#fase-1--verificar-a-execução-e-o-alinhamento-dos-planos-individuais)
· [Plano 19](19-2026-12-28-percival-instalador-mcps-incluidos.md) · [Plano 16](16-2026-12-27-percival-dependencias-skills-docker.md) ·
[Rotas MCP Docker](../../nanobot/webui/settings_routes.py:413)

## Fase 1 — Estado e configuração na WebUI

- [ ] **1.1 · Projetar o estado do gestor.** Publicar para a WebUI e para a skill a mesma
  projeção autenticada por ID estável, com nome, estado, requisitos pendentes, último teste e
  motivo acionável quando aplicável. A projeção representa a instalação real e deve distinguir
  **Aguardando configuração**, **Pronto**, **Desativado** e **Com problema**. Em instalações
  legadas sem o conjunto, apresentar a indisponibilidade com base na capacidade opcional
  anunciada pelo gateway. Usar o contrato da WebUI para negociar essa capacidade e preservar
  as operações existentes. Prontidão depende da verificação MCP aplicável e a projeção também
  informa quando ela está pendente.
- [ ] **1.2 · Oferecer configuração pelo gerenciador existente.** Acrescentar à área MCP a visão
  dos quatro apps, com a ação apropriada a cada estado. Permitir usar o vault/calendário novos
  ou selecionar uma raiz existente de forma explícita. Mostrar qual caixa ou configuração de
  inferência está pendente em termos redigidos. Vincular a autorização, a sessão e a revisão de
  configuração às ações de testar, salvar, ativar e desativar. Limitar a resposta e as mensagens
  de falha a informações que o operador possa usar com segurança.
- [ ] **1.3 · Entregar credenciais fora do chat.** Receber a chave do AgentMail e o identificador
  da caixa e a chave de inferência em configuração local autenticada e elevada. Expor o
  campo de segredo de busca apenas para perfis qualificados que exigirem essa configuração.
  Ligar o formulário à operação restrita da fase 3 do Plano 18. O gestor persiste referências e
  usa os binds somente leitura do perfil. O workspace, as tools do modelo, rotas de status,
  export, logs e transcripts ficam fora desse caminho de dados. Gravar a nova revisão de
  credenciais em arquivos privados e aplicar por CAS com uma nova montagem. Preservar a
  revisão anterior até validar a mudança e reverter se a ativação falhar. Verificar com
  valores sintéticos que respostas e auditoria omitem os segredos.
- [ ] **1.4 · Confirmar disponibilidade e desativação.** Só marcar **Pronto** após o teste de
  configuração e a chamada MCP aplicável. Para Notes e Khan, usar leitura de fixture. Para
  AgentMail, verificar o status da caixa de teste. Para Deep Research, reproduzir o caminho de
  inferência e busca do perfil entregue com dados de teste. Reusar os casos de serviço da
  fase 4 do Plano 18 para a verificação de prontidão. Ao desativar, atualizar a listagem e a disponibilidade
  de ferramentas na sessão já aberta. Preservar dados e referências de credenciais. Ao reativar,
  validar a configuração ainda aplicável antes de voltar a expor as ferramentas.
  [Gerenciador](../../nanobot/mcp_docker/service.py) · [Projeção das ferramentas](../../nanobot/agent/tools/mcp.py)

## Fase 2 — Skill nativa e template

- [ ] **2.1 · Empacotar a skill de configuração.** Incluir uma skill nativa com instruções
  suficientes na própria imagem. Cobrir pedidos comuns como “quais integrações estão prontas?”,
  “configure minha caixa de e-mail” e “desative o Deep Research”. Consultar o estado pelo
  gateway e encaminhar à ação autenticada correspondente. A skill orienta a ação e pode ler
  o status autorizado. O usuário confirma as mutações no gerenciador, sob a sessão com
  elevação. A skill nunca pede valores de credenciais na conversa. A skill precisa permanecer disponível quando um ou todos
  os MCPs estiverem pendentes ou desativados. Verificar carregamento na imagem de distribuição e
  invocação com e sem nome explícito. [Carregador de skills](../../nanobot/agent/skills.py) ·
  [Empacotamento](../../pyproject.toml:145) · [Skill operacional de referência](../../nanobot/skills/mcp-docker-operations/SKILL.md)
- [ ] **2.2 · Atualizar o template `AGENTS.md`.** Nomear os quatro servidores, explicar como
  acionar a skill e orientar o agente a informar uma pendência que afete o pedido. Manter as
  instruções de projeto existentes e o sincronizador que cria apenas arquivos ausentes.
  Usar o sinal do gateway no contexto da sessão para que o aviso também funcione quando o
  template padrão é omitido ou o projeto usa um `AGENTS.md` próprio. O estado corrente vem
  da projeção do gestor. [Template](../../nanobot/templates/AGENTS.md) ·
  [Contexto do agente](../../nanobot/agent/context.py:237) · [Sincronizador](../../nanobot/utils/helpers.py:967)
- [ ] **2.3 · Apresentar a próxima ação ao cliente.** Mostrar as pendências relevantes no
  primeiro acesso à WebUI e quando o cliente pede uma tarefa que depende da integração.
  Diferenciar a configuração que falta de um servidor desativado por escolha. Encaminhar
  para a ativação sob demanda, com autenticação, e evitar avisos repetidos em conversas sem
  relação com aquela integração. A configuração direta na WebUI deve funcionar para quem ainda
  não configurou o provedor do agente. [Guia da WebUI](../use/webui.md)

## Fase 3 — Aceite pelo fluxo real do cliente

- [ ] Em uma instalação nova do Plano 19, abrir a WebUI e comprovar a skill presente, Notes e
  Khan prontos, e os dois serviços externos identificados como pendentes. Configurar um desses
  apps pela WebUI antes de escolher um provedor para o agente. Depois de configurar um provedor
  de teste para o chat, configurar o outro app pela orientação da skill. Exercitar credencial
  inválida e provedor indisponível e verificar a possibilidade de corrigir e retomar. Confirmar
  no chat que o aviso muda quando a integração fica pronta.
- [ ] Pedir a desativação em uma sessão já aberta. Confirmar a ação autenticada, conferir que o
  gestor encerra o container, que as tools deixam de ser oferecidas e que os dados são
  preservados. Reiniciar a instância, reexecutar a mesma instalação e atualizar para outra
  composição. Conferir que a escolha se mantém nos três casos e que uma reativação explícita
  devolve o serviço após o teste de prontidão.
- [ ] Verificar que a experiência funciona com o template original, com `AGENTS.md` próprio e
  em um projeto selecionado. Exercitar chamada sem elevação, revisão obsoleta, sessão sem
  autorização para configurar, cliente anterior contra gateway novo e cliente novo contra
  gateway sem a capacidade. Conferir que os controles restantes continuam utilizáveis.
  Registrar os resultados da
  WebUI, do agente e do gestor por caso. Referenciar a mesma prova na ficha de homologação
  do Plano 19 quando a candidata exata for a mesma.
