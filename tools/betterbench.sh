#!/usr/bin/env bash
# BetterBench (speed only) against the Glimmer experiment server. usage: bb.sh LABEL [VAR=value ...]  (run.sh's VARs)
# Starts the server, runs the full 20-pass benchmark at concurrency 1/2/4, stops the server.
# Results: $BETTERBENCH_DIR/home/runs/*-LABEL/results.json, log in ../results/logs/bb-LABEL.log.
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"; label="$1"; shift
bb="${BETTERBENCH_DIR:?set BETTERBENCH_DIR to a BetterBench checkout with its .venv}"; url=http://127.0.0.1:18993
env "$@" "$here/serve_exp.sh" >/dev/null || { echo "$label: launch failed"; exit 1; }
for i in $(seq 1 150); do curl -s -m 2 -o /dev/null $url/health && break
  docker ps -q -f name=radiance-glimmer | grep -q . || { echo "$label: server exited"; docker logs radiance-glimmer 2>&1 | tail -5 | cut -c1-300; exit 1; }
  sleep 2; done
docker logs radiance-glimmer > "$here/../results/logs/bb-$label.server.log" 2>&1
(cd "$bb" && BETTERBENCH_HOME=$PWD/home BETTERBENCH_NO_UPDATE_CHECK=1 .venv/bin/betterbench run \
   --endpoint $url/v1 --model glimmer --config "$here/betterbench-conc124.json" --name "$label") > "$here/../results/logs/bb-$label.log" 2>&1
rc=$?
docker logs radiance-glimmer 2>&1 | grep -E "^E " | tail -3 | cut -c1-260
docker stop -t 60 radiance-glimmer >/dev/null
echo "$label: betterbench exit $rc; '!' lines: $(grep -c '^ *!' "$here/../results/logs/bb-$label.log")"
