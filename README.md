# shovel-on-harness

The Shovel's construction knowledge as data for the [universal-kernel-harness](https://github.com/bopoadz-del/universal-kernel-harness)
(0.5.0, checked calculators): formulas, calculators, reference files and kernels, and the scripts that make them from
[the-shovel](https://github.com/bopoadz-del/the-shovel). There is no engine code here: what the harness cannot do is
listed in `data/NOT_CARRIED.md`, not worked around. The commits of the Shovel, the harness and the Store pack this data
is made from and built on are pinned in `versions.json`.

## Status

**Working as a data set, not deployed.** Checked on 1 January 2027 at commit `bc632ae`.

| | |
| --- | --- |
| CI on `main` | passed at `bc632ae`, with every step run (`.github/workflows/ci.yml`) |
| Deployment | none. The repository names no live address and has no deploy step |
| Last change | 25 December 2026, the day the repository was made: built on the Store pack that carries harness 0.5.0 |

**Works, and checked in CI:**

- The scripts make `data/` again from the pinned Shovel commit, and the result is the same as what is committed.
- A new company on the harness takes every formula and kernel, and every formula's test cases pass when it is loaded.
- The question set in `data/questions.json` is answered through a stand-in model, with no figure removed by the
  harness's exit check.
- The image builds on the pinned Store pack, and the pack's release gate passes inside it.
- `scripts/load_company.py` loads that image's running company with the files, calculators, formulas and kernels.

**Not proven, or missing:**

- No real model has been asked anything in CI. The stand-in model is told which formula, file or kernel to use for each
  question, so a pass shows that the data loads and answers correctly when the right one is picked, not that a real
  model picks it.
- Part of the Shovel's knowledge is not carried. `data/NOT_CARRIED.md` lists each item with its reason: some need the
  Shovel's own tools, some need harness 0.6.0 (inputs that are a choice or a list) while this data is pinned to 0.5.0,
  some are not approved in the Shovel.
- Four Shovel calculators are left out because they gave wrong answers in the cases in `data/corrected_cases.json`:
  beam governing moment, formwork striking time, productivity and duration, and unit conversion. They wait for a
  Shovel commit that carries the fixes.
- There is no licence file, and the repository records no review of the reference files for public release.

## What is in `data/`

Counts are at commit `bc632ae`.

| Path | What | Made by |
| --- | --- | --- |
| `formulas.json`, `formulas_index.json` | 288 formulas that are one expression each: the Shovel's calculators and knowledge-base formulas, with tests that are the Shovel's own answers | `scripts/formulas_from_registry.py` |
| `calculators/`, `calculator_formulas.json`, `calculators_index.json`, `calculators.requirements.txt` | 5 calculators that are programs, lifted out of the Shovel's source with only the helpers they need, and the 17 formulas that name them; every test is run through the harness's child process. The requirements file is empty: none needs an extra package | `scripts/calculators_from_registry.py` |
| `files/`, `permissions.json`, `files_index.json` | 162 reference files, one per source, with source, date, currency and credibility tier in their first lines ("none recorded" where the source has no tier). Data class `internal`, readable by every signed-in user | `scripts/files_from_knowledge.py` |
| `kernels/enterprise/`, `kernels_index.json` | 110 approved teachings that rest on a carried formula, as harness kernels with worked examples | `scripts/kernels_from_packs.py` |
| `questions.json`, `routes.json` | 57 questions in the harness's format, and the route each must take | `scripts/questions_from_data.py` |
| `NOT_CARRIED.md` | everything not carried, by reason | `scripts/coverage.py` |
| `corrected_cases.json` | the four calculators the owner corrected, with the wrong and the right answers | from the extract's table; no script here writes it |

The rates and prices in the reference files are for general reference; each file names its source and date. A project's own
priced documents come first.

## Make it again

Python 3.13 (`versions.json`). The checkout of the-shovel must be at the commit in `versions.json` and hold its full git
history, because each file's date is that of its last commit there. Install the harness from its commit in
`versions.json` too.

```
pip install -r <the-shovel>/requirements.txt <universal-kernel-harness> pytest
sh scripts/regenerate.sh <path to a checkout of the-shovel>
SHOVEL=<that path> python -m pytest tests
```

CI (`.github/workflows/ci.yml`) does this from the pinned commits and fails when `data/` differs from what the
scripts make.

## Run the company

`scripts/run_company.py` starts an empty company with `kharness init`, puts the files in it, puts the calculator
files on disk and locks them with `kharness lock-calculators`, publishes the formulas and kernels through
`POST /api/admin/knowledge`, and asks every question through a stand-in model (`scripts/stand_in_model.py`) that only
follows the named route and writes what the harness's tools returned. It needs the harness installed and no model key.

```
python scripts/run_company.py --data data --name "<the company's name>" --work <an empty folder>
```

It prints what was published, how many files a figure was found in, and how many questions passed; it exits 1 on any
failure.

## The image

```
docker build -t kernel-harness <the Store pack: block_store/packs/kernel_harness>
docker build --build-arg PACK_IMAGE=kernel-harness -t shovel-on-harness .
docker run -d --name company -p 8080:8080 -v company:/var/lib/kharness \
  -e COMPANY_NAME="..." -e KHARNESS_ADMIN_TOKEN_SHA256=<hash> shovel-on-harness
ADMIN_TOKEN=... python scripts/load_company.py --container company --url http://localhost:8080 --token-env ADMIN_TOKEN
```

The Store pack is the one at the repository and commit in `versions.json`; it must carry harness 0.5.0 or the calculators
cannot be locked. `kharness token` prints a token and its hash. `load_company.py` runs on the host and needs `docker`
and the Python package `httpx`.

The company starts empty, as the pack's release gate requires; the data waits in `/opt/company-data` and
`load_company.py` loads it: files, calculators (locked inside the container), formulas and kernels.

To answer real questions the container also needs a model: a provider key such as `ANTHROPIC_API_KEY`, or `LOCAL_MODEL`
and `LOCAL_MODEL_URL`. The harness's
[pack README](https://github.com/bopoadz-del/universal-kernel-harness/blob/main/store/kernel_harness/README.md) lists every
variable.

## Layout

| Path | What |
| --- | --- |
| `data/` | what the harness loads, and the indexes the scripts write |
| `scripts/` | the scripts that make `data/` (`regenerate.sh` runs them in order), run the company and load the image; `company.py` and `symbolic.py` are helpers |
| `tests/test_scripts.py` | tests of the scripts, against a Shovel checkout |
| `versions.json` | the pinned commits and the Python version |
| `Dockerfile` | the Store pack's image with this data beside it |
