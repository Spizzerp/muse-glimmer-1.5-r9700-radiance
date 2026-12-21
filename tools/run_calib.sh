#!/usr/bin/env bash
# Record every linear's input Hessian over a corpus on a served file (radiance calib-corpus mode; the server exits
# when the corpus is through). usage: run_calib.sh MODEL_FILE CORPUS.jsonl OUT_DIR [LO:HI layers]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"; file="$1"; corpus="$(realpath "$2")"; out="$(realpath -m "$3")"; layers="${4:-}"
mkdir -p "$out"
extra="    calib-corpus: /calib-in/$(basename "$corpus")\n    calib-dir: /calib-out"
[[ -z "$layers" ]] || extra="$extra\n    calib-layers: \"$layers\""
GL_FILE="$file" GL_SEQS="${GL_SEQS:-4}" GL_CTX="${GL_CTX:-32768}" GL_SPEC='    num-speculative-tokens: 0' GL_EXTRA="$extra" \
  GL_IMAGE="${GL_IMAGE:-radiance-glimmer-r9700:0.1.0}" \
  GL_DOCKER_ARGS="-e RADIANCE_AQL_CHAIN=0 -v $(dirname "$corpus"):/calib-in:ro -v $out:/calib-out" "$here/serve_exp.sh" >/dev/null
docker wait radiance-glimmer >/dev/null
docker logs radiance-glimmer 2>&1 | grep -E "calib|^E |^W " | cut -c1-220 | tail -${TAIL:-12}
ls "$out" | wc -l
