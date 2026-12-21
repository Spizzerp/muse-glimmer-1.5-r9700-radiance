#!/usr/bin/env bash
# One hill-climb experiment on Muse Glimmer 1.5: start the server with the given settings, run the code panel
# (stepprof.py: ms a step, tokens a step, thinking off, temperature 0) and, unless QUICK=1, the
# 91-prompt set; stop the server. One line per experiment in ledger.jsonl, speed-set medians in logs/LABEL.speedset,
# the server's log in logs/LABEL.server.log.
# usage: exp.sh LABEL [VAR=value ...]      (VARs are run.sh's: GL_IMAGE, GL_FILE, GL_SPEC, GL_EXTRA, ...)
# STEPARGS: extra stepprof.py arguments (--reps 2, --sampled 7). POSTCMD: run against the live server before it stops.
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"; label="$1"; shift
url=http://127.0.0.1:18993; name=radiance-glimmer
mkdir -p "$here/../results/logs"; printf '%s\n' "$label: $*" > "$here/../results/logs/$label.txt"
env "$@" "$here/serve_exp.sh" >/dev/null || { echo "$label: launch failed"; exit 1; }
for i in $(seq 1 150); do curl -s -m 2 -o /dev/null $url/health && break
  docker ps -q -f name=$name | grep -q . || { echo "$label: server exited"; docker logs $name 2>&1 | grep -E "^E |error|refus|unknown" | tail -6 | cut -c1-300; exit 1; }
  sleep 2; done
docker logs $name > "$here/../results/logs/$label.server.log" 2>&1
grep -E "^I speculation:|^I chained launches|^E " "$here/../results/logs/$label.server.log" | cut -c1-200
python3 "$here/stepprof.py" $url "$label" --model glimmer --out "$here/../results/ledger.jsonl" ${STEPARGS:-}
if [ "${QUICK:-0}" != 1 ]; then
  (cd "$here" && python3 speedset.py $url glimmer "gl-$label" ${SETARGS:-} 2>&1 | tail -9 | grep -E "wall|code|edit|tool|prose|data|all") | tee "$here/../results/logs/$label.speedset"
fi
[ -n "${POSTCMD:-}" ] && eval "$POSTCMD"
for f in /sys/class/drm/card*/device/hwmon/hwmon*/temp2_input; do echo "junction $(( $(cat $f) / 1000 )) C"; done 2>/dev/null
docker stop -t 60 $name >/dev/null
