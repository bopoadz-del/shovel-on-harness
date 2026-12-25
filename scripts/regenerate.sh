#!/bin/sh
# Make data/ again from a checkout of the-shovel, in the order the scripts need each other.
#   sh scripts/regenerate.sh <path to the-shovel> [python]
set -eu
shovel="$1"
python="${2:-python}"
cd "$(dirname "$0")/.."
"$python" scripts/formulas_from_registry.py --shovel "$shovel" --out data --cases data/corrected_cases.json
"$python" scripts/calculators_from_registry.py --shovel "$shovel" --out data
"$python" scripts/files_from_knowledge.py --shovel "$shovel" --out data
"$python" scripts/kernels_from_packs.py --shovel "$shovel" --out data
"$python" scripts/questions_from_data.py --out data
"$python" scripts/coverage.py --shovel "$shovel" --out data
