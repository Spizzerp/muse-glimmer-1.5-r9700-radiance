#!/usr/bin/env bash
# Starts radiance serving a Glimmer file for an experiment: container `radiance-glimmer`, port 18993, loopback only.
# Used by exp.sh, betterbench.sh, run_calib.sh, run_kld.sh and mix.py. Stop it with `docker stop -t 60 radiance-glimmer`.
# GL_IMAGE   image (default radiance-glimmer-r9700:0.1.0)      MODELS  directory of .rad files (default ~/models/radiance)
# GL_FILE    model file in $MODELS (default the official small-trunk file)
# GL_SEQS, GL_CTX   requests at once, context (4, 200000)
# GL_SPEC    drafting lines (indented 4 spaces, \n between them); default `num-speculative-tokens: 15`
# GL_EXTRA   extra YAML lines for the model entry (indented 4 spaces, \n between them)
# GL_DOCKER_ARGS  extra docker options
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
file="${GL_FILE:-muse-glimmer-1.5-30b-iq4rs-dfu4.rad}"; models="${MODELS:-$HOME/models/radiance}"
name=radiance-glimmer; port=18993
[[ -f "$models/$file" ]] || { echo "no such model file: $models/$file" >&2; exit 1; }
spec="$(printf '%b' "${GL_SPEC:-    num-speculative-tokens: 15}")"
extra="$(printf '%b' "${GL_EXTRA:-}")"
cfg="$here/radiance-glimmer.generated.yaml"
cat >"$cfg" <<YAML
server:
  host: 127.0.0.1
  port: $port
memory:
  gpu-headroom-mib: 768
models:
  glimmer:
    aliases: [muse-glimmer-1.5, muse15]
    model: /models/$file
    tp: 1
    max-num-seqs: ${GL_SEQS:-4}
    max-model-len: ${GL_CTX:-200000}
    kv-cache-dtype: i8
$spec
$extra
YAML
docker rm -f "$name" >/dev/null 2>&1 || true
for _ in $(seq 1 100); do docker container inspect "$name" >/dev/null 2>&1 || break; sleep 0.2; done
exec docker run -d --name "$name" --network host --init \
  -v /sys:/sys:ro --device /dev/kfd --device /dev/dri \
  --security-opt "seccomp=$here/../seccomp-radiance.json" \
  -v "$models:/models:ro" -v "$cfg:/etc/radiance/radiance.yaml:ro" \
  ${GL_DOCKER_ARGS:-} \
  "${GL_IMAGE:-radiance-glimmer-r9700:0.1.0}" --config /etc/radiance/radiance.yaml
