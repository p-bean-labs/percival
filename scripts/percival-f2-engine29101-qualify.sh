#!/usr/bin/env bash
# Qualify Docker Engine 29.10.1 for the broker distribution matrix.
#
# Starts one labeled disposable dockerd and exercises the operations the broker
# depends on: identity, already-acquired images, binds and UID/GID, resource
# limits, the typed runtime controls, restart, and stop during an open stdio
# attach. It does not publish a port on the host and does not touch the
# operator's default Docker context.
set -euo pipefail

PIN="docker:29.10.1-dind@sha256:7cf9bd36769c77fbcdad6eb3d272dff7036ce951202b264ff24918e361d68671"
EXPECTED_SERVER="29.10.1"
NAME="percival-f2-engine29101-$$"
PARENT="${F2_QUALIFY_PARENT:-/tmp}"
WORK="$(mktemp -d "$PARENT/percival-f2-engine29101-XXXXXX")"
SOCKET_DIR="$WORK/sock"
APP_DIR="$WORK/app-data"
INNER=(docker --host "unix://$SOCKET_DIR/docker.sock")
EMPTY_CONFIG="$WORK/docker-config"

mkdir -p "$SOCKET_DIR" "$APP_DIR" "$EMPTY_CONFIG"
printf '{}\n' > "$EMPTY_CONFIG/config.json"
chmod 700 "$WORK" "$SOCKET_DIR" "$APP_DIR"

cleanup() {
  docker exec "$NAME" chmod -R a+rwx "$WORK" >/dev/null 2>&1 || true
  docker rm -f "$NAME" >/dev/null 2>&1 || true
  rm -rf "$WORK"
}
trap cleanup EXIT

echo "fixture=$NAME work=$WORK"
docker run -d --name "$NAME" --privileged \
  --label io.percival.fixture=engine-29.10.1-qualification \
  -v "$WORK:$WORK" \
  -e DOCKER_TLS_CERTDIR= \
  "$PIN" \
  dockerd --host="unix://$SOCKET_DIR/docker.sock" --host=unix:///var/run/docker.sock >/dev/null

for _ in $(seq 1 60); do
  if docker exec "$NAME" docker version --format '{{.Server.Version}}' >/dev/null 2>&1; then
    break
  fi
  sleep 1
done
docker exec "$NAME" chmod 0666 "$SOCKET_DIR/docker.sock" || {
  docker logs "$NAME" >&2 || true
  exit 1
}

client="$("${INNER[@]}" version --format '{{.Client.Version}}')"
server="$("${INNER[@]}" version --format '{{.Server.Version}}')"
echo "inner_client=$client inner_server=$server"
[[ "$server" == "$EXPECTED_SERVER" ]]

"${INNER[@]}" info --format 'server_version={{.ServerVersion}} ostype={{.OSType}} driver={{.Driver}} root={{.DockerRootDir}} id={{.ID}} security={{json .SecurityOptions}}'
"${INNER[@]}" info --format '{{.ServerVersion}}|{{.OSType}}|{{.Driver}}' | grep -q "^${EXPECTED_SERVER}|linux|"

# Anonymous acquisition into the disposable store, then reuse without a pull.
DOCKER_CONFIG="$EMPTY_CONFIG" "${INNER[@]}" pull alpine:3.20 >/dev/null
before="$("${INNER[@]}" images -q alpine:3.20)"
[[ -n "$before" ]]
DOCKER_CONFIG="$EMPTY_CONFIG" "${INNER[@]}" pull alpine:3.20 >/dev/null
after="$("${INNER[@]}" images -q alpine:3.20)"
[[ "$before" == "$after" ]]
if DOCKER_CONFIG="$EMPTY_CONFIG" "${INNER[@]}" run --rm --pull=never alpine:missing-f2 true >/dev/null 2>"$WORK/missing.txt"; then
  echo "missing image was accepted" >&2
  exit 1
fi
grep -q -E 'No such image|pull access denied|not found' "$WORK/missing.txt"

"${INNER[@]}" run --rm --pull=never -v "$APP_DIR:/data" alpine:3.20 chown 65532:65532 /data
container="percival-f2-controls"
"${INNER[@]}" rm -f "$container" >/dev/null 2>&1 || true
"${INNER[@]}" run -d --name "$container" -i --pull=never --init --read-only \
  --user 65532:65532 \
  --network=none --cap-drop=ALL --security-opt=no-new-privileges \
  --tmpfs /tmp:rw,noexec,nosuid,nodev,size=64m \
  --pids-limit=256 --memory=67108864 --memory-swap=67108864 \
  --mount "type=bind,src=$APP_DIR,dst=/data" \
  alpine:3.20 sh -c 'echo ok >/data/owned && exec cat' >/dev/null

"${INNER[@]}" inspect "$container" --format '{{json .}}' > "$WORK/inspect.json"
python3 - "$WORK/inspect.json" <<'PY'
import json, sys
raw = json.load(open(sys.argv[1]))
item = raw[0] if isinstance(raw, list) else raw
host = item["HostConfig"]
config = item["Config"]
assert item["State"]["Running"] is True
assert host["ReadonlyRootfs"] is True
assert host["Tmpfs"]["/tmp"] == "rw,noexec,nosuid,nodev,size=64m"
assert host["PidsLimit"] == 256
assert host["Memory"] == 67108864
assert host["MemorySwap"] == 67108864
assert host["Init"] is True
assert host["CapDrop"] == ["ALL"]
assert "no-new-privileges" in host["SecurityOpt"]
assert host["NetworkMode"] == "none"
assert host.get("PortBindings") in (None, {})
assert config["User"] == "65532:65532"
assert config["OpenStdin"] is True
assert config["Tty"] is False
assert config.get("Healthcheck") in (None, {})
binds = [mount for mount in item["Mounts"] if mount["Type"] == "bind"]
assert len(binds) == 1 and binds[0]["Destination"] == "/data"
print("controls=ok")
PY

owner="$("${INNER[@]}" exec "$container" stat -c '%u:%g' /data/owned)"
echo "bind_owner=$owner"
[[ "$owner" == "65532:65532" ]]

# Restart keeps the acquired image and the written bind.
"${INNER[@]}" restart "$container" >/dev/null
[[ "$("${INNER[@]}" inspect -f '{{.State.Running}}' "$container")" == "true" ]]
[[ "$("${INNER[@]}" exec "$container" cat /data/owned)" == "ok" ]]

# Stop while stdio is attached, the broker's call path.
exec 3<>"$WORK/hold"
"${INNER[@]}" attach --sig-proxy=false "$container" <&3 >/dev/null 2>&1 &
attach_pid=$!
sleep 0.5
"${INNER[@]}" stop --time 10 "$container" >/dev/null
wait "$attach_pid" || true
exec 3>&- 3<&-
status="$("${INNER[@]}" inspect -f '{{.State.Status}} {{.State.ExitCode}}' "$container")"
echo "stop_during_attach=$status"
[[ "$status" == "exited 0" || "$status" == "exited 137" || "$status" == "exited 143" ]]
"${INNER[@]}" rm -f "$container" >/dev/null
echo "qualification=ok engine=$EXPECTED_SERVER"
