#!/usr/bin/env bash
# Builds the radiance image this repository measures: radiance 2.11.0 (codeberg.org/StillDeadcode/radiance, tag
# v2.11.0) + the four commits of its open pull requests #1433 and #1500 (fetched from the project, not copied here)
# + the two patches in patches/, compiled for gfx1201 by the project's own docker/build.sh.
# usage: ./build.sh            needs git, Docker with buildx, about 25 GB of disk and (first time) about half an hour
# Settings (environment):
#   IMAGE    tag for the result (default radiance-glimmer-r9700:0.1.0)
#   TARGETS  GPU architectures to compile for (default gfx1201)
#   BUDGET   multiplies the CPU-time budget of radiance's tests in the build's test stage (default 3)
#   SRC      where the radiance source is cloned (default ./src)
# The build runs radiance's test suite (227 tests on this version); a failing test fails the build.
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
src="${SRC:-$here/src}"; image="${IMAGE:-radiance-glimmer-r9700:0.1.0}"
base=127f164786e107d2c93c7021d9711db1c06a4a43          # tag v2.11.0
tree=2dd1c9d1db3ba60f80f5fc9bf28dd2044d04cf67          # the source tree the published numbers were measured on
# pull request #1433 (Kezi: Muse Glimmer 1.5 template and channels, prefill KV split, 16-row decode attention)
# and #1500 (pearce: chained launches for this plugin; run.sh switches them off on one card)
picks="877711125300eef66d254d7536f5e6aad62867eb 31926ae892e4654253404e203dc68ecdd92aa5e7 c91609e2981e8dca408ea1b2904bd1af77057e7c 3e160656314f00b45fefd97b3e4e851b710b8041"
if [[ ! -d "$src/.git" ]]; then
  git clone --branch v2.11.0 https://codeberg.org/StillDeadcode/radiance "$src"
fi
cd "$src"
if [[ "$(git rev-parse HEAD^{tree})" != "$tree" ]]; then
  [[ "$(git rev-parse HEAD)" == "$base" ]] || { echo "build.sh: $src is not at radiance v2.11.0 ($base) or already patched; remove it and run again" >&2; exit 1; }
  git fetch origin refs/pull/1433/head refs/pull/1500/head
  git -c user.name=build -c user.email=build@localhost cherry-pick $picks
  git -c user.name=build -c user.email=build@localhost am "$here"/patches/*.patch
fi
[[ "$(git rev-parse HEAD^{tree})" == "$tree" ]] || { echo "build.sh: the patched source tree is not the tested one" >&2; exit 1; }
docker/build.sh -t "${TARGETS:-gfx1201}" -B "${BUDGET:-3}"
docker tag "radiance:$(git rev-parse --short=12 HEAD)" "$image"
cp deploy/compose/seccomp-radiance.json "$here/seccomp-radiance.json"      # radiance's own seccomp profile, for run.sh
echo "built $image"
