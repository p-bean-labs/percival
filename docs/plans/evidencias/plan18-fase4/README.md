# Fase 4 — evidências de integração pelo gestor

Estado: **integração local concluída**. O Plano 18 registra os gates de aceitação do bundle e do Desktop.

Ambiente usado nas provas:

- Engine 29.10.1 `linux/amd64`, cliente do host 29.10.1, cliente Docker da imagem do broker 29.9.2.
- Broker candidato local `percival-mcp-broker:plan18-fase4`, construído com
  `docker build --provenance=false --sbom=false -f Dockerfile.mcp-broker` a partir
  do commit `d9f21ad7` (o commit da imagem em execução nestes arquivos), não
  publicado. O `_assert_app_mounts` e o `_same_repository_digest` estão nele.
- Stack isolada `plan18f4-*`, sem mexer no stack Percival em produção nem nos
  contêineres Positronic: estado em `/home/bill/plan18-fase4-state`, raiz de
  segredos em `/home/bill/plan18-fase4-secrets`, dados em `/home/bill/plan18-fase4-data`.
  O broker só escuta em `127.0.0.1`; o driver rodou dentro do namespace de rede do
  contêiner `plan18f4-gateway` (imagem alpine com o bind do estado), como UID 1000.
- Limitação da prova local: sem sudo para `groupadd`, o GID usado como "grupo do
  token do broker" foi `966` (grupo `docker`, do qual bill é membro), não um grupo
  dedicado. A implantação real precisa do grupo dedicado.
- Limites de memória: `PERCIVAL_MCP_MEMORY_LIMIT_MB=1024` (padrão do broker) para
  estas provas. Nenhuma publicação, push ou publicação de imagem foi feita.

Arquivos:

| Arquivo | Conteúdo |
| --- | --- |
| `phase1-notes-khan.json` | Registro oficial pendente sem contêiner, Notes e Khan (perfis, provas, persistência, SIGINT/SIGTERM, falhas interrompidas, lifecycle). `timed` dos primeiros testes estava correto nesta versão. |
| `phase2-agentmail.json` | AgentMail com segredos gerenciados e provedor real somente leitura (`mail_get_status`, `mail_get_inbox_info`), chave inválida, segredo de outro app recusado, retorno ao segredo original. |
| `phase2b-agentmail-invalid.json` | Captura de logs da falha de chave inválida: HTTP 403 no health check, chave ausente nos logs. |
| `phase3a-deepresearch-functional.json` | Deep Research funcional com serviços sintéticos (SearX/OpenAI/fixture em contêiner na bridge padrão): 5 tools, template, 4 prompts, envelopes, relatório, teto de 1024 MiB. |

Os JSONs são os dados brutos coletados pelo driver e foram conferidos antes da
cópia: nenhum contém a chave de API nem o ID de inbox do AgentMail.

Notas de precisão sobre estes arquivos:

- O `phase1-notes-khan.json` final é o da execução com os tempos corrigidos (o
  timer tinha um erro numa versão intermediária do driver e não foi retido).
- O vault do Notes ficou com dono `65532` e modo `0700` (correto para a imagem).
  Como `bill` não lê esse diretório, a inspeção do conteúdo de `/vault` feita pelo
  driver usou um contêiner auxiliar root (`plan18f4-vault`) via a API do Docker.
  Os dados do Khan (`1000:1000`) foram lidos diretamente pelo driver.
- O ciclo do Khan em `phase1-notes-khan.json` termina com o Khan em
  Aguardando configuração (`needsRetest=true`) após o `restart`. O retorno para
  Pronto foi provado logo depois, no fim do `phase2-agentmail.json` (campo
  `khanRecovery`): `deactivate` seguido de `test_official` com publicação levou
  o Khan de `awaiting-configuration` de volta para `ready` (Pronto).

- `phase3b-deepresearch-sizing.json`: ensaio sintético parcial de 2026-12-31.
  Sete chamadas serializadas terminaram em 57,153 s, com pico amostrado de
  432,7 MiB e 28 processos. O timeout de 12 s e a chamada seguinte foram
  observados; o cancelamento recebeu HTTP 202 e a chamada seguinte funcionou.
  O contador de workers retornou zero mesmo durante a chamada e não comprova
  sua coleta. A desativação aguardou 43,139 s e ocorreu após a chamada terminar.
  O ensaio foi interrompido na etapa seguinte porque o driver não dispõe do
  executável Docker; a parada direta em 10 s não foi medida.

- `phase4-worker-lifecycle.json`: repetição com consulta Docker corrigida para
  incluir PID. Um worker foi observado durante cada chamada; após timeout de
  12 s e cancelamento, nenhum worker aparecia e a chamada seguinte funcionou.
  Uma parada Docker com prazo de 10 s durante worker ativo terminou em 0,226 s;
  a chamada retornou 503. Este ensaio direto não substitui a parada pelo gestor.

- `phase4-khan-sigterm.json` registra parada e recriação pela API tipada do
  broker atualizado. A parada levou 0,309 s, com SIGTERM e saída 143.
- `phase4-deepresearch-2048.json` registra sete chamadas sintéticas com
  2 GiB e 256 processos. Todas passaram em 49,127 s. Os picos observados
  foram 429 MiB, 27 processos e um worker.

- `phase4-managed-active-stop.json` registra a parada pela API tipada do
  broker durante pesquisa sintética com worker ativo. A desativação levou
  0,486 s, com SIGTERM e saída 143. A busca após recriação passou.

- `phase4-agentmail-timeout.json` registra três conexões ao proxy sintético
  sem resposta e falha sanitizada após 93,166 s na API tipada do broker.
- `phase4-deepresearch-queue.json` registra três respostas válidas em
  fila sob carga e uma interrupção no prazo de 150 s do broker, seguida
  de busca bem-sucedida.
