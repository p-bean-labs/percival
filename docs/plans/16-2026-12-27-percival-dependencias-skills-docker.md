# Percival 16 — Provisionar dependências na imagem Docker e consolidar skills

**Data** 2026-12-27 · **Estado** proposto · **Alvo inicial** imagem Linux x86-64

Resolver as dependências ausentes de `weather`, `tmux`, `github` e `summarize` de acordo com o
perfil da imagem. O catálogo deve orientar a instalação de modo compatível com o ambiente do
gateway. A baseline da distribuição 0.2.5 tem os quatro CLIs ausentes e a WebUI oferece comandos de
pacote incompatíveis com a raiz somente leitura. Consolidar também os 12 guias de CM e AK em
quatro skills, com meta de reduzir o catálogo de fábrica de 24 para 16 entradas.
[Issue confirmada](../issues/2026-12-27-skills-dependencias-cli-ausentes-imagem-docker.md) ·
[Ordem de execução](14-2026-12-27-percival-inicializacao-memoria-nativa.md#ordem-de-execução)

## Fase 1 — Dependências da imagem e verificação

- [x] **1.1 · Provisionar os três CLIs do Debian.** Confirmar `curl`, `tmux` e `gh` no snapshot que
  o stage `runtime` usa. Instalar no stage final e provar os comandos realmente usados nas
  skills. Somente incluir dependências adicionais que os fluxos executem. Se a versão Debian de
  um CLI não atender a um fluxo suportado, registrar o comando incompatível e qualificar uma
  origem pinada com a revisão de proveniência aplicável. O `gh` do host continua verificando
  a atestação do instalador. [Dockerfile](../../Dockerfile) ·
  [Pré-requisitos da instalação](../../README.md#dependencies)
- [x] **1.2 · Verificar o contrato no runtime.** Usar o carregador para verificar os requisitos
  declarados das skills que a imagem anuncia como suportadas. Aplicar a checagem na imagem final
  com o usuário, `PATH` e dependências efetivos. Checar também a execução pelo caminho normal
  das skills no gateway, com a política de execução efetiva. Modelar as indisponibilidades
  previstas no perfil. Demonstrar que a remoção de um executável suportado reprova a checagem.
  Preservar execução sem root, raiz somente leitura e `/tmp` gravável para uso temporário.
  [Carregador de skills](../../nanobot/agent/skills.py) · [Compose](../../docker-compose.yml)

O build local `linux/amd64` resolveu `curl 8.14.1-2+deb13u7` de
`trixie-security` e `tmux 3.5a-3` e `gh 2.46.0-3` de `trixie`, todos do
snapshot `20261030T000000Z`. O [smoke de CI](../../scripts/percival-skill-runtime-smoke.py)
usa UID/GID 1000, raiz somente leitura, estado descartável e `/tmp` gravável.
Passaram a descoberta, a invocação explícita e os comandos via ferramenta
`exec` do gateway com a política padrão. O ensaio local consultou o Open-Meteo
e abriu, operou e encerrou uma sessão tmux em socket privado. Para `gh`, o
smoke verificou os subcomandos e as opções documentadas via `--help`. A chamada
autenticada permanece na Fase 5. O carregador classificou `summarize` como
indisponível e o smoke falhou pelo motivo esperado quando o executável
`tmux` foi ocultado. O ensaio usou a imagem local
`sha256:8b049b96ffa305bc9fda7a66644a41fa5338d5f67790b3669f3f2752f0396453`.

## Fase 2 — Qualificar summarize no Linux

Bill aprovou manter `summarize` fora da próxima imagem padrão enquanto o ensaio estiver
pendente. A candidata pode avançar com os três CLIs do Debian. O catálogo deve indicar a
indisponibilidade da skill nesse perfil com base na política e nas checagens do gateway.
A inclusão em uma imagem padrão depende de decisão posterior com os resultados do ensaio.

- [x] **2.1 · Medir a opção upstream.** Montar artefato experimental com `@steipete/summarize` e a
  árvore de dependências fixados, usando Node.js 24 ou superior conforme a versão selecionada.
  Verificar a versão e começar pela extração de texto de um PDF sintético e de legendas de um
  vídeo de teste que já as disponibilize. Medir o impacto na imagem e levantar avisos de
  licença, SBOM e scan do artefato experimental.
  [Documentação upstream](https://summarize.sh/docs/install.html)
- [x] **2.2 · Registrar os resultados e decidir o alcance.** Usar as provas de extração e as
  medições para decidir sobre a inclusão com Bill. Qualificar separadamente transcrição de áudio
  e resumo pelo próprio CLI se esses fluxos entrarem no escopo. Para resumo, verificar um
  provedor de teste. Incluir dependências de mídia apenas para os fluxos oferecidos.

O [ensaio reproduzível](../../scripts/experiments/summarize/README.md) usa Node
`24.24.0`, `@steipete/summarize` e `@steipete/summarize-core` `0.31.2` e
MarkItDown `0.1.10` com o extra `pdf`. O npm instala a árvore travada sem
scripts de instalação. O conversor roda em um ambiente separado, a partir de
wheels com hashes. O CLI normalmente pede `uvx --from markitdown[all]`.
O adaptador do ensaio usa a interface `UVX_PATH` para executar o conversor
pré-instalado. Locks SHA-256, na ordem npm e Python:
`ddf1132119b8be711529fb99ead36c227cd08633f320f53ad9499f69d3cfa838` e
`5e98c586c873699925e12fdab4af1ff08bbb18857524606ac46aa4c30b6ca1b1`.

O CLI recuperou o texto esperado de um PDF sintético, com a rede desativada,
e 217 caracteres de legendas do [vídeo de teste](https://www.youtube.com/watch?v=jNQXAC9IVRw)
via `captionTracks`. Ambos os resultados JSON vieram sem resumo, inferência
LLM ou transcrição de áudio. O contêiner usou UID/GID 1000, raiz somente leitura
e `/tmp` gravável. O ensaio cobriu a execução direta do CLI.

No Docker, o tamanho reportado para `linux/amd64` passou de 1.193.735.507 para
1.866.454.473 bytes, uma diferença de 672.718.966 bytes (+56,4%). Os índices
locais da base e do experimento são
`sha256:9424d7aad4c2a687e3fa26190ee8918c56f97c790d78dcc4cdffd836cdfd5921`
e `sha256:0e4bbeb8ec32cfb998e84a8aba897bb500ae68c533aa38abef957434739ed38b`.
A imagem experimental preserva o aviso MIT do CLI, o arquivo de licença do
Node e os avisos fornecidos pelas dependências. O pacote npm de
`summarize-core` não traz arquivo de licença nem campo `license`. A
proveniência da licença desse pacote precisa ser confirmada antes de distribuir
a variante.

O Trivy `0.77.0`, com base de vulnerabilidades de 2026-12-27 19:05 UTC,
gerou um SBOM CycloneDX 1.7 de 403 componentes e comparou a variante com a
imagem da Fase 1. Foram 856 achados distintos em cada imagem, dos quais 5
críticos e 187 altos. O conjunto detectado foi idêntico, incluindo os
críticos atribuídos a `openssh-client` e `gh` na base. A triagem da
candidata continua na Fase 5. A varredura de licenças marcou avisos de
terceiros nas wheels de NumPy e pypdfium2 para revisão, incluindo textos GPL
com exceções. O SBOM gerado não inventariou o binário Node copiado da imagem
doadora. O ensaio final adotou o patch LTS 24.24.0 após conferir os
[avisos de segurança de dezembro do Node.js](https://nodejs.org/en/blog/vulnerability/december-2026-security-releases).
Os arquivos brutos estão em `/tmp/percival-plan16-summarize-evidence`. SHA-256
do SBOM `4171f35481f5cbe225657440d0b03c0485a71ebb75c988bc09785582c2594f4f`
e do scan experimental `85c6e405e42300ebffc5c3c7a6cf0c316a2188ef4375a404a9eaed7bda82a93e`.

Bill decidiu em 2026-12-27 manter `summarize` fora da imagem padrão. O
experimento qualificou PDF com camada de texto e leitura de legendas
existentes. Transcrição de áudio, OCR e resumo com provedor ficaram fora do
escopo do ensaio.

## Fase 3 — Catálogo e orientação de credenciais

- [x] **3.1 · Ajustar a API e a WebUI.** Usar a política efetiva de instalação do gateway
  selecionado para sinalizar “requer uma imagem do gateway com este executável” nas instalações
  Docker de dependências fixas. Verificar o reuso do sinal já declarado pela imagem,
  `NANOBOT_RUNTIME_PACKAGE_INSTALL=0`, como fonte da política no gateway. Suprimir os comandos
  de pacote que o perfil não suporta. Manter as opções aplicáveis em instalação nativa e definir
  a apresentação compatível quando o host anterior omitir o sinal. Distinguir a disponibilidade
  do binário do estado da credencial quando esse diagnóstico estiver disponível.
  [API de skills](../../nanobot/webui/skills_api.py) ·
  [Catálogo](../../webui/src/components/settings/SkillsCatalogSettings.tsx) ·
  [Compatibilidade WebUI](../../.agent/review-guide.md)
- [ ] **3.2 · Documentar o acesso necessário.** Distinguir a presença do CLI das credenciais
  exigidas por `gh` e, se qualificado, pelo provedor de resumo. Usar credencial de teste
  dedicada com permissões mínimas para o smoke. Habilitar o uso das credenciais pelo mecanismo
  suportado no gateway, com escopo explícito e sem gravar segredos em builds, documentação ou
  logs. Orientar as rotas suportadas em [Skills na WebUI](../use/webui.md#skills).

O detalhe da skill retorna a política efetiva calculada pelo mesmo mecanismo de
`NANOBOT_RUNTIME_PACKAGE_INSTALL` usado pelo gateway. No perfil fixo, a API omite
as opções de pacote e a WebUI indica a imagem necessária. No perfil nativo as
opções declaradas aparecem quando falta um executável. Se um host anterior omitir
o campo, o catálogo lista as dependências ausentes com a política indeterminada
e oculta os comandos. O contrato WebUI permanece no protocolo 1. Foram verificados
o detalhe HTTP autenticado em um gateway real e a apresentação nos três perfis,
incluindo a exibição separada de variáveis de ambiente ausentes.
O `basedpyright` no ambiente local reproduziu os mesmos diagnósticos de
baseline, que incluem integrações opcionais ausentes.

A orientação de `gh` cobre login na conta de serviço nativa e injeção de
`GH_TOKEN` no processo do gateway com encaminhamento explícito em
`tools.exec.allowedEnvKeys`. O [smoke](../../scripts/percival-skill-runtime-smoke.py)
passou offline na imagem de raiz somente leitura da Fase 1. A opção
`--live-github` exige um token de teste dedicado, permite somente `GH_TOKEN`
como variável adicional do exec e consulta `GET /user` sem exibir a resposta.
Sem o token, a opção encerra antes da chamada. Bill confirmou que não existe um
token de teste dedicado para este ensaio. O smoke autenticado não foi executado.
O item 3.2 e o aceite autenticado da Fase 5 permanecem pendentes até que exista
uma credencial dedicada com as permissões mínimas.

## Fase 4 — Consolidar as skills de memória e conhecimento

A consolidação pode avançar em paralelo às fases de Docker e WebUI e independe da decisão sobre
`summarize`. Se o [Plano 14](14-2026-12-27-percival-inicializacao-memoria-nativa.md) entrar na mesma
candidata, alinhar os guias ao contrato de prontidão entregue para CM e AK. Em candidata
independente, documentar o comportamento da revisão que será empacotada.

| Skill proposta | Entradas atuais | Fluxo |
| --- | --- | --- |
| `kg-link` | `cm-link`, `ak-link` | Regra comum para escolher relações, com ferramentas e limites de cada bundle. |
| `cm-notes` | `cm-overview`, `cm-notes-write`, `cm-capture-session` | Orientação, busca, escrita segura de notas e fechamento da sessão. |
| `ak-sources` | `ak-onboard-source`, `ak-atomize`, `ak-commit-policy` | Ingestão de fontes novas, retomada de extração e cuidados com armazenamento e backup. |
| `kg-maintenance` | `cm-audit-health`, `ak-audit-health`, `cm-rebuild-graph`, `ak-rebuild-graph` | Diagnóstico por bundle e reconstrução autorizada do grafo quando necessária. |

- [x] **4.1 · Levantar o contrato dos nomes atuais.** Inventariar referências em documentação,
  instruções, testes e superfícies do catálogo. Verificar a resolução de `$skill-name`, as
  preferências de desativação por nome e a precedência das skills do workspace e dos plugins.
  Definir a transição dos nomes antigos a partir desse levantamento. Os aliases de CLI Apps do
  carregador atual vinculam a desativação de um alias à do nome canônico. Antes de remover
  os guias antigos, definir como manter a invocação explícita, a precedência e as preferências
  por fluxo quando vários nomes convergem. Incluir a desativação parcial no aceite. Se a
  transição ainda não preservar esses contratos, adiar a remoção das entradas afetadas.
  [Carregador de skills](../../nanobot/agent/skills.py) ·
  [Testes de descoberta KG](../../tests/kg/test_f9_skills.py)
- [x] **4.2 · Consolidar os guias em sequência.** Começar por `kg-link`, centralizando a precedência
  das relações e preservando as restrições de cada bundle. Em seguida, consolidar `cm-notes` e
  `ak-sources`, preservando a proteção contra sobrescrita em CM, a deduplicação e a retomada
  por trecho em AK e as instruções de backup dos binários. Fechar com `kg-maintenance`,
  distinguindo inspeção de reconstrução e conferindo a raiz selecionada antes de escrever.
  Atualizar referências internas, inclusive o prompt empacotado de capacidades, e aplicar a
  transição definida em 4.1. Preservar instruções personalizadas e reaproveitar a resolução
  compatível para referências antigas. O escopo é a orientação empacotada. As ferramentas
  nativas, os formatos dos bundles e a skill `memory` de busca no histórico de conversas
  conservam seus contratos. [Prompt de capacidades](../../nanobot/templates/agent/capabilities.md)

O inventário encontrou as referências empacotadas nos próprios guias, no
prompt de capacidades e nos testes de descoberta e CM. O catálogo da WebUI,
o comando `/skill` e a lista de skills no prompt usam a descoberta do
carregador. A invocação explícita usa a mesma precedência de nomes da
descoberta. Os guias novos descrevem a prontidão de CM e AK entregue no
produto pelo Plano 14, inclusive o estado do grafo separado do estado do bundle.

Os doze nomes anteriores continuam aceitos por `$skill-name` e carregam
somente o fluxo correspondente do guia consolidado. Para um nome com
override, o workspace tem precedência sobre o plugin habilitado, seguido
pela orientação empacotada. Esse fluxo deixa de fazer parte da orientação
consolidada mostrada ao agente. Os nomes em `agents.defaults.disabledSkills`
continuam valendo. Um nome antigo desativa apenas seu fluxo. O nome
consolidado desativa o guia empacotado inteiro. Com desativação parcial, o
prompt inclui diretamente os fluxos habilitados. Os aliases dos CLI Apps
mantêm o vínculo de desativação com o nome canônico. A configuração e as
instruções do workspace são reaproveitadas sem migração.
[Skills na WebUI](../use/webui.md#skills) ·
[Preferências de desativação](../configure/configuration.md#disabled-skills)

Passaram 232 testes de KG, descoberta, plugins, comando, CLI Apps e API,
com dois skips opcionais. Passaram também `ruff check .` e
`git diff --check`. O `basedpyright` no carregador terminou sem erros
e reproduziu o aviso da baseline sobre a resolução de `yaml`.

Na imagem local `linux/amd64`, de índice
`sha256:cc36508ce5c91d5038c22c56f61f971729b6c4cf6a802febf102b36d4c4f363d`,
o ensaio com UID/GID 1000, raiz somente leitura e sem rede confirmou as 16
entradas em um workspace limpo, os guias no pacote e as referências do
prompt. Em bundles descartáveis, passaram a escrita de CM com CAS,
a deduplicação de uma fonte AK existente, a retomada por trecho, as
relações nos dois bundles e o diagnóstico antes e depois da reconstrução.
O ensaio usou uma fonte AK previamente extraída. A extração de documentos
novos requer o `markitdown` no gateway. O aceite da candidata permanece
na Fase 5.

## Fase 5 — Aceite e evidência

- [ ] Validar disponibilidade, versão e execução de `curl`, `tmux` e `gh` no runtime da candidata.
  Exercitar consulta meteorológica de leitura, sessão tmux descartável com socket privado em
  `/tmp` e chamada autenticada de leitura com `gh`. Enquanto o ensaio de `summarize` estiver
  pendente, confirmar sua ausência na imagem padrão e a orientação correspondente no catálogo.
- [ ] Exercitar API e Catálogo para skill disponível, binário ausente e instalação nativa. Testar a
  apresentação com gateway anterior e após troca de host. Rodar os testes afetados de
  [carregamento](../../tests/agent/test_skills_loader.py),
  [API](../../tests/webui/test_skills_api.py) e
  [WebUI](../../webui/src/tests/app-layout.test.tsx).
- [ ] Verificar na candidata da consolidação completa as quatro skills consolidadas e as 16
  entradas visíveis de fábrica com workspace limpo, sem plugins e contando também as
  indisponíveis. Conferir a transição definida em 4.1, incluindo descoberta, invocação
  explícita, desativação parcial e precedência. Ajustar as expectativas de
  [descoberta KG](../../tests/kg/test_f9_skills.py) e [CM](../../tests/kg/test_cm_enrich.py).
  Em bundles descartáveis, verificar os comandos documentados e os fluxos de escrita de nota,
  retomada por trecho, linkagem e diagnóstico com reconstrução quando autorizada. Conferir a
  presença dos guias e de suas referências na imagem final durante o mesmo ensaio da candidata.
- [ ] Registrar os pacotes e as versões resolvidas, SHA, digest, plataforma, SBOM e triagem
  do scan da imagem.
  Se a candidata for integrada às outras entregas, anexar a evidência ao registro compartilhado
  e repetir apenas os checks afetados.
  [Evidência da candidata](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-3--aceite-e-evidência)
  · [Governança de release](../percival-governance.md#b13-release-authority)
