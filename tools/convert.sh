#!/usr/bin/env bash
# Normal rad-convert on the card with the stock file's chat template and plugin key, so a new file differs from
# the stock one only in the weights the recipe changes. Reuses every weight it can from the files given.
# usage: convert.sh SRC_DIR_UNDER_MODELS RECIPE_NAME OUT_NAME [extra rad-convert args, e.g. --reuse /m/radiance/X.rad]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"; src="$1"; recipe="$2"; out="$3"; shift 3
models="${MODELS_ROOT:-$HOME/models}"
[[ ! -e "$models/radiance/$out" ]] || { echo "exists: $out" >&2; exit 1; }
docker run --rm --name glimmer-convert --entrypoint rad-convert --device /dev/kfd --device /dev/dri -v /sys:/sys:ro \
  --security-opt seccomp="$here/../seccomp-radiance.json" -e OMP_NUM_THREADS=16 \
  -v "$models:/m:ro" -v "$here/../recipes:/r:ro" -v "$here/../templates:/t:ro" -v "$models/radiance:/out" \
  ${CALIB_DIR:+-v "$CALIB_DIR:/calib:ro"} \
  "${GL_IMAGE:-radiance-glimmer-r9700:0.1.0}" "/m/$src" --draft-model /m/radiance-dl/glimmer15/meta-bf16-assistant \
  --recipe "/r/$recipe" --chat-template /t/danielkgr-chat-template.jinja \
  --set quantization_config.quant_method=compressed-tensors \
  --reuse /m/radiance/muse-glimmer-1.5-30b-iq4r-danielkgr.rad "$@" --gpus 0 -v -o "/out/$out"
rm -f "$models/radiance/$out.journal"
