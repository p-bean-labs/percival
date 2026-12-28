# Summarize no Linux

Ensaio local para o [Plano 16](../../../docs/plans/16-2026-12-27-percival-dependencias-skills-docker.md).
Execute na raiz do repositório. A primeira linha pode ser dispensada quando
a imagem local da Fase 1 já estiver disponível.

```bash
docker build --platform linux/amd64 -t percival-plan16-phase1:local .
docker build --platform linux/amd64 -t percival-plan16-summarize:local scripts/experiments/summarize

smoke=(docker run --rm -i --read-only --user 1000:1000 --cap-drop ALL
       --security-opt no-new-privileges:true --tmpfs /tmp:rw,noexec,nosuid,nodev,mode=1777
       -e HOME=/tmp --entrypoint python)
"${smoke[@]}" --network none percival-plan16-summarize:local - < scripts/experiments/summarize/smoke.py
"${smoke[@]}" percival-plan16-summarize:local - --captions < scripts/experiments/summarize/smoke.py

docker image inspect percival-plan16-{phase1,summarize}:local --format '{{.Id}} {{.Os}}/{{.Architecture}} {{.Size}}'
evidence=$(mktemp -d)
for variant in phase1 summarize; do
  trivy image --image-src docker --scanners vuln,license --license-full \
    --format json --output "$evidence/$variant-scan.json" "percival-plan16-$variant:local"
done
trivy image --image-src docker --format cyclonedx \
  --output "$evidence/summarize-sbom.cdx.json" percival-plan16-summarize:local
```

O teste do PDF gera o próprio documento. O teste de legendas usa um vídeo
público de fala e exige que o CLI identifique uma trilha de legendas como fonte.
O adaptador de PDF aceita somente a chamada de conversão usada pelo upstream
e executa o MarkItDown empacotado. A imagem inclui os avisos que acompanham
os pacotes npm e as wheels Python, além do arquivo de licença do Node.
