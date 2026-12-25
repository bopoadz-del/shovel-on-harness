# shovel-on-harness

The Shovel's knowledge as data for the [universal-kernel-harness](https://github.com/bopoadz-del/universal-kernel-harness)
(0.5.0, checked calculators), and the scripts that make it. There is no engine code here: what the harness cannot
do is listed in `data/NOT_CARRIED.md`, not worked around. The commits of the Shovel, the harness and the Store pack
this data is made from and built on are pinned in `versions.json`.

## What is in `data/`

| Path | What | Made by |
| --- | --- | --- |
| `formulas.json`, `formulas_index.json` | 288 formulas that are one expression each: the Shovel's calculators and knowledge-base formulas, with tests that are the Shovel's own answers | `scripts/formulas_from_registry.py` |
| `calculators/`, `calculator_formulas.json`, `calculators_index.json`, `calculators.requirements.txt` | 5 calculators that are programs, lifted out of the Shovel's source with only the helpers they need, and the 17 formulas that name them; every test is run through the harness's child process | `scripts/calculators_from_registry.py` |
| `files/`, `permissions.json`, `files_index.json` | 162 approved reference files, one per source, with source, date, currency and credibility tier in their first lines | `scripts/files_from_knowledge.py` |
| `kernels/enterprise/`, `kernels_index.json` | 110 approved teachings that rest on a carried formula, as harness kernels with worked examples | `scripts/kernels_from_packs.py` |
| `questions.json`, `routes.json` | 57 questions in the harness's format, and the route each must take | `scripts/questions_from_data.py` |
| `NOT_CARRIED.md` | everything not carried, by reason | `scripts/coverage.py` |
| `corrected_cases.json` | the four calculators the owner corrected; they wait for the Shovel commit that carries the fixes | from the extract's table |

## Make it again

```
pip install -r <the-shovel>/requirements.txt <universal-kernel-harness> pytest
sh scripts/regenerate.sh <path to a checkout of the-shovel>
SHOVEL=<that path> python -m pytest tests
```

CI (`.github/workflows/ci.yml`) does this from the pinned commits and fails when `data/` differs from what the
scripts make.

## Run the company

`scripts/run_company.py` starts an empty company with `kharness init`, puts the files in it, puts the calculator
files on disk and locks them with `kharness lock-calculators`, publishes the formulas and kernels through `POST /api/admin/knowledge`, and asks every question through a stand-in model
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
`load_company.py` loads it: files, calculators (locked inside the container), formulas and kernels.
