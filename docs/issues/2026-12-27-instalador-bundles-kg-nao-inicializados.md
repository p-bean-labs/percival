# Instalação 0.2.5 deixa bundles CM e AK sem inicialização

| Campo | Valor |
| --- | --- |
| Data | 2026-12-27 (UTC) |
| Reportado por | Agente Percival, a pedido do operador |
| Status | Aberto · confirmado na imagem e no fluxo de instalação da 0.2.5 |
| Impacto | Médio-alto · a memória nativa fica indisponível na instalação nova e algumas ferramentas retornam zeros |
| Componentes | Inicialização do instalador, memória nativa do Percival e p-brain |
| Base | Instalador `v0.2.5`, IaC `213c6c7da4609bedd1eb71d1a7d95b6866e0d72d`, produto `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` (`percival-ai` 0.2.3) |
| Plano de execução | [Percival 14](../plans/14-2026-12-27-percival-inicializacao-memoria-nativa.md) |

## Diagnóstico

A instalação cria o workspace operacional. Em modo `native` com as raízes padrão, o p-brain espera os bundles `.collective-memory` (CM, **Memories**) e `.acquired-knowledge` (AK, **Learning**) sob esse workspace. Sem os dois, a SPA abre e mostra “The memory bundle is not initialized or is unavailable”, com os selos **Memories down** e **Learning down**. As estatísticas do agente podem tratar o mesmo estado como coleção vazia. O workspace ainda contém `memory/MEMORY.md` e o diário `memory/history.jsonl`, que têm outro ciclo de persistência. [Ponte HTTP do KG](../../nanobot/webui/kg_http.py) · [Persistência da memória do agente](../../nanobot/agent/memory.py)

Na instalação nova, `initialize_state()` executa `nanobot onboard`. Se a configuração já existe, executa `nanobot workspace sync`. Ambos preparam o workspace e seus templates. O instalador segue para a credencial e a saúde do gateway sem checar CM/AK. A inicialização completa dos bundles está em `nanobot kg bundle init <cm|ak>`, que recusa raízes não vazias. O rebuild de grafo é uma operação separada. [Instalador 0.2.5](https://github.com/p-bean-labs/positronic-apps/tree/v0.2.5/releases/v0.2.5) · [CLI KG](../../nanobot/cli/kg.py) · [Layout e inicialização](../../nanobot/agent/kg/maintenance.py)

As raízes efetivas seguem a precedência `COLLECTIVE_MEMORY_ROOT` ou `ACQUIRED_KNOWLEDGE_ROOT`, depois `kg.cmRoot` ou `kg.akRoot`, depois o workspace. A ponte web usa o workspace padrão do gateway. As ferramentas nativas podem usar o escopo do turno, incluindo o projeto selecionado, quando a raiz não é explícita. Inicializar o workspace padrão resolve o p-brain nessa configuração, mas a mensagem das ferramentas precisa cobrir cada escopo de uso. [Resolução de raízes](../../nanobot/agent/kg/roots.py) · [Migração KG](../kg-migration.md)

## Evidência e reprodução

- **Instalação reportada.** Com `kg.mode=native`, sem overrides de raiz, `nanobot kg --config /home/nanobot/.percival/config.json doctor` retornou dois `fail` e saída 1. O p-brain exibiu o erro, e `memory_stats` e `ak_source_stats` informaram zeros. Os probes HTTP sem sessão receberam 401.
- **Reprodução isolada na imagem publicada.** Em contêiner temporário com `HOME` vazio, `nanobot onboard` e `nanobot workspace sync` deixaram os dois diretórios ausentes, e `kg doctor` terminou com saída 1. As rotinas chamadas pelas ferramentas retornaram CM com `notes_total=0` e `storage_summary.status=ok`, AK com `sources_total=0`, e a busca CM retornou `[]`. Em outro contêiner da mesma imagem, uma sessão de teste autenticada recebeu 503 `bundle_uninitialized` de `/kg-interface/api/memory/healthz` e `/kg-interface/api/acquire/healthz`. As duas rotas retornaram 200 com `ok: true` após a inicialização de bundles vazios, ainda sem grafo. [Testes HTTP do KG](../../tests/kg/test_gateway_f6.py)
- **Primeira escrita e grafo.** Na mesma imagem, uma escrita CM sobre outra raiz descartável criou `.git/` e `notes/` sem `diary/` e `assets/`. Esse layout satisfaz o teste de existência da ponte HTTP. Na raiz preparada com o CLI, `bundle init` de CM e AK foi seguido por `kg doctor` com saída 0 e dois avisos de `graph.json` ausente. O aviso sinaliza o estado do grafo. [Escrita CM](../../nanobot/agent/kg/cm/core.py) · [Testes do CLI](../../tests/kg/test_cli_kg.py)

## Correção recomendada

1. **Percival.** Adotar na ponte e nas ferramentas uma regra comum para distinguir bundle ausente, inacessível e vazio inicializado. Retornar um erro acionável antes de uma escrita que criaria layout parcial. Compatibilizar a validação com bundles existentes, inclusive os que já contêm notas e histórico, e definir reconciliação explícita para layouts parciais. Aplicar a validação depois de resolver a raiz efetiva e as permissões de cada escopo.
2. **p-brain e instalador.** Orientar o operador a conferir a raiz com `nanobot kg --config <config> bundle path cm` ou `ak`, e iniciar apenas o bundle desejado com `nanobot kg --config <config> bundle init cm` ou `ak`, usando o ambiente e o usuário do gateway. Expor a prontidão de CM e AK como diagnóstico, considerando o modo configurado e a diferença entre falha e aviso do `doctor`. A ação continua pelo CLI. O texto do p-brain pode ser atualizado na origem da SPA e integrado na próxima versão vendorizada. [Proveniência da SPA](../../nanobot/web/kg-interface/SOURCE.json) · [Procedimento de instalação limpa](../kg-migration.md)
3. **Se a memória nativa for incluída por padrão.** Recomenda-se provisioná-la na instalação nova do perfil nativo, por chamada explícita do instalador à rotina do produto, idempotente para os bundles já válidos. Para atualização, reexecução com configuração anterior, raízes personalizadas ou parcialmente inicializadas, diagnosticar e exigir confirmação antes de escrever. Respeitar a precedência da configuração e os limites do bind e das permissões. O grafo pode ser gerado ou apresentado como indisponível até o primeiro rebuild, com estado próprio.

## Critérios de aceitação

- [ ] Testar CM e AK ausentes, inicializados vazios, com dados existentes e em raiz personalizada. Leituras diferenciam ausência de resultado vazio, e escritas nunca deixam layout parcial por inicialização implícita.
- [ ] Uma instalação nova que provisiona KG tem ambos os `healthz` autenticados em 200, e `doctor` termina com saída 0. Se KG continuar opcional, a ativação explica o estado de cada bundle e o caminho de inicialização. Em modo `mcp`, a ausência de bundles nativos é esperada.
- [ ] Reexecutar e atualizar com configuração e bundles anteriores preserva notas, Git e as raízes selecionadas. Uma falha em apenas um bundle tem diagnóstico próprio.
- [ ] A UI distingue bundle pronto com grafo pendente, bundle ausente e acesso recusado. Validar no workspace padrão e testar ferramentas em um projeto selecionado.

Issue relacionada sobre diagnóstico de recurso opcional no instalador. [Broker MCP Docker](2026-12-27-instalador-broker-mcp-docker-ausente.md)
