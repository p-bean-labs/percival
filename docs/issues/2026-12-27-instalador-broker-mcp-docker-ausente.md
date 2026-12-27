# Instalação 0.2.5 sem broker MCP Docker é apresentada como falha no workbench

| Campo | Valor |
| --- | --- |
| Data | 2026-12-27 (UTC) |
| Reportado por | Agente Percival, a pedido do operador |
| Status | Aberto · confirmado na distribuição 0.2.5 |
| Impacto | Médio · o workbench apresenta uma falha de implantação para um recurso opcional ausente |
| Componentes | WebUI e serviço MCP Docker no Percival, instalador na IaC |
| Base | Instalador `v0.2.5`, IaC `213c6c7da4609bedd1eb71d1a7d95b6866e0d72d`, produto `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` (`percival-ai` 0.2.3) |
| Plano de execução | [Percival 15](../plans/15-2026-12-27-percival-diagnostico-broker-mcp-docker.md) |

## Diagnóstico

O instalador publicado ativa o gateway e aceita a ausência do token do broker. O [Plano 11](../plans/closed/11-2026-12-13-percival-broker-token-install.md#decisões-e-limites) já define a disponibilidade do sidecar como opcional no fluxo de distribuição. O defeito está no diagnóstico da WebUI. Ao abrir **MCP containers**, o operador vê “MCP Docker broker unavailable”, “Broker token is missing from this gateway instance” e a instrução de conferir uma implantação gateway–broker que o bundle padrão nunca prepara.

O cliente lê `mcp-docker/broker-token` junto à configuração antes de iniciar qualquer chamada HTTP. A rota de listagem converte `token-missing` em `brokerStatus.status = "unavailable"`, e a página usa o mesmo banner das falhas do broker. O motivo descreve a ausência do arquivo. A existência ou a saúde de um sidecar exigem evidência própria. Um token presente e recusado já impede a ativação pelo instalador, que também deixa o arquivo intacto. [Cliente](../../nanobot/mcp_docker/client.py) · [Serviço](../../nanobot/mcp_docker/service.py) · [Página MCP containers](../../webui/src/components/McpContainersPage.tsx)

## Evidência e reprodução

- **Instalação reportada.** O gateway `percival-nanobot-gateway-1` tinha o bind de estado em `/home/nanobot/.percival`, sem `mcp-docker/broker-token` e sem `PERCIVAL_BROKER_TOKEN_GID`. O banner foi observado na página **MCP containers**. A conexão a `127.0.0.1:18081` foi recusada no namespace do gateway. A versão do Engine daquele host e o inventário de contêineres não foram medidos.
- **Artefatos conferidos em 2026-12-27.** O bundle da tag `v0.2.5`, commit `b17117c0c5285d95a67e44b3b2298b628fb5fd7748295d8789ed116db3f87958`, contém a referência da imagem do gateway e o cliente de terminal. A receita empacotada identifica `gateway` e `nanobot-cli`. A receita renderizada exige exatamente `nanobot-gateway` e `nanobot-cli`, sem montagem de `docker.sock`. O script emite `token=token-missing` e segue para a inicialização do estado. Os SHA-256 conferidos foram `cfea33ac3f2d1c2343df475a7ebff720769ed88977c580263eb88d37cf8177bf` para o script e `87caf31620e4014762acb96ae6f41627d64baf3c6d1b641d7860107db7d936aa` para o bundle. [README da distribuição](../../README.md#install) · [Ativos da v0.2.5](https://github.com/p-bean-labs/positronic-apps/tree/v0.2.5/releases/v0.2.5)
- **Reprodução isolada na imagem publicada.** Em contêiner temporário com estado novo, `nanobot mcp-docker check-token --config <config> --json` retornou `{"status":"token-missing", ...}` com saída 0. Com a mesma configuração, `nanobot mcp-docker doctor --config <config>` exibiu o motivo acima e terminou com saída 1. Uma sessão autenticada de teste recebeu HTTP 200 de `/api/settings/mcp-docker/list`, com `brokerStatus.status=unavailable` e `reason=token-missing`. Para observar o sintoma original em uma instalação equivalente, abrir **MCP containers** depois da ativação do core. [Comandos de diagnóstico](../../nanobot/cli/mcp_docker_f1.py) · [Teste WebUI do banner](../../webui/src/tests/mcp-containers.test.tsx)

## Correção recomendada

1. **Percival.** Representar na API a ausência de configuração do broker, preservando o motivo acionável para token inválido, erro de transporte ou falha de prontidão. Quando a distribuição padrão puder declarar explicitamente que o broker está ausente, usar essa informação junto com o estado salvo. Um token ausente em uma instância que espera o sidecar deve continuar visível como falha de configuração. Mostrar “MCP Docker não configurado nesta instalação” na página padrão, com link para a documentação e ações de reconciliação indisponíveis enquanto o broker estiver inacessível. Manter acessível a configuração de servidores já salva e indicar seu estado observado.
2. **Instalador e documentação.** Explicar que a ativação validou o gateway e informar o resultado da checagem local do token. Se o resumo persistir o status dessa etapa, registrar apenas o motivo normalizado. Alinhar o README da distribuição, o guia de implantação e o runbook quanto ao perfil publicado, ao overlay local e ao diretório `~/.percival`. [Guia de implantação](../operate/deployment.md) · [Runbook do broker local](../operations/mcp-docker-local-runbook.md)

### Inclusão futura do broker na distribuição

O core publicado exige Docker Engine Linux 28.0.0 ou superior. O gate atual do broker aceita servidor 27.x, com servidor 29.x permitido pelo override descartável. As faixas suportadas pelas duas receitas estão disjuntas. O mínimo do core protege a publicação das portas em loopback. O bundle 0.2.5 também carece de uma imagem ou receita do broker. O overlay local constrói `percival-mcp-broker:dev`. [Gate do broker](../../nanobot/mcp_docker/broker.py) · [Overlay local](../../docker-compose.mcp-broker.yml) · [Override descartável](../../docker-compose.engine29-override.yml) · [Documentação Docker sobre portas em loopback](https://docs.docker.com/engine/network/port-publishing/)

Se Bill optar pela distribuição do sidecar, qualificar uma versão de Engine compartilhada e uma imagem do broker pinada por digest com a proveniência exigida pela distribuição. A receita e seu validador precisam aceitar explicitamente o perfil com sidecar, manter o socket Docker exclusivo do broker e aplicar o mesmo UID/GID e regras de leitura do token no gateway, no broker e no preflight. Tratar essa entrega como extensão do perfil de instalação. [Contrato MCP Docker](../mcp-manager-contract.md)

## Critérios de aceitação

- [ ] Instalação padrão sem token conclui com core saudável e comunica o estado do recurso. A página explica como o perfil padrão funciona e preserva o acesso à configuração salva.
- [ ] Token presente e recusado continua bloqueando a ativação. Na WebUI, token ausente em um perfil configurado, token recusado, falha de transporte e broker pronto recebem estados distintos.
- [ ] A listagem mantém a autenticação e as mutações mantêm as permissões atuais. Status salvo ou token legível, por si sós, deixam as operações dependentes de prontidão indisponíveis.
- [ ] Se o perfil com broker entrar na distribuição, validar a instalação do par no Engine Linux homologado. Usar `doctor` para a saúde do broker e testar `initialize`, `tools/list` e uma chamada de leitura segura pelo gestor do MCP.
