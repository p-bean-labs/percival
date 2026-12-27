# Quatro skills embarcadas ficam indisponíveis por falta de CLI na imagem do gateway

| Campo | Valor |
| --- | --- |
| Data | 2026-12-27 (UTC) |
| Reportado por | Agente Percival, a pedido do operador |
| Status | Aberto · confirmado na imagem publicada |
| Impacto | Médio · quatro skills ficam indisponíveis e a WebUI sugere comandos de instalação incompatíveis com o gateway publicado |
| Componentes | Imagem do gateway, catálogo de skills e WebUI do Percival |
| Base | Instalador `v0.2.5`, produto `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188` (`percival-ai` 0.2.3), Linux x86-64 |
| Plano de execução | [Percival 16](../plans/16-2026-12-27-percival-dependencias-skills-docker.md) |

## Diagnóstico

Os frontmatters declaram dependências que o stage `runtime` do Dockerfile não provisiona. O `curl` disponível durante o build de OpenSSH fica no stage de build. O carregador verifica executáveis no `PATH` do gateway, anota `unavailable: CLI: …` no resumo de skills do agente e informa `available: false` à WebUI. A instalação de pacotes via `apt-get` exige privilégios e escrita na raiz, enquanto a receita publicada executa o gateway sem privilégios e com a raiz somente leitura. O Dockerfile é o ponto de provisionamento dos binários na distribuição atual. [Dockerfile](../../Dockerfile) · [Carregador de skills](../../nanobot/agent/skills.py) · [Compose do produto](../../docker-compose.yml)

| Skill | CLI ausente | Opção de instalação que a API fornece |
| --- | --- | --- |
| [weather](../../nanobot/skills/weather/SKILL.md) | `curl` | Nenhuma |
| [tmux](../../nanobot/skills/tmux/SKILL.md) | `tmux` | Nenhuma |
| [github](../../nanobot/skills/github/SKILL.md) | `gh` | `brew install gh`, `sudo apt-get install -y gh` |
| [summarize](../../nanobot/skills/summarize/SKILL.md) | `summarize` | `brew install steipete/tap/summarize` |

A API gera comandos copiáveis a partir dos metadados da skill. A interface oferece “Setup required” e orienta a instalar a dependência na máquina que executa o Percival. Na distribuição Docker o processo relevante roda dentro do gateway. O `gh` do computador do operador é usado para verificar a atestação do instalador. O `gh` da skill pertence ao ambiente do gateway. [API de skills](../../nanobot/webui/skills_api.py) · [Catálogo WebUI](../../webui/src/components/settings/SkillsCatalogSettings.tsx) · [Pré-requisitos do instalador](../../README.md#dependencies)

## Evidência e reprodução

- **Instalação reportada.** `command -v` não encontrou os quatro binários. O gateway rodava com UID 1000, raiz somente leitura e `apt-get update` falhou com `Read-only file system`.
- **Reprodução em 2026-12-27.** A imagem local da tag `0.2.5-3b15a6f` correspondia ao digest da release, `sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`. Em contêiner descartável Linux x86-64, com UID/GID 1000, raiz somente leitura e sem rede, `command -v` confirmou a ausência de `curl`, `tmux`, `gh` e `summarize`. Sem skills de workspace, `SkillsLoader.list_skills(filter_unavailable=False)` enumerou 24 skills, quatro indisponíveis por `CLI: …`. O total 26 do relato original não se repetiu nesse escopo. A função de detalhe da API retornou as opções da tabela, incluindo o comando com `sudo`. A imagem também não tinha `node`. [Referência publicada da imagem](../../README.md#install)

## Correção recomendada

1. **Imagem do Percival.** Instalar `curl`, `tmux` e `gh` no stage `runtime` a partir do snapshot Debian fixado no Dockerfile, confirmando as versões disponíveis e a compatibilidade dos comandos usados pelas skills no candidato. O filtro `gh --jq` pertence ao GitHub CLI. Um pacote `jq` separado só se justifica se algum fluxo realmente executar esse binário.
2. **summarize.** Avaliar em etapa própria `@steipete/summarize` com versão e dependências fixadas e Node.js 24 ou superior no runtime. O upstream documenta suporte a Linux por npm. Definir primeiro o fluxo mínimo que a imagem vai oferecer, pois extração, transcrição e resumo com provedor têm dependências diferentes. Até qualificar esse conjunto, sinalizar a skill como indisponível no perfil Docker. O carregador atual não interpreta `metadata.nanobot.os` ao calcular a disponibilidade. [Instalação upstream de summarize](https://summarize.sh/docs/install.html) · [Carregador de skills](../../nanobot/agent/skills.py)
3. **Catálogo WebUI.** Quando o gateway informar que a imagem tem dependências fixas, exibir “este executável precisa estar na imagem do gateway” e suprimir as opções de pacote do sistema que não se aplicam. Usar a informação do gateway selecionado, inclusive em clientes conectados a outro host. Manter as opções já compatíveis com instalações nativas. O catálogo deve distinguir binário ausente de autenticação pendente quando houver diagnóstico de credencial. `available` hoje cobre apenas os requisitos declarados e os quatro frontmatters listam somente binários.
4. **Verificação da imagem final.** Criar um gate no build ou na CI que use o carregador para conferir as skills anunciadas como suportadas pelo perfil Docker. Um caso como `summarize` precisa ter disponibilidade e explicação coerentes com a política do perfil. Conferir a imagem no mesmo usuário e ambiente que executam os comandos das skills.

## Critérios de aceitação

- [ ] Na imagem candidata Linux x86-64, `weather`, `tmux` e `github` resolvem os binários e o catálogo deixa de informar `CLI: …` para elas. A verificação falha se uma dependência de skill suportada for retirada do runtime.
- [ ] Validar uma consulta meteorológica de leitura, uma sessão `tmux` temporária com socket em `/tmp` e um comando de leitura do `gh` com credencial de teste dedicada. `gh --version` prova presença do CLI e a leitura autenticada prova o fluxo da skill. A atestação do instalador continua sendo verificada pelo `gh` do host.
- [ ] `summarize` aparece com motivo acionável no perfil padrão enquanto estiver indisponível. Se passar a ser suportado, validar `summarize --version`, extração de arquivo local de teste e um resumo com o provedor documentado.
- [ ] Com uma skill indisponível na imagem, a WebUI explica onde corrigir a dependência e não oferece comandos que exigem escrita no sistema de arquivos raiz. Uma instalação nativa compatível continua exibindo as opções de instalação.
