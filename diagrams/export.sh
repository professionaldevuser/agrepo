#!/usr/bin/env bash
# Render the .drawio source to a multi-page PDF and one PNG preview per page.
#
# Needs draw.io desktop (https://github.com/jgraph/drawio-desktop/releases) and,
# on a headless box, xvfb:
#
#   sudo apt-get install -y ./drawio-amd64-<version>.deb xvfb
#   diagrams/export.sh
#
# The two widest pages are rendered at a smaller scale because a full-scale
# bitmap of them exceeds Chromium's off-screen copy limit in headless mode.

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="$here/ag-one-safe-end-to-end.drawio"
out="$here/exports"
mkdir -p "$out"

run() { xvfb-run -a drawio --no-sandbox "$@" >/dev/null 2>&1; }

run -x -f pdf -a --crop -o "$out/ag-one-safe-diagrams.pdf" "$src"
echo "wrote $out/ag-one-safe-diagrams.pdf"

names=(00-executive-view 01-how-it-works-hld 02-flow-marketplace-to-report
       03-end-to-end 04-assessment-flow 05-remediation-advisory-agentic
       06-control-types-and-simulation 07-type-map 08-data-model
       09-control-library 10-roles-consent-audit)
for index in "${!names[@]}"; do
  target="$out/${names[$index]}.png"
  rm -f "$target"
  # the widest pages can exceed Chromium's off-screen copy limit, so step the
  # scale down until one succeeds rather than silently producing nothing
  for scale in 1 0.7 0.55 0.4; do
    run -x -f png -p "$index" --scale "$scale" --border 12 -o "$target" "$src" || true
    if [[ -s "$target" ]]; then
      echo "wrote $target (scale $scale)"
      break
    fi
  done
  [[ -s "$target" ]] || { echo "FAILED to render $target" >&2; exit 1; }
done
