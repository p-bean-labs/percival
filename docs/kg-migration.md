# Guia operacional: migrar KG MCP para o Percival nativo

**Estado:** roteiro de 2026-10-06 para cópias e preflight. Ele ainda não prova
upgrade/rollback de bundles reais. Os metadados locais deste checkout são
`percival-ai` 0.2.1, a versão de lançamento do Percival. Isso não é uma release publicada
e não cria tag. `nanobot-ai` 0.3.5 é a distribuição herdada.
O plano F9 saiu deste checkout em 2026-10-29. A interface nativa está neste
tree: CLI `nanobot kg` e a SPA em `/kg-interface/`.

**SHA candidato Percival:** a definir. A prova em checkout limpo no commit
F9 histórico consta das [notas candidatas](kg-release-notes.md) e deverá
ser repetida no candidato final. O operador fará pessoalmente B6/B7
(ensaio com cópia de bundle real e decisão de cutover). CI e empacotamento
Percival ainda precisam ser alinhados ao alvo de primeira versão
`linux/amd64` com runtime Debian stable slim; isso não declara suporte de host
para todas as distribuições Linux, Windows ou macOS. Ver
[governança](percival-governance.md) e o tracker Stage-2 vigente.

## Antes de tocar dados

1. Registre SHA/versão do fork, do `okf-bundle-core` legado, do cliente SPA e
   dos servidores CM/AK; exporte uma cópia de `config.json`, incluindo
   `tools.mcpServers` e presets/sessões que escolhem MCPs. Nunca copie segredos
   para documentação ou relatórios. Anote os pais das raízes
   `COLLECTIVE_MEMORY_ROOT`, `ACQUIRED_KNOWLEDGE_ROOT` e `kg.cmRoot`/`kg.akRoot`:
   as variáveis legadas têm precedência sobre config, que tem precedência sobre
   workspace. `kg doctor --json` avisa se env e config divergem.
2. Pare **todos os escritores** MCP e nativos. Faça snapshot verificável de
   **cada bundle completo**, incluindo `.git/`, `notes/`, `sources/` (binários
   fora do Git), `assets/`, `_archive/`, `log.md`, `graphify-out/` e arquivos
   ocultos. Preserve permissões e symlinks; armazene hash/inventário de
   arquivos e localização do backup fora do bundle. Não rode `bundle init` em
   destino com conteúdo: o comando o recusa.
3. Restaure cópias em workspace descartável; configure roots para os **pais**
   das cópias, evitando env vars conflitantes. Não abra escritor legado e
   gateway nativo no mesmo bundle. Confirme `nanobot kg doctor --json` e
   `nanobot kg bundle path cm` / `... ak` antes de qualquer write.

## Comandos no gateway Docker

Com o gateway em execução, use `docker exec` no container da instalação para
herdar seu usuário, ambiente, configuração e binds. Substitua `<gateway>` pelo
nome do container e não use `-u root`:

```sh
docker exec <gateway> nanobot kg --config /home/nanobot/.percival/config.json bundle path cm
docker exec <gateway> nanobot kg --config /home/nanobot/.percival/config.json bundle path ak
docker exec <gateway> nanobot kg --config /home/nanobot/.percival/config.json readiness --json
docker exec <gateway> nanobot kg --config /home/nanobot/.percival/config.json doctor --json
```

Para criar manualmente um bundle **ausente**, depois de confirmar o caminho e
garantir que não haja escrita concorrente, use `docker exec <gateway> nanobot kg --config
/home/nanobot/.percival/config.json bundle init cm --yes`, ou `ak` para o outro
bundle. `bundle init` recusa conteúdo existente; nunca use o comando como
reparo de bundle parcial. Para projeto selecionado, adicione `--workspace
<caminho-no-container>` antes do subcomando e verifique o caminho novamente.

## Prontidão de CM e AK

Execute `nanobot kg --config <config> readiness --json` com o ambiente, o usuário
e os mounts do gateway. Use `--workspace <path>` antes de `readiness` ou `bundle`
para examinar um projeto selecionado. A ponte HTTP usa o workspace padrão do
gateway. As ferramentas usam o workspace do turno. Nos dois casos, a variável
de ambiente tem precedência sobre o pai configurado e, na ausência de ambos, usa-se
o workspace correspondente. A política de acesso é aplicada antes da inspeção.

| Estado | Significado |
| --- | --- |
| `absent` | O diretório da raiz efetiva está ausente. O HTTP autenticado retorna 503 `bundle_uninitialized`. |
| `incomplete` | A raiz existe e seu layout carece de componentes obrigatórios, é inválido ou ainda tem o marcador de inicialização. O HTTP retorna 503 `bundle_incomplete`. |
| `inaccessible` | A política de workspace, a resolução do caminho ou o acesso do usuário impede o diagnóstico. O HTTP usa 403 `workspace_forbidden` para a fronteira de caminhos e 503 `bundle_inaccessible` para falhas de acesso ao bundle. |
| `ready` | O layout está acessível para leitura. Um bundle vazio pode retornar zero notas e o `healthz` retorna 200 mesmo com o grafo pendente. Cada escrita verifica o acesso necessário antes da operação. |
| `disabled` | O modo efetivo é `mcp`. `readiness` deixa as raízes sem inspeção e o HTTP autenticado retorna 503 `native_disabled`. |

O JSON de `readiness` tem `schema_version: 1`, `mode` (`native`, `both` ou `mcp`) e
`bundles.cm` e `bundles.ak`, cada um com `state`, `path`, `graph` e `detail`.
`path` é a raiz resolvida quando disponível. `graph` é `missing`, `invalid`,
`stale` ou `valid` para bundles prontos e `null` quando a inspeção do grafo não
se aplica. `detail` contém a mensagem de diagnóstico quando há uma falha do
bundle. Saída 0 significa que a inspeção foi executada, inclusive quando um
bundle está indisponível. Trate uma saída diferente de 0, JSON inválido ou
schema inesperado como falha de diagnóstico. Em `both` a inspeção é somente
leitura. `kg doctor --json` conserva a lista de checks, os resumos e o exit code
para consumidores existentes, incluindo o aviso para grafo ausente e a falha
para artefato de grafo inválido.

### Layouts que podem ser usados diretamente

| Bundle | Layout criado por `bundle init` | Layout anterior aceito |
| --- | --- | --- |
| CM | `notes/`, `diary/`, `assets/` e repositório `.git/` | `notes/` e repositório `.git/`, inclusive a saída da primeira escrita CM antiga com nota e histórico. `diary/` e `assets/` são opcionais. Operações sobre um asset exigem o arquivo correspondente. |
| AK | `notes/`, `sources/` e repositório `.git/` | `notes/` e repositório `.git/`. A leitura das notas funciona sem `sources/`. A ingestão verifica o diretório de destino e pode criá-lo para novas fontes. Binários antigos ausentes precisam ser recuperados do backup. |

O repositório local precisa ter `HEAD`, `objects/` e `refs/` dentro de `.git/`.
Um `HEAD` simbólico antes do primeiro commit é válido. Um `.git/` vazio ou um
diretório `notes/` sem Git é incompleto. `log.md`, `_archive/`, cache, telemetria e
`graphify-out/` podem surgir conforme o uso. O diagnóstico é estrutural. O
ensaio em cópia ainda deve verificar o conteúdo das notas, os binários e o
histórico antes de uma migração.

### Recuperar um bundle incompleto

1. Confirme o destino com `bundle path cm` ou `bundle path ak` e interrompa os
   escritores. Preserve uma cópia integral conforme [Antes de tocar dados](#antes-de-tocar-dados).
2. Na cópia, inspecione as notas, o Git, o log e os binários. O arquivo
   `.percival-init-in-progress` identifica uma inicialização que ainda não
   publicou o layout. Para dados existentes, restaure os componentes faltantes
   de um backup ou reconcilie as notas e os arquivos em uma cópia validada,
   preservando os commits disponíveis.
3. Para recomeçar uma inicialização interrompida de um bundle novo, preserve a
   raiz parcial inteira em outro local e execute `bundle init` no destino vazio.
   O comando confirma a elegibilidade sob o lock, recusa raízes com conteúdo e
   retira o marcador ao concluir. Uma raiz contendo apenas o lock regular pode
   ser retomada. Confira `readiness --json` e `doctor --json` após a recuperação.

## Configuração e capacidades

`kg.mode` aceita `native` (padrão), `mcp` e `both`. `kg.cmRoot` e
`kg.akRoot` apontam para o **diretório pai** dos bundles. `kg.cmEnrichEnabled`
(padrão `true`) e `kg.cmEnrichTimeoutS` (45 s) controlam enrich; as flags
`kg.akImageCaptionEnabled` habilita a tool de imagem (sujeita ao suporte do
modelo do turno); `kg.akAudioTranscribeEnabled` habilita a tool de áudio.
Para áudio, configurar `transcription.provider=groq` (padrão),
`providers.groq.apiKey` ou `GROQ_API_KEY`, e opcionalmente
`transcription.model` (`whisper-large-v3` por padrão; `whisper-large-v3-turbo`
para menor custo) e `transcription.language`. `tools.restrictToWorkspace` impede acesso a roots
fora do workspace sem autorização apropriada. Conferir
[`nanobot/config/kg.py`](../nanobot/config/kg.py) e
[`nanobot/agent/kg/roots.py`](../nanobot/agent/kg/roots.py) antes de alterar
roots, em especial se variáveis legadas ainda estiverem exportadas.

Operações determinísticas e leitura de bundles não exigem credencial de
modelo. Enrich requer runtime do turno; caption de imagem exige
`supports_modality("image", model)` e runtime, sem fallback implícito.
Áudio AK envia os bytes à API da Groq mesmo se o modelo do turno não for
Groq; `ak_audio_transcribe` usa `transcription.language` (ou `pt` se não definida)
por padrão e aceita um código ISO-639-1 de dois caracteres. Com STT desativado, sem chave ou outro provider
configurado retorna `unsupported_capability`; falha de transcrição não
produz uma nota de ingest. O limite padrão de upload é 25 MB
(`transcription.maxUploadMb`); confira o limite do plano Groq antes de
aumentá-lo. `diskcache`
é cache opcional/lazy para multimodal; `markitdown` é CLI externo opcional
para converter formatos documentais durante ingest (instale e valide o
binário antes de usar esse path). `networkx`, `markdown-it-py` e as deps do
core estão no pacote Python. O lock KG ainda usa `fcntl`; o primeiro alvo de
imagens do Percival é `linux/amd64`, runtime Debian stable slim (decisão de Bill
em 2026-10-30; ver Stage-2 §8.3 item 21). Isso não qualifica toda distro Linux
nem Windows/macOS como host. O backend `msvcrt` permanece no vendor para quem desenvolve em
Windows, sem CI nem gate de release. A SPA em dev requer Bun; wheel/sdist
incluem assets prebuilt quando a integridade do snapshot passa.

## Ensaio na cópia

1. Compare `cm_notes_read`, `cm_notes_search`, `memory_stats`,
   `ak_source_list`, `ak_source_read(source_id, chunk_index)`,
   `ak_source_stats` e navegação de grafo com o legado sobre **mesmas notas**.
   Use `nanobot kg graph rebuild cm --json` e `... ak --json` apenas na cópia;
   compare contagens, dangling edges e `graphify-out/graph.json` sem esperar
   `graph.html`/rótulos cluster-only. Teste uma nota protegida P11.
2. Para frontmatter AK antigo com `related`/`contradicts`, faça
   `nanobot kg ak-migrate-lateral-links --json` (dry-run padrão). Revise
   `skipped_targets`: `cross-bundle` e `true-broken` não são movidos.
   Use `--apply --json` apenas na cópia após o snapshot; confira `notes/`,
   `log.md` e Git, e repita o dry-run para verificar idempotência.
3. Exercite uma atualização com `cm_notes_write` e CAS, um link AK e
   navegação pelo gateway + SPA autenticados; valide bytes dos binários
   em `sources/` e assets depois. Preserve commits e hashes antes/depois.
   Enrichment usa provider/modelo do **turno**; imagem só se o provider/modelo
    anunciar suporte. Para áudio use uma amostra consentida na cópia, confirme
    a transcrição e o registro de origem; o arquivo será enviado à Groq.

## Cutover e rollback

Somente depois do ensaio e aprovação de release: faça novo snapshot com
escritores parados; selecione `kg.mode="native"` (padrão) e reinicie gateway.
`tools.mcpServers` usa os identificadores dos MCPs legados; o filtro nativo
suprime apenas CM/AK, não outros MCPs. `both` serve para diagnóstico, mas não
é modo seguro para dois escritores. Para novos bundles vazios use
`nanobot kg bundle init cm` e `... ak` com confirmação; não use em dados
existentes.

Para voltar: pare gateway e qualquer escritor nativo; restaure config/binário
compatíveis, selecione `kg.mode="mcp"` com os servidores instalados. Primeiro
teste **leitura de uma cópia** do bundle pós-nativo no servidor legado. Se
schema ou artefatos não forem compatíveis, restaure o snapshot íntegro
anterior em vez de reusar os dados pós-nativo. Isso perde writes feitos depois
do snapshot: reconcilie-os manualmente a partir do Git/log e cópia pós-nativa,
sem sobrescrever o backup. Nunca remova entry points/binários legados antes
de concluir esse exercício.

Config e modos: [`nanobot/config/kg.py`](../nanobot/config/kg.py). `cmEnrichModel`
e `cmEnrichBaseUrl` antigos devem ser removidos; configure o provider/preset
do agente. Raízes externas exigem política de workspace apropriada. O acesso
HTTP da SPA usa bootstrap do gateway e bearer em GET; escritas usam WS
autenticado. A chave de bootstrap não deve ir para URL, log ou localStorage.

## Status dos repos legados (2026-10-06)

Os repos [`bill-kopp-ai-dev/percival-collective-memory`](https://github.com/bill-kopp-ai-dev/percival-collective-memory)
e [`bill-kopp-ai-dev/percival-acquire-knowledge`](https://github.com/bill-kopp-ai-dev/percival-acquire-knowledge)
foram **congelados** em 2026-10-06 (D5/D10). O relatório F0 de 2026-10-05 saiu deste checkout em 2026-10-29.
banner EOL em cada `README.md`, novo `MIGRATION.md` com mapeamento para as
tools nativas e rollback via tag `legacy-final`. `mode="mcp"` continua
suportado para rollback, mas não há mais desenvolvimento, PRs ou
releases nesses repos. O operador arquivará ambos no console web do
GitHub (CM primeiro, AK em seguida); `gh auth login` não é necessário.
Não instalar cópias novas dos MCPs legados. O metadado local é `percival-ai` 0.2.1
e não é release publicada. `nanobot-ai` 0.3.5 continua a distribuição herdada;
não recomendar upgrade público desse pacote como Percival.
