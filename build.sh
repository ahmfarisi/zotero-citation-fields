#!/bin/sh
# Build the ZIP you upload to Claude. The skill folder must be the top level of the archive.
set -e
cd "$(dirname "$0")/skill"
mkdir -p ../dist
rm -f ../dist/zotero-citation-fields.zip
zip -r -X ../dist/zotero-citation-fields.zip zotero-citation-fields -x '*.DS_Store' '*__pycache__*'
echo "Built dist/zotero-citation-fields.zip"
