#!/usr/bin/env bash
# Build the Word (.docx) and PDF versions of the design document from the
# markdown source. The diagram images come from diagrams/exports, so run
# diagrams/export.sh first if the diagrams have changed.
#
#   sudo apt-get install -y pandoc
#   docs/build.sh

set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
src="$here/AG-ONE-Safe-Design.md"
out_docx="$here/AG-ONE-Safe-Design.docx"

pandoc "$src" \
  --from markdown+pipe_tables+implicit_figures+yaml_metadata_block \
  --to docx \
  --resource-path="$here" \
  --reference-doc="$here/reference.docx" \
  -o "$out_docx"
echo "wrote $out_docx"
