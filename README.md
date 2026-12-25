# shovel-on-harness

The Shovel's knowledge as data for the [universal-kernel-harness](https://github.com/bopoadz-del/universal-kernel-harness)
(0.4.1), and the scripts that make it. There is no engine code here: what the harness cannot do is listed in
`data/NOT_CARRIED.md`, not worked around.

## What is in `data/`

| Path | What | Made by |
| --- | --- | --- |
| `formulas.json`, `formulas_index.json` | the Shovel's calculators and knowledge-base formulas as harness formulas, each with tests that are the Shovel's own answers | `scripts/formulas_from_registry.py` |
| `files/`, `permissions.json`, `files_index.json` | the approved reference files, one per source, with source, date, currency and credibility tier in their first lines | `scripts/files_from_knowledge.py` |
| `kernels/enterprise/`, `kernels_index.json` | the approved teachings that rest on a carried formula, as harness kernels with worked examples | `scripts/kernels_from_packs.py` |
| `questions.json`, `routes.json` | a question set in the harness's format, and the route each question must take | `scripts/questions_from_data.py` |
| `NOT_CARRIED.md` | everything not carried, by reason | `scripts/coverage.py` |
| `corrected_cases.json` | answers the owner corrected; a formula that gives the old answer is not carried | from the extract's table |

## Make it again

```
pip install -r <the-shovel>/requirements.txt <universal-kernel-harness> pytest
S=<path to a checkout of the-shovel>
python scripts/formulas_from_registry.py --shovel $S --out data --cases data/corrected_cases.json
python scripts/files_from_knowledge.py   --shovel $S --out data
python scripts/kernels_from_packs.py     --shovel $S --out data
python scripts/questions_from_data.py    --out data
python scripts/coverage.py               --shovel $S --out data [--extract SHOVEL_1_TEACHINGS.md ...]
SHOVEL=$S python -m pytest tests
```

## Run the company

`scripts/run_company.py` starts an empty company with `kharness init`, puts the files in it, publishes the
formulas and kernels through `POST /api/admin/knowledge`, and asks every question through a stand-in model
(`scripts/stand_in_model.py`) that only follows the named route and writes what the harness's tools returned.

```
python scripts/run_company.py --data data --name "<the company's name>" --work <an empty folder>
```

## The image

```
docker build -t kernel-harness <the Store pack: block_store/packs/kernel_harness>
docker build --build-arg PACK_IMAGE=kernel-harness -t shovel-on-harness .
docker run -d --name company -p 8080:8080 -v company:/var/lib/kharness \
  -e COMPANY_NAME="..." -e KHARNESS_ADMIN_TOKEN_SHA256=<hash> shovel-on-harness
ADMIN_TOKEN=... python scripts/load_company.py --container company --url http://localhost:8080 --token-env ADMIN_TOKEN
```

The company starts empty, as the pack's release gate requires; the data waits in `/opt/company-data` and
`load_company.py` loads it.
