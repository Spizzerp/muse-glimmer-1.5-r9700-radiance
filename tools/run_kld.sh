#!/usr/bin/env bash
# KL divergence of a file against a reference, over the held-out corpus (radiance kld-record / kld-ref modes; the
# server exits when done).
#   run_kld.sh record MODEL_FILE REF_DIR     the reference's next-token distributions into REF_DIR
#   run_kld.sh score  MODEL_FILE REF_DIR     this file against them: mean / median / percentiles of KL, top-1 agreement
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"; mode="$1"; file="$2"; ref="$(realpath -m "$3")"
mkdir -p "$ref"
case "$mode" in
  record) extra="    kld-record: /kld-ref\n    kld-corpus: /kld-in/kld-corpus.jsonl" ;;
  score)  extra="    kld-ref: /kld-ref" ;;
  *) echo "usage: run_kld.sh record|score MODEL_FILE REF_DIR" >&2; exit 2 ;;
esac
GL_FILE="$file" GL_SEQS="${GL_SEQS:-1}" GL_CTX="${GL_CTX:-32768}" GL_SPEC='    num-speculative-tokens: 0' GL_EXTRA="$extra" \
  GL_IMAGE="${GL_IMAGE:-radiance-glimmer-r9700:0.1.0}" \
  GL_DOCKER_ARGS="-e RADIANCE_AQL_CHAIN=0 -v $here:/kld-in:ro -v $ref:/kld-ref" "$here/serve_exp.sh" >/dev/null
docker wait radiance-glimmer >/dev/null
docker logs radiance-glimmer 2>&1 | grep -E "kld|KL|top-1|agree|^E " | cut -c1-240 | tail -${TAIL:-14}
