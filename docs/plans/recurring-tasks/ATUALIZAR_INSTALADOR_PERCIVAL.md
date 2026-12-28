# Tarefa recorrente — Atualizar o instalador do Percival

Execute a cada nova versão do Percival destinada à distribuição Docker, inclusive
quando a mudança estiver apenas no agente. A referência da imagem muda e precisa
entrar no bundle da versão. Gere novamente os dois scripts a partir da revisão
selecionada da IaC e confirme seus hashes. Se as fontes forem idênticas, os
scripts podem conservar os mesmos bytes. Uma correção distribuída apenas no
instalador também usa uma versão nova. Durante o desenvolvimento, ensaie a
candidata localmente. A publicação depende da decisão de Bill para a versão.

O [Plano 10](../closed/10-2026-12-11-percival-user-machine-install.md) entregou a
instalação Docker na máquina do usuário. O
[Plano 02 da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#aceite-e-registro-por-release)
mantém a ficha canônica de cada tag. Esta tarefa conduz o ciclo seguinte e
aponta para essa ficha. Mudanças no contrato do instalador entram primeiro no
plano de produto que as define, como o
[Plano 11 para token MCP Docker e `Work`](../closed/11-2026-12-13-percival-broker-token-install.md).

Os checkboxes da seção Execução são a cópia de trabalho de cada corrida. No
git eles permanecem vazios. O registro da corrida é o bloco
[Registro de execuções](#registro-de-execuções) e a ficha no Plano 02.

## Contrato da distribuição

| Responsável | Artefato e referência |
| --- | --- |
| `p-bean-labs/percival` | Código e imagem do core. `project.version` de `pyproject.toml` é a autoridade da versão. Gateway e CLI usam a mesma imagem `linux/amd64` em `docker.io/pbeanlabs/percival`. |
| `p-bean-labs/positronic-bean-IaC` | Fontes dos dois scripts, empacotador do bundle schema 2, receita Compose, instalação, atualização e recuperação. O bundle registra os SHAs completos do produto e da IaC, além de versão, plataforma e referência OCI `tag@sha256:…`. |
| `p-bean-labs/positronic-apps` | Repositório público Git SHA-256. A tag `vX.Y.Z` identifica o commit de publicação. O workflow `.github/workflows/attest-bundle.yml` atesta o bundle em `refs/tags/vX.Y.Z`. Nas tags `v0.2.1` e `v0.2.2` a API da release reportou `immutable: false`. Registrar o campo observado. Esse valor não bloqueia a publicação. |

A release entrega `install-percival.sh` para Bash no Linux e macOS,
`install-percival.ps1` para PowerShell no Windows, `percival-install-bundle.tar.gz`,
`percival-install-bundle.tar.gz.attestation.jsonl` e `INSTRUCTIONS.md`. Os
comandos públicos baixam da URL da tag, conferem o SHA-256 do script e só então
o executam. O instalador verifica a procedência do bundle antes de puxar a imagem.
[Contrato do bundle](../../../../positronic-bean-IaC/docs/deployment-bundle-v2.md) ·
[Destinos de publicação](../../releasing.md#docker-image-and-installation-bundle-registry)

O pin do bundle é o digest de índice ou manifesto devolvido pelo registry no
pull anônimo `tag@sha256:…`. O Engine 27.5.1 reporta o digest de configuração
como image ID. Esse valor fica no próprio campo e não alimenta o bundle.

## Última release — `v0.2.5`

A versão foi publicada em 26/12/2026. A imagem `0.2.5-3b15a6f` tem o
mesmo digest da `v0.2.4`. O instalador recusa limpar uma tentativa já
concluída quando o gateway em execução não monta o diretório de projetos
nomeado pela receita. A conta limpa, em Engine descartável 29.10.1 sem
portas no host, baixou o script e o bundle pelas URLs da release e
terminou `result=activated`. O comando Linux do README, copiado para fora
dos checkouts, também terminou `result=activated`. macOS e Windows seguem
sem qualificação. `CVE-2026-60002` permanece na imagem e não foi
dispensado. Esta publicação não atualizou o Percival deste host nem a
página do produto.
[Ficha da `v0.2.5` na IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v025--2026-12-26)

## Release anterior — `v0.2.4`

A versão foi publicada em 16/12/2026. A imagem
`0.2.4-3b15a6f` tem o mesmo digest da `v0.2.3`. Uma conta limpa, em Engine
descartável 29.10.1 sem portas no host, baixou o script e o bundle pelas
URLs da release e terminou `result=activated`. macOS e Windows seguem sem
qualificação. Em 2026-12-16 o instalador público atualizou este host
com `--installation-id host-percival` e `--operation update`: `result=activated`,
lock `0.2.4`, lançador `4492b629…`, gateway `e276d9fb79a4…` saudável no mesmo
digest. Não houve backup novo. Os contêineres MCP já em execução permaneceram.
[Ficha da `v0.2.4` na IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v024--2026-12-16)

## Release `v0.2.3`

A versão foi publicada em 14/12/2026. A origem do próximo upgrade, o comando
público e a matriz de lacunas saem desta ficha. A imagem `0.2.3-3b15a6f`
passou por pull anônimo. A ativação, login, persistência, restart, reexecução,
criação de projeto em `Work`, upgrade desde `v0.2.2` e recuperação após
interrupção foram demonstrados com os arquivos públicos em Engines Linux
descartáveis, sem portas no host. Docker Desktop em Mac Apple Silicon e
Windows 11 x64 segue sem qualificação. Depois da homologação pública, o
instalador atualizou o Percival deste host para o digest publicado; backup
verificado, estado e `Work` preservados, gateway saudável e WebUI respondendo.
O broker foi construído localmente do mesmo commit de produto porque não há
imagem pública `0.2.3` do broker. Cinco MCPs conectaram e uma chamada segura
do Weather passou. Notes permanece pendente: a imagem pinada está ausente e
há uma transição de restart não resolvida; seu pin não foi alterado. O broker
local em Engine 29 não qualifica esse Engine para suporte geral.
[Ficha da `v0.2.3` na IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v023--2026-12-14) ·
[Comandos no README](../../../README.md#install)

## Prova de regressão do comando — `v0.2.1`

O comando Bash do README da `v0.2.1` chama `sh` e omite argumentos que o
asset exige. A cópia local que coincide com o SHA-256 publicado devolve
erro de argumentos ao ser chamada com Bash sem parâmetros. Cada release
nova copia o comando atual do README para fora dos checkouts, confere o
SHA-256 e o executa com `bash` e os cinco flags de identidade. Esse caso
da `v0.2.1` permanece como prova de regressão.
[Ficha da `v0.2.1`](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v021--2026-12-13) ·
[Release `v0.2.1`](https://github.com/p-bean-labs/positronic-apps/releases/tag/v0.2.1)

## Engine descartável

O instalador exige Engine `>= 28.0.0` e backend Linux. O script
`scripts/percival-disposable-env.sh` está pinado em `docker:27.5.1-dind` e
não serve à ativação. O fixture 27.5.1 permanece para outras provas, como
o pull anônimo da imagem e o broker.

A instalação completa, o `--inspect` público, o upgrade e a recuperação
usam:

```text
docker:29.10.1-dind@sha256:7cf9bd36769c77fbcdad6eb3d272dff7036ce951202b264ff24918e361d68671
```

Regras do fixture:

- HOME e socket fora de `/tmp`. O dockerd 27.5.1 esconde `/tmp` com tmpfs;
  o mesmo path absoluto vale para o 29.10.1.
- Bind do HOME no path absoluto que o Engine interno vê. Arquivos que o
  dockerd precisa ler ficam nesse HOME.
- Nenhuma publicação das portas 18790 e 8765 no host. O Percival vivo deste
  host ocupa `127.0.0.1:18790` e `127.0.0.1:8765`.
- Helper com `--network container:<dind>` e as ferramentas glibc do host
  (`python3`, `docker`, `gh`, `curl`) montadas a partir de `/usr`, `/lib` e
  `/lib64`. A imagem `docker:*-dind` é musl e não executa o binário glibc
  do host.
- Conferir o endpoint e o ID do Engine interno antes de qualquer mutação.
- Conferir a saúde do Percival do host (`percival-nanobot-gateway-1` em
  `127.0.0.1:18790`) antes e depois do ensaio.
- `DOCKER_HOST` aponta só para o socket interno enquanto o helper fala com
  o Engine descartável. Um `docker run` ou `docker inspect` do Percival do
  host usa o contexto `default`, sem esse `DOCKER_HOST`.
- Pull anônimo com `DOCKER_CONFIG` vazio. Atestação pública com
  `GH_CONFIG_DIR` vazio.

[Preflight e writer residual](../../../../positronic-bean-IaC/docs/preflight.md#runbook----intervening-on-a-residual-writer)

## Higiene do ensaio

- A senha da instância fica num arquivo `0600` fora do git. Não entra em
  argumento, variável de ambiente ou log.
- O modo guiado pede `continue? [yes/no]` e, na primeira ativação,
  `Set the Percival instance password:` e `Confirm password:`. O driver de
  PTY responde `yes` e os dois prompts. `pty.fork` já cria a sessão; um
  `setsid` extra no filho falha com EPERM.
- O `installation-id` do ensaio é `percival-release-check` no `--inspect` e
  na instalação limpa, e outro id no upgrade (`percival-upgrade-check`). O
  comando do README usa `--installation-id percival`.
- Preserve `~/.percival` e `~/.nanobot` do operador. O Percival deste host
  e os containers `percival-mcp-*` / `percival-fase3` ficam fora da
  operação, salvo decisão explícita de Bill.
- No fim, remover o Engine pelo nome, apagar o arquivo da senha e deixar
  o HOME de ensaio fora do commit.

## Execução

### 1. Selecionar a candidata

- [ ] Registrar a release Percival anterior a partir da última ficha, a
  versão `X.Y.Z`, a tag `vX.Y.Z`, o SHA completo do produto em `main`, a
  revisão IaC e os percursos a oferecer. Confirmar que a nova tag de
  release e a tag do registry estão livres. Alinhar metadados e locks
  aplicáveis à versão antes de fixar o SHA.
- [ ] Rever o delta do produto e da IaC. Classificar impacto em
  configuração, auth, dados, migrações, binds, portas, requisitos de host
  e operações do instalador. Esse delta define provas extras na etapa 4:
  bind novo, ferramenta nova, recusa nova. Na `v0.2.2` isso foi `Work`,
  token MCP Docker e `create_project`. Reler nos SHAs escolhidos os
  contratos de runtime, estado, bundle e recuperação. Uma alteração de
  fontes após a seleção troca o SHA correspondente e reabre as
  verificações atingidas.
  [Runtime do produto](../../agent-runtime-contract.md) ·
  [Registro da instalação](../../../../positronic-bean-IaC/docs/installation-record.md) ·
  [Recuperação](../../../../positronic-bean-IaC/docs/recovery.md)
- [ ] Confirmar os destinos, identidades e permissões antes das operações
  externas. A sessão `gh` de ensaio (`bill-kopp-ai-dev`) pode ser só
  leitura em `positronic-apps`. O push git usa `github.com-pblabs`. O
  push Docker Hub usa a sessão `pbeanlabs` no host. O workflow observado
  na `v0.2.1` e na `v0.2.2` publica diretamente ao receber a tag e usa
  `GITHUB_TOKEN` para a release. O ambiente protegido devolveu 403. Conferir
  o workflow e a rota de publicação atuais e encaminhar a Bill qualquer
  acesso faltante.
- [ ] Registrar a aprovação B13 com a candidata, notas, limites,
  recuperação e operações de publicação que ela cobre. Um pedido para
  promover a versão cobre imagem, tag, README e ficha. A página do produto
  e o upgrade do Percival deste host exigem decisão própria.
  [B13](../../percival-governance.md#b13-release-authority) ·
  [Workflow do atestador](../../../../positronic-apps/.github/workflows/attest-bundle.yml) ·
  [Credenciais no Plano 10](../closed/10-2026-12-11-percival-user-machine-install.md#preparação-de-credenciais-e-identidade)

### 2. Construir e qualificar a imagem

- [ ] Construir o gateway em worktree limpa no SHA selecionado. Guardar o
  arquivo de transporte, SHA-256 do arquivo, image ID, labels OCI de origem,
  versão e revisão, plataforma e manifesto de build. O job Docker atual da
  CI guarda evidências e SBOM. Preserve também a imagem que será promovida.
  [CI do produto](../../../.github/workflows/ci.yml) ·
  [Build da imagem](../../../scripts/percival-docker-build.py)
- [ ] Registrar a CI do SHA exato, incluindo os gates de Python e as suítes
  de UI, KG ou MCP afetadas. Se a identidade atual não ler as Actions
  desse SHA, registrar o vão e correr os gates locais equivalentes. Produzir
  SBOM e triagem do scan da imagem exata conforme a política vigente.
  Exercitar versão, CLI, contrato de estado, startup e WebUI em ambiente
  descartável. Reusar evidências aplicáveis com a identidade original e a
  justificativa.
  [Smoke de instalação da imagem](../../../scripts/percival-install-smoke.py) ·
  [Reuso de evidência](../../../.agent/workflow.md) ·
  [Checklist de release](../../releasing.md)
- [ ] Com os resultados acima disponíveis e a publicação da imagem
  autorizada por Bill, conferir o SHA-256 do arquivo, recarregar a imagem,
  validar sua identidade e retaggear os mesmos bytes, sem rebuild. Publicar
  no Docker Hub e obter o digest do manifesto ou índice pelo registry.
  Registrar o image ID local em seu próprio campo.
- [ ] Fazer pull anônimo em cliente limpo com `DOCKER_CONFIG` vazio,
  `--platform linux/amd64` e `tag@sha256:…`. Conferir a plataforma, as
  labels, `nanobot --version` e o startup. Se falhar, manter a imagem como
  publicada com homologação pendente. Só o digest de índice ou manifesto
  homologado alimenta o bundle final.

### 3. Gerar o instalador

Na worktree limpa da IaC, defina `saida` como diretório absoluto da candidata e
`iac_sha` como o commit completo em uso. Prepare `candidate.json` em `saida`
com `product`, `version`, `product_revision`, `oci_reference` e `platform`
da imagem homologada. Gere uma vez e preserve os arquivos para publicação.
O ciclo de vida completo (instalação guiada, login, restart, upgrade e
recuperação) corre na etapa 4, sobre as URLs públicas.
[Formato da ficha de empacotamento](../../../../positronic-bean-IaC/docs/deployment-bundle-v2.md#packager)

```bash
python3 scripts/build_install_assets.py --check &&
  python3 scripts/build_install_assets.py --output-dir "$saida" &&
  python3 scripts/package_bundle.py pack \
  --card "$saida/candidate.json" --iac-revision "$iac_sha" \
  --output "$saida/percival-install-bundle.tar.gz"
```

- [ ] Conferir `bundle.json`, `release.json` e Compose renderizado. Gateway e
  CLI devem compartilhar referência OCI e plataforma. Conferir usuário
  efetivo, mounts, portas loopback e requisitos dos scripts no SHA escolhido.
  Rodar `bash -n`, ShellCheck, parser PowerShell e testes da IaC aplicáveis.
  Validar as recusas de hash, procedência e identidade com fixtures sem efeitos
  no estado. Calcular os hashes dos dois scripts, do bundle e do sidecar
  esperado e registrá-los nas instruções da candidata. Usar a matriz de hosts
  do Plano 10. Um `--inspect` local com o bundle empacotado confirma a
  identidade antes da tag.
  [Matriz do Plano 10](../closed/10-2026-12-11-percival-user-machine-install.md#fase-4--matriz-e-critérios-de-liberação)
- [ ] Exercitar Shell no macOS e PowerShell no Windows nos ambientes
  disponíveis. Registrar SO, shell, backend e a cobertura de paths,
  argumentos, locale e recusas. Em sessões de Docker Desktop disponíveis,
  comprovar exposição no loopback, binds e recuperação. Registrar emulação
  `linux/amd64` no Mac e backend Linux e políticas de execução no Windows.
  Registrar separadamente fixture, runner e host real. Lacunas de ambiente
  ficam explícitas na ficha e nas instruções. Corrigir falhas confirmadas
  de integridade, dados ou dos percursos oferecidos antes de publicar.

### 4. Publicar e ensaiar o percurso público

- [ ] Preparar `releases/vX.Y.Z/` no repositório de publicação com os dois
  scripts, o bundle e `INSTRUCTIONS.md`. Conferir que os hashes dos arquivos
  no commit coincidem com os da matriz. Registrar o campo `immutable` da
  release e o SHA completo da publicação. Usar o checkout SHA-256 e a
  revisão do workflow que serão usados na tag.
- [ ] Confirmar que a decisão B13 de Bill cobre a tag e os artefatos da versão.
  O push da tag pode publicar diretamente. Usar rascunho apenas se o
  fluxo vigente o suportar. Registrar run e tentativa. Conferir que a tag
  aponta para o commit selecionado e que o bundle foi atestado para o
  repositório, workflow e `refs/tags/vX.Y.Z` esperados. O sidecar é produzido
  pelo workflow. Correções de bytes já publicados usam nova versão, com as
  tags e URLs anteriores preservadas.
- [ ] Ler os digests da release pública e confrontar com o commit e a
  execução atestadora. Baixar os cinco arquivos por suas URLs versionadas
  em perfil limpo. Comparar os SHA-256 dos downloads e verificar a atestação
  com o sidecar, usando o caminho normal do instalador. Registrar download
  de cada arquivo e pull da imagem separadamente da instalação. Em caso de
  timeout, anotar a etapa, o prazo e a última evidência observada. Uma cópia
  em cache com o mesmo SHA-256 pode servir ao ensaio local. A aquisição
  pública fica pendente até ser comprovada pela URL.

```bash
gh api "repos/p-bean-labs/positronic-apps/releases/tags/$tag" \
  --jq '{tag_name, immutable, assets: [.assets[] | {name, digest, browser_download_url}]}'
```

Com o script já conferido, `tag=vX.Y.Z` e `version=X.Y.Z`, a inspeção Linux
em ambiente descartável usa os argumentos abaixo. O `installation-id` do
ensaio é `percival-release-check`. O comando do README usa `percival`. No
PowerShell, a opção correspondente é `-Inspect`.

```bash
bash ./install-percival.sh --inspect \
  --installation-id percival-release-check \
  --bundle-url "https://github.com/p-bean-labs/positronic-apps/releases/download/$tag/percival-install-bundle.tar.gz" \
  --repository p-bean-labs/positronic-apps \
  --signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml \
  --version "$version"
```

- [ ] Completar o percurso Linux com os bytes públicos, no Engine da
  seção [Engine descartável](#engine-descartável). Instalação limpa
  guiada, `--inspect`, prontidão, login na WebUI, bind real, persistência
  após restart, reexecução `--non-interactive` e as provas extras que o
  delta da etapa 1 exigir. Verificar `deployment.lock`, digest ativo e
  exclusividade do writer.
- [ ] Testar `--operation update` desde a release anterior suportada num
  segundo HOME e segundo Engine, com configuração, credencial e sessão
  descartáveis. Preserve a instalação limpa da candidata no primeiro
  fixture.
- [ ] Forçar a falha do swap com `SIGKILL` no *process group* do
  instalador depois de `writers=stopped` e `backup verified=yes`, e antes
  de regravar o lock. Matar só o processo pai deixa o filho terminar a
  troca. Seguir o runbook do writer residual: inspecionar
  `pblabs-installation-writer-v1` pelo id, provar `containers={}` e
  nenhum instalador vivo, remover esse id, conservar o claim. Correr
  `--operation recover`. Com estado compatível o resultado esperado é
  `result=recovered state=recovered`. Completar então o update. Uma
  segunda recuperação, com o deployment saudável no ar e sem tentativa,
  recusa. Para migrações, comprovar a restauração dos dados e a saúde da
  receita anterior.
  [Runbook do writer](../../../../positronic-bean-IaC/docs/preflight.md#runbook----intervening-on-a-residual-writer) ·
  [Recuperação](../../../../positronic-bean-IaC/docs/recovery.md)

### 5. Atualizar as referências e fechar a ficha

- [ ] Atualizar [Install no README](../../../README.md#install) e as notas ou
  guias Percival afetados com tag, referências OCI e SHA-256 conferidos,
  requisitos, instalação, upgrade, recuperação e limites por host. Copiar
  o comando publicado para fora dos checkouts e ensaiá-lo tal como
  escrito: conferir o SHA-256 e só então executar. Para o contrato atual,
  chamar Bash no Linux/macOS e o interpretador PowerShell demonstrado no
  Windows. Incluir `--installation-id percival`, `--bundle-url` da tag,
  `--repository`, `--signer-workflow` e `--version`. O `--inspect` de
  ensaio continua com `percival-release-check`.
- [ ] Se a página já anunciar o instalador e a atualização estiver
  autorizada, encaminhar a mesma ficha ao plano da página para a troca dos
  comandos e hashes. A ativação do download na página segue a decisão
  própria de Bill e a homologação exigida para cada alvo. Promover a
  versão nesta tarefa não autoriza essa troca.
  [Plano da página](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md#quando-o-diálogo-muda)
- [ ] Fechar a ficha no Plano 02 da IaC e incluir o link no registro abaixo.
  Registrar uma pendência por percurso incompleto com o impacto sobre o que
  pode ser anunciado. Validar links e coerência dos documentos com a ficha.

## Critério de saída

A tag `vX.Y.Z` entrega os scripts verificados e o bundle atestado, que aponta
para a imagem homologada do mesmo Percival pelo digest de índice ou
manifesto do registry. O caminho público Linux e a atualização e recuperação
aplicáveis têm evidência para a versão, obtida nas URLs públicas. README e
instruções apontam para os mesmos bytes e descrevem a cobertura real por host.
O campo `immutable` da release está registrado. A página do produto e o
Percival deste host só mudam com decisão própria de Bill.

## Modelo de ficha

Copie os campos para o Plano 02 da IaC e referencie a ficha no registro desta
tarefa. Reuse evidência pelo link original, com a justificativa de aplicabilidade.

```markdown
### vX.Y.Z — AAAA-MM-DD

- Seleção — release anterior, versão, SHAs completos do produto e da IaC, delta e classificação de estado. Provas extras que o delta exige.
- Build — CI do SHA ou gates locais e o vão de Actions, artefato promovido, SHA-256 do tar, image ID, digest de índice ou manifesto, SBOM, scan e triagem.
- Imagem pública — tag, digest do registry, plataforma, ambiente e resultado de pull/startup.
- Instalador — hashes dos scripts, do bundle e do sidecar, requisitos e matriz por host, com resultados e lacunas.
- Ciclo de vida — instalação, prontidão, login, restart, reexecução, provas do delta, upgrade desde a versão anterior e recuperação. Identificar os bytes públicos, os dois fixtures e o estado descartável usados.
- Publicação — decisão B13 e escopo (imagem, tag, README, ficha), commit SHA-256 da tag, run, `immutable`, tentativa e procedência do bundle.
- Aquisição pública — hashes dos cinco assets, origem, ambiente, verificação do sidecar e resultado de cada download. Registrar interrupções por etapa.
- Documentação — notas, comando do README ensaiado fora do checkout, commits e condição da página.
- Pendências — percursos em aberto, impacto e evidência que falta. Percival do host e página, quando permanecerem fora.
```

## Registro de execuções

- Candidata do Plano 14 · 2026-12-27. Evidência local de prontidão de CM e AK
  e ativação Compose registrada. Publicação e homologação pelo digest de
  registry aguardam decisão B13. [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#candidata-do-plano-14--2026-12-27)

- `v0.2.5` · 2026-12-26. Bill pediu a execução desta tarefa e a atualização do instalador. Produto da imagem `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188`, IaC `213c6c7da4609bedd1eb71d1a7d95b6866e0d72d`, imagem `docker.io/pbeanlabs/percival:0.2.5-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`. A tag aponta para `b17117c0c5285d95a67e44b3b2298b628fb5fd7748295d8789ed116db3f87958`; o [workflow](https://github.com/p-bean-labs/positronic-apps/actions/runs/51977271548) terminou com sucesso e a [release](https://github.com/p-bean-labs/positronic-apps/releases/tag/v0.2.5) informou `immutable: true`. Os cinco arquivos públicos e o digest da imagem foram conferidos; a atestação passou. Instalação, reexecução, atualização desde `v0.2.4` e recusa de recuperação com o deployment saudável foram homologadas em Linux descartável com os arquivos públicos. O comando Linux do README também foi executado por inteiro. Não houve troca de digest, então a interrupção no meio de um swap não era alcançável. Docker Desktop no macOS e Windows continua sem qualificação. `CVE-2026-60002` segue sem correção publicada e sem dispensa. A página do produto e o Percival deste host não foram alterados. [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v025--2026-12-26).
- `v0.2.3` · 2026-12-14. Bill autorizou a publicação da candidata exata e sua disposição dos achados de segurança, incluindo o crítico sem correção identificada. Produto `3b15a6fc8c7f6d6352a84c42b2b47c2c08c0d188`, IaC `1440e211e7f557fb6eb54fa67154debc2556bb4f`, imagem `docker.io/pbeanlabs/percival:0.2.3-3b15a6f@sha256:d890bc5d6cab4f73bbcb22f02ae740609ebf4d588beda93eba2b1296c8831c0d`. A tag aponta para `ff3ef46f44ed40fbf6b62a84e70c81b59c91a6e6609297c531dcf5290e2527c6`; o [workflow](https://github.com/p-bean-labs/positronic-apps/actions/runs/49438272301) terminou com sucesso e a [release](https://github.com/p-bean-labs/positronic-apps/releases/tag/v0.2.3) informou `immutable: false`. Os cinco arquivos públicos e o digest da imagem foram conferidos; a atestação passou. Instalação, reexecução, atualização e recuperação foram homologadas em Linux descartável com os arquivos públicos. O comando Linux do README também foi executado por inteiro. Docker Desktop no macOS e Windows continua sem qualificação. [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v023--2026-12-14).
- `v0.2.2` · 2026-12-14. Produto `4fd3fbf047f8b030f340f95dbe721b25f48c6a5d`, IaC `0a329ecbcefe7daabe08441a68c5b38fd816c89b`, imagem `docker.io/pbeanlabs/percival:0.2.2-4fd3fbf@sha256:0cf3c326969e4981d5daffcf8faf6eddf7fe44f87927620212030d5f4e21f6d3`. A decisão B13 cobriu a publicação desta versão; a tag `v0.2.1` não foi movida. Mac Apple Silicon e Windows 11 com Docker Desktop seguem sem sessão. A página do produto ficou de fora.
  [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v022--2026-12-14)
- `v0.2.1` · referência anterior à criação desta tarefa.
  [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v021--2026-12-13)
