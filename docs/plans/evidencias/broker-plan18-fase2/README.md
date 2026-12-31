# Candidata local do broker — Fase 2 do Plano 18

Construída em 2026-12-31 a partir do commit `183c53dedd261b26e0e081dbac718237426cc2d9`,
com árvore limpa. Não foi publicada. O pull anônimo não foi executado.

| Campo | Valor |
| --- | --- |
| Tag local | `percival-mcp-broker:plan18-fase2` |
| Versão OCI | `0.2.3-plan18-fase2` |
| Revisão | `183c53dedd261b26e0e081dbac718237426cc2d9` |
| Plataforma | `linux/amd64` |
| Manifesto OCI | `sha256:55e70618ac13cbe5a9f5356f944da3238a20138631274bed1a11f3d4bac519bd` |
| Configuração OCI | `sha256:12f8fc0fd848871769dad276aad607bd7be775249b637826648ece60e02116c6` |
| Base | `python:3.12-slim-trixie@sha256:aa943ce411423c7582288f18707ff66eddcbaeb510502d747a72aeb34f30d159` |
| Cliente Docker na imagem | 29.9.2, build `a82e528` |
| Usuário | `65532:65532` |
| Build | `docker build --provenance=false --sbom=false` |

O primeiro export com proveniência do BuildKit produziu um índice OCI cujo digest
mudou num rebuild em cache. A candidata retida desliga essa proveniência para que
o ID local seja o manifesto da plataforma. A configuração acima é a que o mesmo
export nomeou junto com esse manifesto.

O scan é Trivy 0.77.0, banco v2 de 2026-12-31T01:11:15Z, sem atualização na hora
do scan. Sobre o manifesto `55e70618…`: 0 CRITICAL, 72 HIGH, 164 MEDIUM, 94 LOW
e 23 UNKNOWN. Não há segredo nem misconfiguração no relatório. Os HIGH estão na
base Debian e em `stdlib` v1.26.10 do binário `docker`. Não há decisão de VEX
para esta candidata. Ela não está pronta para publicação só por ter sido
construída.

O SBOM é CycloneDX 1.7 gerado pelo mesmo Trivy, com 96 componentes, e nomeia o
manifesto acima. Não substitui um SBOM de release publicado.
