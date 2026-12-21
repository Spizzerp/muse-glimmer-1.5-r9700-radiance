#!/usr/bin/env bash
# Starts radiance serving Muse Glimmer 1.5 30B on one Radeon AI PRO R9700 with the settings measured in this
# repository. An OpenAI-compatible server on 127.0.0.1:$PORT, model id `glimmer`.
# usage: ./run.sh [official|official-4bit|obliterated]
#   official       Meta's release: small trunk (3-bit MLPs, 4-bit o_proj; file made by tools/, see docs/CONVERT.md),
#                  our 4-bit drafter, block verification of the drafted chain
#   official-4bit  the same with the 4-bit trunk of Danielkgr's conversion (closer to the 8-bit model, 8% slower)
#   obliterated    the OBLITERATUS edit: its 88 edited weights re-quantised against Hessians recorded here
# Settings (environment):
#   IMAGE   radiance image (default radiance-glimmer-r9700:0.1.0, built by ./build.sh)
#   MODELS  directory holding the .rad files (default ~/models/radiance)
#   FILE    model file in $MODELS (default depends on the preset)
#   PORT    default 18994            NAME  container name, default glimmer-radiance
#   SEQS    requests at once, default 4          CTX  tokens a conversation, default 200000
#   REASONING  none | low | medium | high | xhigh as the server's default (the model's own default is xhigh)
# Stop it with: docker stop -t 60 $NAME
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
preset="${1:-official}"; verify=""
case "$preset" in
  official)      file=muse-glimmer-1.5-30b-iq4rs-dfu4.rad;          verify="    draft-verify: block" ;;
  official-4bit) file=muse-glimmer-1.5-30b-iq4r-danielkgr-dfu4.rad; verify="    draft-verify: block" ;;
  obliterated)   file=muse-glimmer-1.5-30b-obliterated-iq4r.rad ;;
  *) echo "usage: run.sh official|official-4bit|obliterated" >&2; exit 2 ;;
esac
image="${IMAGE:-radiance-glimmer-r9700:0.1.0}"; models="${MODELS:-$HOME/models/radiance}"; file="${FILE:-$file}"
port="${PORT:-18994}"; name="${NAME:-glimmer-radiance}"
[[ -f "$models/$file" ]] || { echo "no such model file: $models/$file (docs/CONVERT.md says how to make it)" >&2; exit 1; }
reasoning=""; [[ -n "${REASONING:-}" ]] && reasoning="    reasoning-effort: $REASONING"
cfg="$here/$name.generated.yaml"
cat >"$cfg" <<YAML
server:
  host: 127.0.0.1
  port: $port
memory:
  gpu-headroom-mib: 768
models:
  glimmer:
    aliases: [muse-glimmer-1.5]
    model: /models/$file
    tp: 1
    max-num-seqs: ${SEQS:-4}
    max-model-len: ${CTX:-200000}
    kv-cache-dtype: i8
    num-speculative-tokens: 15
$verify
$reasoning
YAML
docker rm -f "$name" >/dev/null 2>&1 || true
exec docker run -d --name "$name" --network host --init \
  -v /sys:/sys:ro --device /dev/kfd --device /dev/dri \
  --security-opt "seccomp=$here/seccomp-radiance.json" \
  -v "$models:/models:ro" -v "$cfg:/etc/radiance/radiance.yaml:ro" \
  -e RADIANCE_AQL_CHAIN=0 \
  "$image" --config /etc/radiance/radiance.yaml
