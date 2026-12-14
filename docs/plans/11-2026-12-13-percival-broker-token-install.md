# Percival 11 — Recusar token MCP Docker incompatível na instalação

**Data** 2026-12-13 · **Estado** aberto

**Origem** Instalação no host com o instalador publicado da tag `v0.2.1`, adotando `~/.percival`. O gateway subiu saudável e a WebUI recusou o broker com `token-permissions`: "Broker token owner, group or mode does not match this gateway."

## O que foi observado

| Fato | Valor |
| --- | --- |
| Instalador | `install-percival.sh` da tag `v0.2.1`, SHA-256 `9ce9a51f83a79b831f0e4624dd8f24296906f69d4fc8591711ec4046d81c4518` |
| Comando | `--non-interactive --adopt-state --installation-id host-percival --version 0.2.1` |
| Resultado | `result=activated state=healthy`, `credential=usable`, `init=sync config=preserved` |
| Imagem | `docker.io/pbeanlabs/percival:0.2.1-51c3375`, manifesto `sha256:b189697084adc39aa55fc92fd0b9608f1fb128e21e4635c7b2b4cbcc982f423f` |
| Token | `~/.percival/mcp-docker/broker-token`, modo `0640`, uid `1000`, gid `1999` |
| Gateway | `percival-nanobot-gateway-1`, uid `1000`, gid `1000`. `PERCIVAL_BROKER_TOKEN_GID` não está definido, então o cliente usa `65532` |
| Configuração e senha | `config.json` e `auth/verifier.json` ficaram com a data e o tamanho de antes |

A regra está em `nanobot/mcp_docker/client.py`. O arquivo precisa ser legível pelo dono, sem escrita de grupo e sem acesso para outros. Se o modo concede leitura ao grupo, o gid tem de ser o de `PERCIVAL_BROKER_TOKEN_GID`. Um arquivo `0600` do uid do gateway passa. O arquivo adotado tem leitura de grupo e o grupo `1999`, então a leitura falha antes de qualquer contato com o broker.

O instalador não chama essa regra. A etapa de estado preserva a configuração e a credencial e não inspeciona `mcp-docker/broker-token`. `nanobot mcp-docker doctor` também não serve como prova de instalação: ele chama a saúde do broker, e o Compose de distribuição não sobe o broker.

## Decisão

Quando o token existir, a etapa protegida de estado executa só a leitura de permissão que o gateway já faz, com o usuário do gateway e o bind do estado. Se a leitura falhar, a instalação para antes de subir o gateway e antes de `result=activated`. Nada no instalador altera dono, grupo, modo ou conteúdo do token.

A ausência do arquivo não é falha. Uma instalação nova, sem `mcp-docker/broker-token`, continua até o gateway. A falha de transporte do broker, com um token de permissão válida, também fica fora desta recusa: o broker não faz parte do Compose publicado.

A tag `v0.2.1` não se move. Os bytes publicados continuam sem esta checagem até uma release nova.

## Fora deste plano

- Regravar, girar ou ajustar o token que já está em `~/.percival` neste host.
- Subir, reconciliar ou remover os contêineres `percival-mcp-*` e `percival-fase3`.
- Fazer o instalador criar o grupo `65532` ou exportar `PERCIVAL_BROKER_TOKEN_GID`.
- Tratar a ausência do broker como falha de instalação.
- Mover a tag `v0.2.1` ou republicar os artefatos dessa tag.

## Tarefas

- [ ] **Produto.** Expor uma saída estável da leitura já implementada em `BrokerClient.token()`, sem abrir o broker e sem escrever o arquivo. A saída nomeia o motivo `token-permissions` quando a regra falha, e distingue arquivo ausente de arquivo ilegível. O teste cobre `0600` aceito, `0640` com o gid configurado aceito, e `0640` com outro gid recusado antes de qualquer rede.
- [ ] **IaC.** Na etapa de estado, depois da prova do bind e antes da credencial e do gateway, rodar essa leitura no container de uso único da imagem pinada, com o usuário do Compose. Arquivo ausente segue a instalação. `token-permissions` e arquivo ilegível recusam com estágio identificável e uma ação que manda reconciliar o token por fora. O instalador não muda o arquivo.
- [ ] **Prova.** Um ensaio com estado adotado e token `0640` num gid que não é o do gateway termina em `result=refused`, sem gateway e sem alteração do arquivo. Um estado adotado sem o arquivo, e outro com token `0600` do uid do gateway, continuam até a ativação quando o restante da etapa passa.
- [ ] **Registro.** Documentar a recusa ao lado do contrato de estado da instalação. O README do produto só muda quando a release que contém a checagem existir. Até lá, a página de instalação não promete essa proteção.

## Repositórios

| Peça | Onde |
| --- | --- |
| Regra do token | `nanobot/mcp_docker/client.py` |
| Etapa de estado | `positronic-bean-IaC/scripts/installation_record.py` |
| Assets publicados | gerados de novo a partir dessa etapa; a tag `v0.2.1` permanece |
