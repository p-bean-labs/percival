# Percival 16 — Provisionar as dependências das skills na imagem Docker

**Data** 2026-12-27 · **Estado** proposto · **Alvo inicial** imagem Linux x86-64

Resolver as dependências ausentes de `weather`, `tmux`, `github` e `summarize` de acordo com o
perfil da imagem. O catálogo deve orientar a instalação de modo compatível com o ambiente do
gateway. A baseline da distribuição 0.2.5 tem os quatro CLIs ausentes e a WebUI oferece comandos de
pacote incompatíveis com a raiz somente leitura.
[Issue confirmada](../issues/2026-12-27-skills-dependencias-cli-ausentes-imagem-docker.md) ·
[Ordem de execução](14-2026-12-27-percival-inicializacao-memoria-nativa.md#ordem-de-execução)

## Fase 1 — Dependências da imagem e verificação

- [ ] **1.1 · Provisionar os três CLIs do Debian.** Confirmar `curl`, `tmux` e `gh` no snapshot que
  o stage `runtime` usa. Instalar no stage final e provar os comandos realmente usados nas
  skills. Somente incluir dependências adicionais que os fluxos executem. Se a versão Debian de
  um CLI não atender a um fluxo suportado, registrar o comando incompatível e qualificar uma
  origem pinada com a revisão de proveniência aplicável. O `gh` do host continua responsável
  pela atestação do instalador. [Dockerfile](../../Dockerfile) ·
  [Pré-requisitos da instalação](../../README.md#dependencies)
- [ ] **1.2 · Verificar o contrato no runtime.** Usar o carregador para verificar os requisitos
  declarados das skills que a imagem anuncia como suportadas. Aplicar a checagem na imagem final
  com o usuário, `PATH` e dependências efetivos. Modelar explicitamente as indisponibilidades
  previstas no perfil. Demonstrar que a remoção de um executável suportado reprova a checagem.
  Preservar execução sem root, raiz somente leitura e `/tmp` gravável para uso temporário.
  [Carregador de skills](../../nanobot/agent/skills.py) · [Compose](../../docker-compose.yml)

## Fase 2 — Qualificar summarize no Linux

- [ ] **2.1 · Medir a opção upstream.** Montar artefato experimental com `@steipete/summarize` e a
  árvore de dependências fixados, usando Node.js 24 ou superior conforme a versão selecionada.
  Verificar versão, extração de arquivo local sintético e resumo com um provedor de teste. Medir
  impacto na imagem, incluir dependências de mídia apenas para os fluxos oferecidos e levantar
  avisos de licença, SBOM e scan do candidato.
  [Documentação upstream](https://summarize.sh/docs/install.html)
- [ ] **2.2 · Registrar o alcance da skill.** Recomendar incluir o CLI se o caso mínimo de extração
  e resumo passar e Bill aceitar o impacto medido. Se a inclusão for adiada, mostrar
  explicitamente a indisponibilidade no perfil Docker e registrar a funcionalidade pendente. A
  decisão sobre summarize pode ser tomada separadamente da entrega dos três CLIs do Debian. A
  disponibilidade exibida deve vir da configuração efetiva e das checagens do gateway.

## Fase 3 — Catálogo e orientação de credenciais

- [ ] **3.1 · Ajustar a API e a WebUI.** Usar a política efetiva de instalação do gateway
  selecionado para sinalizar “requer uma imagem do gateway com este executável” nas instalações
  Docker de dependências fixas. Suprimir os comandos de pacote que o perfil não suporta. Manter
  as opções aplicáveis em instalação nativa. Tratar o sinal como extensão compatível e testar a
  ausência dessa informação em hosts anteriores.
  [API de skills](../../nanobot/webui/skills_api.py) ·
  [Catálogo](../../webui/src/components/settings/SkillsCatalogSettings.tsx) ·
  [Compatibilidade WebUI](../../.agent/review-guide.md)
- [ ] **3.2 · Documentar o acesso necessário.** Distinguir a presença do CLI das credenciais
  exigidas por `gh` e, se qualificado, pelo provedor de resumo. Usar credencial de teste
  dedicada com permissões mínimas para o smoke. Habilitar o uso das credenciais pelo mecanismo
  suportado no gateway, com escopo explícito e sem gravar segredos em builds, documentação ou
  logs. Orientar as rotas suportadas em [Skills na WebUI](../use/webui.md#skills).

## Fase 4 — Aceite e evidência

- [ ] Validar disponibilidade, versão e execução de `curl`, `tmux` e `gh` no runtime da candidata.
  Exercitar consulta meteorológica de leitura, sessão tmux descartável com socket privado em
  `/tmp` e chamada autenticada de leitura com `gh`. Registrar o estado e as provas da decisão
  sobre summarize.
- [ ] Exercitar API e Catálogo para skill disponível, binário ausente e instalação nativa. Testar a
  apresentação com gateway anterior e após troca de host. Rodar os testes afetados de
  [carregamento](../../tests/agent/test_skills_loader.py),
  [API](../../tests/webui/test_skills_api.py) e
  [WebUI](../../webui/src/tests/app-layout.test.tsx).
- [ ] Registrar os pacotes e as versões resolvidas, SHA, digest, plataforma, SBOM e scan da imagem.
  Se a candidata for integrada às outras entregas, anexar a evidência ao registro compartilhado
  e repetir apenas os checks afetados.
  [Evidência da candidata](14-2026-12-27-percival-inicializacao-memoria-nativa.md#fase-3--aceite-e-evidência)
  · [Governança de release](../percival-governance.md#b13-release-authority)
