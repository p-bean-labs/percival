# Percival 14 — Inicializar e diagnosticar a memória nativa

**Data** 2026-12-27 · **Estado** proposto · **Alvo inicial** instalação Docker Linux x86-64

A distribuição 0.2.5 inicia o gateway em modo nativo com CM e AK ausentes. As rotas de saúde do
p-brain retornam 503, enquanto algumas ferramentas informam zeros. A primeira escrita CM também pode
criar um bundle incompleto. O trabalho corrige a semântica no produto, integra a inicialização ao
fluxo de instalação escolhido e protege bundles anteriores.
[Issue confirmada](../issues/2026-12-27-instalador-bundles-kg-nao-inicializados.md)

## Ordem de execução

| Ordem | Plano | Dependência |
| --- | --- | --- |
| 1 | 14 · Memória nativa | Primeiro, distinguir ausência de vazio e definir o contrato de diagnóstico do instalador. |
| 2 | [15 · Broker MCP Docker](15-2026-12-27-percival-diagnostico-broker-mcp-docker.md) | Usar a mesma etapa e o mesmo formato de apresentação do diagnóstico, se os dois fluxos mudarem juntos. O trabalho no produto pode avançar separado. |
| 3 | [16 · Dependências das skills](16-2026-12-27-percival-dependencias-skills-docker.md) | Independente. Exige build e smoke da imagem final. |
| 4 | [17 · Projetos de ~/Work na WebUI](17-2026-12-27-percival-descoberta-projetos-webui.md) | Independente. Usa o contrato do bind já entregue pelo Plano 11. |

A ordem prioriza alterações que afetam estado persistente e o primeiro uso da instalação. As etapas
independentes podem avançar quando houver um bloqueio de decisão ou integração. Se as entregas forem
reunidas em uma mesma candidata, executar um único ensaio integrado para a combinação exata e
referenciar o resultado nos planos correspondentes.

## Decisão de produto

Recomendar o provisionamento de CM e AK na instalação nova do perfil padrão com `kg.mode=native` e
raízes padrão sob o workspace operacional. A decisão de Bill cobre a chamada automática de
inicialização e seu efeito na ativação. A opção recomendada exige ambos os bundles prontos para
concluir a etapa de KG de uma instalação nova. Falha em apenas um deve identificar o bundle e deixar
a tentativa retomável. Se Bill escolher manter KG opcional, a ativação conclui com o estado de cada
bundle, e o operador usa o CLI para inicializá-los. A correção da leitura, da escrita e do
diagnóstico pode avançar com qualquer escolha.

Instalações existentes, adoção, atualização e raízes personalizadas passam por diagnóstico somente
leitura. Uma intervenção nessas raízes exige ação explícita do operador. Em modo `mcp`, reportar a
memória nativa como desativada. Em `both`, preservar a configuração e observar o estado sem iniciar
escritores ou alterar dados. [Guia de migração KG](../kg-migration.md)

## Fase 1 — Contrato de prontidão no Percival

- [ ] **1.1 · Unificar a interpretação do bundle.** Resolver a raiz e aplicar a política de acesso
  antes da inspeção. Preservar a precedência ambiente → configuração → workspace e a diferença
  entre o workspace padrão da ponte e o escopo de cada turno do agente. Distinguir ausente,
  inacessível, incompleto e pronto. Um bundle pronto pode estar vazio ou ter grafo pendente.
  Inventariar bundles legados suportados e documentar quais layouts podem ser usados sem
  conversão.
- [ ] **1.2 · Aplicar a prontidão nas interfaces.** Usar a mesma regra nas ferramentas CM/AK, na
  ponte HTTP e no diagnóstico CLI, respeitando a semântica de leitura e escrita de cada
  operação. Preservar sucesso com zero notas no bundle pronto e o código HTTP
  `bundle_uninitialized` para o ausente. Inspecionar os caminhos nativos de escrita que hoje
  inicializam armazenamento incidentalmente e recusar a operação antes do primeiro efeito em uma
  raiz ausente ou incompleta. Preservar CAS, locks e histórico dos bundles válidos. Tratar a
  prontidão do grafo como resultado próprio.
- [ ] **1.3 · Preservar e orientar recuperação.** Distinguir bundles parciais de dados válidos já
  gravados, inclusive quando uma primeira nota criou `.git/` e `notes/`. Orientar inspeção,
  backup e reconciliação explícita. A rotina de inicialização deve publicar um layout válido ou
  deixar um estado identificável e recuperável. Reutilizar `bundle init` e as proteções atuais.
  Testar falha intermediária e reexecução, sem aceitar sobrescrita de conteúdo.

[Resolução de raízes](../../nanobot/agent/kg/roots.py) · [CLI KG](../../nanobot/cli/kg.py) ·
[Manutenção](../../nanobot/agent/kg/maintenance.py) · [Ponte HTTP](../../nanobot/webui/kg_http.py)

## Fase 2 — Instalação e p-brain

- [ ] **2.1 · Consumir o diagnóstico na IaC.** Em `positronic-bean-IaC`, integrar à etapa protegida
  de `scripts/installation_record.py` após o preparo do workspace. Usar a imagem pinada,
  configuração e UID/GID efetivos da candidata. Obter estado de CM e AK por interface do produto
  sem reproduzir regras de KG na IaC. Usar bind somente leitura no diagnóstico. Emitir resultado
  estável por bundle no resumo e uma orientação para os casos acionáveis. Manter o gate de saúde
  do core e as semânticas de ativação e recuperação.
- [ ] **2.2 · Implementar a política escolhida.** Se Bill aprovar o provisionamento, executar
  somente no fluxo de instalação nova com origens padrão contidas no bind de estado. Chamar a
  rotina do produto para cada raiz ausente e deixar a já inicializada intacta. Uma retomada só
  pode complementar a mesma instalação nova quando o registro da tentativa provar sua origem.
  Uma raiz com dados ou inicialização parcial exige reconciliação explícita. Exercitar
  interrupção entre CM e AK. O grafo pode permanecer pendente após a ativação.
- [ ] **2.3 · Ajustar a documentação e a interface p-brain.** Explicar `kg bundle path`,
  `kg bundle init` e `kg doctor` usando o ambiente, a configuração e o usuário do gateway. No
  p-brain, apresentar ausência, erro de acesso, pronto e grafo pendente com ações adequadas.
  Alterar a SPA no repositório indicado pelo manifesto de origem e incorporar assets com hashes
  e revisão verificados. Atualizar o README, o guia de KG e as instruções da distribuição.
  [Origem da SPA](../../nanobot/web/kg-interface/SOURCE.json) ·
  [Instalação Percival](../../README.md#install)

## Fase 3 — Aceite e evidência

- [ ] **3.1 · Testar o produto.** Exercitar CM e AK ausentes, vazios, parciais, com dados
  anteriores, raízes personalizadas e acesso recusado. Cobrir a diferença entre workspace padrão
  e projeto selecionado. Verificar os `healthz` autenticados, o `doctor` e a diferença entre
  erro de bundle e aviso de grafo. Rodar os gates KG afetados no SHA candidato e validar os
  assets se a SPA mudar. [Testes HTTP](../../tests/kg/test_gateway_f6.py) ·
  [Testes do CLI](../../tests/kg/test_cli_kg.py)
- [ ] **3.2 · Ensaiar instalação e retomada.** Em ambiente descartável, usando a combinação
  candidata, verificar a instalação nova conforme a decisão de Bill, a atualização com dados
  anteriores, o modo `mcp`, um bundle com falha e a recuperação aplicável. No perfil com
  provisionamento, obter HTTP 200 em ambos os `healthz` autenticados e executar uma leitura e
  uma escrita seguras com dados sintéticos. Conferir preservação de configuração, caminhos,
  notas e Git nas variantes de atualização.
- [ ] **3.3 · Registrar a evidência.** Vincular o ensaio da baseline 0.2.5 nas issues. Para a
  candidata, registrar SHAs do produto e da IaC, revisão SPA quando aplicável, digest e
  plataforma da imagem, hash do bundle, suíte e resultados por mudança. Reusar evidência quando
  a composição e o contrato testado permitirem. A qualificação técnica usa dados sintéticos.
  B6/B7, publicação e operações em VPS seguem as decisões próprias de Bill.
  [Reuso de evidência](../../.agent/workflow.md) ·
  [Stage-2 §8.1](closed/01-2026-10-27-stage-2-remediation-plan.md#81-regras-de-execução-e-fronteiras)
  · [Governança de release](../percival-governance.md#b13-release-authority)
