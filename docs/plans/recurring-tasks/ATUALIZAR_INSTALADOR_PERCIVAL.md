# Tarefa recorrente — Atualizar o instalador do Percival

Execute a cada nova versão do Percival destinada à distribuição Docker, inclusive
quando a mudança estiver apenas no agente. A referência da imagem muda e precisa
entrar no bundle da versão. Gere novamente os dois scripts a partir da revisão
selecionada da IaC e confirme seus hashes. Se as fontes forem idênticas, os
scripts podem conservar os mesmos bytes. Uma correção distribuída apenas no
instalador também usa uma versão nova. Durante o desenvolvimento, ensaie a
candidata localmente. A publicação depende da decisão de Bill para a versão.

O [Plano 10](../10-2026-12-11-percival-user-machine-install.md) entregou a
instalação Docker na máquina do usuário. O
[Plano 02 da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#aceite-e-registro-por-release)
mantém a ficha canônica de cada tag. Esta tarefa conduz o ciclo seguinte e
aponta para essa ficha. Mudanças no contrato do instalador entram primeiro no
plano de produto que as define, como o
[Plano 11 para token MCP Docker e `Work`](../11-2026-12-13-percival-broker-token-install.md).

## Contrato da distribuição

| Responsável | Artefato e referência |
| --- | --- |
| `p-bean-labs/percival` | Código e imagem do core. `project.version` de `pyproject.toml` é a autoridade da versão. Gateway e CLI usam a mesma imagem `linux/amd64` em `docker.io/pbeanlabs/percival`. |
| `p-bean-labs/positronic-bean-IaC` | Fontes dos dois scripts, empacotador do bundle schema 2, receita Compose, instalação, atualização e recuperação. O bundle registra os SHAs completos do produto e da IaC, além de versão, plataforma e referência OCI `tag@sha256:…`. |
| `p-bean-labs/positronic-apps` | Repositório público Git SHA-256. A tag imutável `vX.Y.Z` identifica o commit de publicação. O workflow `.github/workflows/attest-bundle.yml` atesta o bundle em `refs/tags/vX.Y.Z`. |

A release entrega `install-percival.sh` para Bash no Linux e macOS,
`install-percival.ps1` para PowerShell no Windows, `percival-install-bundle.tar.gz`,
`percival-install-bundle.tar.gz.attestation.jsonl` e `INSTRUCTIONS.md`. Os
comandos públicos baixam da URL da tag, conferem o SHA-256 do script e só então
o executam. O instalador verifica a procedência do bundle antes de puxar a imagem.
[Contrato do bundle](../../../../positronic-bean-IaC/docs/deployment-bundle-v2.md) ·
[Destinos de publicação](../../releasing.md#docker-image-and-installation-bundle-registry)

## Referência inicial — `v0.2.1`

A versão foi publicada em 13/12/2026. A imagem `0.2.1-51c3375` passou por pull
anônimo. A ativação, o login na WebUI, a persistência, o restart e a reexecução
foram demonstrados em Engine Linux descartável. A recuperação ensaiada usou
a imagem publicada e outra candidata da mesma versão. A homologação com
Docker Desktop em Mac Apple Silicon e Windows 11 x64 ficou aberta. As próximas
execuções conferem a última release Percival publicada e usam a ficha dessa
versão para selecionar a origem do upgrade.
[Ficha da `v0.2.1` na IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v021--2026-12-13) ·
[Fechamento Linux no Plano 10](../10-2026-12-11-percival-user-machine-install.md#fechamento-no-linux--recuperação-percurso-público-e-triagem--2026-12-13)

O comando Bash do README da `v0.2.1` chama `sh` e omite argumentos que o
asset exige. A cópia local que coincide com o SHA-256 publicado devolveu
erro de argumentos ao ser chamada com Bash sem parâmetros. Use esse caso
para validar os comandos da próxima release, fora dos checkouts.
[Comandos da `v0.2.1`](../../../README.md#2-install-percival)

## Execução

### 1. Selecionar a candidata

- [ ] Registrar a release Percival anterior, `X.Y.Z`, a tag `vX.Y.Z`, o SHA
  completo do produto em `main`, a revisão IaC e os percursos a oferecer.
  Confirmar que a nova tag de release e a tag do registry estão livres.
  Alinhar metadados e locks aplicáveis à versão antes de fixar o SHA.
- [ ] Rever o delta do produto e da IaC. Classificar impacto em configuração,
  auth, dados, migrações, binds, portas, requisitos de host e operações do
  instalador. Reler nos SHAs escolhidos os contratos de runtime, estado,
  bundle e recuperação. Uma alteração de fontes após a seleção troca o SHA
  correspondente e reabre as verificações atingidas.
  [Runtime do produto](../../agent-runtime-contract.md) ·
  [Registro da instalação](../../../../positronic-bean-IaC/docs/installation-record.md) ·
  [Recuperação](../../../../positronic-bean-IaC/docs/recovery.md)
- [ ] Confirmar os destinos, identidades e permissões antes das operações
  externas. O workflow observado na `v0.2.1` publica diretamente ao receber
  a tag e usa `GITHUB_TOKEN` para a release. Naquele ciclo o ambiente protegido
  retornou 403 e o push Docker Hub ocorreu pela sessão `pbeanlabs` no host de
  ensaio. Conferir o workflow e a rota de publicação atuais e encaminhar a
  Bill qualquer acesso faltante. Registrar a aprovação B13 com a candidata,
  notas, limites, recuperação e operações de publicação que ela cobre.
  [B13](../../percival-governance.md#b13-release-authority) ·
  [Workflow do atestador](../../../../positronic-apps/.github/workflows/attest-bundle.yml) ·
  [Credenciais no Plano 10](../10-2026-12-11-percival-user-machine-install.md#preparação-de-credenciais-e-identidade)

### 2. Construir e qualificar a imagem

- [ ] Construir o gateway em worktree limpa no SHA selecionado. Guardar o
  arquivo de transporte, SHA-256 do arquivo, image ID, labels OCI de origem,
  versão e revisão, plataforma e manifesto de build. O job Docker atual da
  CI guarda evidências e SBOM. Preserve também a imagem que será promovida.
  [CI do produto](../../../.github/workflows/ci.yml) ·
  [Build da imagem](../../../scripts/percival-docker-build.py)
- [ ] Registrar a CI do SHA exato, incluindo os gates de Python e as suítes
  de UI, KG ou MCP afetadas. Produzir SBOM e triagem do scan da imagem exata
  conforme a política vigente. Exercitar versão, CLI, contrato de estado,
  startup e WebUI em ambiente descartável. Reusar evidências aplicáveis
  com a identidade original e a justificativa.
  [Smoke de instalação da imagem](../../../scripts/percival-install-smoke.py) ·
  [Reuso de evidência](../../../.agent/workflow.md) ·
  [Checklist de release](../../releasing.md)
- [ ] Com os resultados acima disponíveis e a publicação da imagem autorizada
  por Bill, conferir o SHA-256 do arquivo, recarregar a imagem, validar sua
  identidade e retaggear os mesmos bytes, sem rebuild. Publicar no
  Docker Hub e obter o digest do manifesto ou índice pelo registry.
  Registrar o image ID local em seu próprio campo.
- [ ] Fazer pull anônimo em cliente limpo com `DOCKER_CONFIG` vazio,
  `--platform linux/amd64` e `tag@sha256:…`. Conferir a plataforma, as labels,
  `nanobot --version` e o startup. Se falhar, manter a imagem como publicada
  com homologação pendente. Só o digest homologado alimenta o bundle final.

### 3. Gerar o instalador e ensaiar o ciclo de vida

Na worktree limpa da IaC, defina `saida` como diretório absoluto da candidata e
`iac_sha` como o commit completo em uso. Prepare `candidate.json` em `saida`
com `product`, `version`, `product_revision`, `oci_reference` e `platform`
da imagem homologada. Gere uma vez e preserve os arquivos para publicação.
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
  no estado. Calcular os hashes dos dois scripts e do bundle e registrá-los nas
  instruções da candidata. Usar a matriz de hosts do Plano 10. A verificação
  pela atestação da tag e pelas URLs públicas entra na etapa 4.
  [Matriz do Plano 10](../10-2026-12-11-percival-user-machine-install.md#fase-4--matriz-e-critérios-de-liberação)
- [ ] Em Linux x86-64, usar HOME e Engine descartáveis com os requisitos da
  candidata. Na `v0.2.1`, o instalador exige Engine `>= 28.0.0` e backend
  Linux. O fixture padrão de Engine `27.5.1` serve a outras provas, como a do
  broker. Usar um Engine elegível para a instalação completa e verificar
  o endpoint e o ID antes de qualquer mutação.
  [Receita de distribuição](../../../../positronic-bean-IaC/docs/deployment-bundle-v2.md#payload-files)
- [ ] Ensaiar instalação limpa guiada e por flags, `--inspect`, prontidão e
  login na WebUI, bind real, persistência após restart e reexecução. Testar
  `--operation update` desde a release anterior suportada, com configuração,
  credencial e sessão descartáveis. Verificar `deployment.lock`, digest ativo
  e exclusividade do writer. Forçar em ensaio uma falha após parar os writers
  e comprovar rollback, backup verificado e recuperação quando aplicável.
  Para migrações, comprovar a restauração dos dados e a saúde da receita
  anterior. Preserve `~/.percival` e mantenha `~/.nanobot` fora da operação.
- [ ] Exercitar Shell no macOS e PowerShell no Windows nos ambientes
  disponíveis. Registrar SO, shell, backend e a cobertura de paths,
  argumentos, locale e recusas. Em sessões de Docker Desktop disponíveis,
  comprovar exposição no loopback, binds e recuperação. Registrar emulação
  `linux/amd64` no Mac e backend Linux e políticas de execução no Windows.
  Registrar separadamente fixture, runner e host real. Lacunas de ambiente
  ficam explícitas na ficha e nas instruções. Corrigir falhas confirmadas
  de integridade, dados ou dos percursos oferecidos antes de publicar.

### 4. Publicar e verificar os mesmos artefatos

- [ ] Preparar `releases/vX.Y.Z/` no repositório de publicação com os dois
  scripts, o bundle e `INSTRUCTIONS.md`. Conferir que os hashes dos arquivos
  no commit coincidem com os da matriz. Confirmar a política de imutabilidade
  e registrar o SHA completo da publicação. Usar o checkout SHA-256 e a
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
  offline com o sidecar, usando o caminho normal do instalador. Rodar
  `--inspect` e completar o percurso Linux com o comando público em ambiente
  descartável. Registrar download de cada arquivo e pull da imagem
  separadamente da instalação, da saúde e da recuperação. Em caso de timeout,
  anotar a etapa, o prazo e a última evidência observada. Uma cópia em cache
  com o mesmo SHA-256 pode servir ao ensaio local. A aquisição pública fica
  pendente até ser comprovada pela URL.

```bash
gh api "repos/p-bean-labs/positronic-apps/releases/tags/$tag" \
  --jq '{tag_name, immutable, assets: [.assets[] | {name, digest, browser_download_url}]}'
```

Com o script já conferido, `tag=vX.Y.Z` e `version=X.Y.Z`, a inspeção Linux
em ambiente descartável usa os argumentos abaixo. No PowerShell, a opção
correspondente é `-Inspect`.

```bash
bash ./install-percival.sh --inspect \
  --installation-id percival-release-check \
  --bundle-url "https://github.com/p-bean-labs/positronic-apps/releases/download/$tag/percival-install-bundle.tar.gz" \
  --repository p-bean-labs/positronic-apps \
  --signer-workflow p-bean-labs/positronic-apps/.github/workflows/attest-bundle.yml \
  --version "$version"
```

### 5. Atualizar as referências e fechar a ficha

- [ ] Atualizar [Install no README](../../../README.md#install) e as notas ou
  guias Percival afetados com tag, referências OCI e SHA-256 conferidos,
  requisitos, instalação, upgrade, recuperação e limites por host. Ensaiar
  o comando publicado tal como escrito. Para o contrato atual, chamar Bash
  no Linux/macOS e o interpretador PowerShell demonstrado no Windows.
  Incluir `--installation-id`, `--bundle-url` da tag, `--repository`,
  `--signer-workflow` e `--version` quando exigidos pelo asset. Preservar o
  resultado do check de hash como condição para executar o script.
- [ ] Se a página já anunciar o instalador e a atualização estiver
  autorizada, encaminhar a mesma ficha ao plano da página para a troca dos
  comandos e hashes. A ativação do download na página segue a decisão
  própria de Bill e a homologação exigida para cada alvo.
  [Plano da página](../../../../pblabs-landing-pages/docs/plans/percival-publicar-comando.md#quando-o-diálogo-muda)
- [ ] Fechar a ficha no Plano 02 da IaC e incluir o link no registro abaixo.
  Registrar uma pendência por percurso incompleto com o impacto sobre o que
  pode ser anunciado. Validar links e coerência dos documentos com a ficha.

## Critério de saída

A tag imutável entrega os scripts verificados e o bundle atestado, que aponta
para a imagem homologada do mesmo Percival. O caminho público Linux e a
atualização e recuperação aplicáveis têm evidência para a versão. README e
instruções apontam para os mesmos bytes e descrevem a cobertura real por host.

## Modelo de ficha

Copie os campos para o Plano 02 da IaC e referencie a ficha no registro desta
tarefa. Reuse evidência pelo link original, com a justificativa de aplicabilidade.

```markdown
### vX.Y.Z — AAAA-MM-DD

- Seleção — release anterior, versão, SHAs completos do produto e da IaC, delta e classificação de estado.
- Build — CI do SHA, artefato promovido, SHA-256 do tar, image ID, manifesto, SBOM, scan e triagem.
- Imagem pública — tag, digest do registry, plataforma, ambiente e resultado de pull/startup.
- Instalador — hashes dos scripts e do bundle, requisitos e matriz por host, com resultados e lacunas.
- Ciclo de vida — instalação, prontidão, login, restart, reexecução, upgrade desde a versão anterior e recuperação. Identificar os bytes e o estado descartável usados.
- Publicação — decisão B13 e escopo, commit SHA-256 da tag, run, tentativa e procedência do bundle.
- Aquisição pública — hashes dos cinco assets, origem, ambiente, verificação do sidecar e resultado de cada download. Registrar interrupções por etapa.
- Documentação — notas, comandos testados, commits e condição da página.
- Pendências — percursos em aberto, impacto e evidência que falta.
```

## Registro de execuções

- `v0.2.2` · 2026-12-14. Produto `4fd3fbf047f8b030f340f95dbe721b25f48c6a5d`, IaC `0a329ecbcefe7daabe08441a68c5b38fd816c89b`, imagem `docker.io/pbeanlabs/percival:0.2.2-4fd3fbf@sha256:0cf3c326969e4981d5daffcf8faf6eddf7fe44f87927620212030d5f4e21f6d3`. A decisão B13 cobriu a publicação desta versão; a tag `v0.2.1` não foi movida. Mac Apple Silicon e Windows 11 com Docker Desktop seguem sem sessão. A página do produto ficou de fora.
  [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v022--2026-12-14)
- `v0.2.1` · referência anterior à criação desta tarefa.
  [Ficha canônica da IaC](../../../../positronic-bean-IaC/docs/plans/02-percival-instalacao-maquina-usuario.md#ficha--tag-v021--2026-12-13)
