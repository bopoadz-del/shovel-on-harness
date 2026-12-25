"""Check that nothing was dropped, and write data/NOT_CARRIED.md.

Every id of the Shovel's teaching packs, every calculator and every knowledge-base formula, and every id of the
extract files when they are given, must be carried in data/ or listed as not carried with its reason. The answers
the owner corrected (data/corrected_cases.json) are run on the formulas carried here.

    python scripts/coverage.py --shovel <path to the-shovel> --out data [--extract FILE ...]
"""

from __future__ import annotations

import argparse
import json
import math
import re
from collections import defaultdict
from pathlib import Path

from kharness.formulas import FormulaRegistry

EXTRACT_ID = re.compile(r"ID `([^`]+)`")
SECTIONS = ("formulas", "knowledge", "skills", "chains", "craft", "rag")


def bare(ident: str) -> str:
    """An id without the word saying what kind of thing it is."""
    return ident.removeprefix("teaching ").split(":", 1)[-1]


def group(reason: str) -> str:
    """The reason without what is particular to one item: the inputs it names, its figures."""
    named = re.match(r"(?:takes .+?|\w+\(\)): (.+)$", reason)
    if named and not reason.startswith("takes no "):
        return named.group(1)
    return re.sub(r"\s+", " ", re.sub(r"\d[\d,.]*\w*", "N", re.sub(r"\(.*?\)|: .*$|\".*?\"", "", reason))).strip()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shovel", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--extract", nargs="*", default=[], type=Path, help="the extract's .md files")
    args = ap.parse_args()
    out = args.out
    indexes = {n: json.loads((out / f"{n}_index.json").read_text()) for n in ("formulas", "files", "kernels")}
    carried, listed = set(), {}
    for index in indexes.values():
        carried |= {bare(i) for i in index["carried"]}
        for item in index["not_carried"]:
            listed[bare(item["id"])] = item

    wanted: dict[str, str] = {}
    for pack in sorted((args.shovel / "catalogue_packs").glob("*.json")):
        data = json.loads(pack.read_text())
        for section in SECTIONS:
            for entry in data.get(section, []) if isinstance(data.get(section), list) else []:
                if isinstance(entry, dict) and "id" in entry:
                    wanted[entry["id"]] = f"teaching pack {pack.stem}, {section}"
    for path in args.extract:
        for ident in EXTRACT_ID.findall(path.read_text(encoding="utf-8")):
            wanted.setdefault(ident, f"extract {path.name}")
    missing = sorted(i for i in wanted if bare(i) not in carried and bare(i) not in listed)

    formulas = json.loads((out / "formulas.json").read_text())
    registry = FormulaRegistry()
    registry.load([{**f, "author": "the-shovel"} for f in formulas], seed=True)
    results = indexes["formulas"]["results"]
    cases = json.loads((out / "corrected_cases.json").read_text())["cases"]
    case_lines, wrong = [], 0
    for case in cases:
        name = results.get(case["calculator"], {}).get(case["result"])
        if name is None:
            case_lines.append(f"- {case['calculator']}, {case['case']}: not carried, so no answer is given here (right answer {case['right_answer']:g}).")
            continue
        f = next(f for f in formulas if f["name"] == name)
        test = f["tests"][0]["inputs"]
        got = registry.evaluate(registry.get("enterprise." + name), {i["name"]: case.get("inputs", {}).get(i["name"], test[i["name"]]) for i in f["inputs"]})
        ok = math.isclose(got, case["right_answer"], rel_tol=1e-9, abs_tol=1e-9)
        wrong += not ok
        case_lines.append(f"- {case['calculator']}, {case['case']}: enterprise.{name} gives {got:g}; right answer {case['right_answer']:g}: {'passes' if ok else 'WRONG'}.")

    by_reason: dict[str, list[str]] = defaultdict(list)
    for index in indexes.values():
        for item in index["not_carried"]:
            reason = re.sub(r"\s+", " ", item["reason"])
            by_reason[group(reason)].append(f"- `{item['id']}` ({item['kind']}): {reason}")
    lines = [
        "# Not carried",
        "",
        "Written by scripts/coverage.py from the three indexes in this folder. Nothing here is typed by hand.",
        "",
        f"Ids checked: {len(wanted)}. Carried or listed here: {len(wanted) - len(missing)}. Unaccounted: {len(missing)}.",
        f"Extract files read: {', '.join(p.name for p in args.extract) or 'none (they were not on disk; ids come from the teaching packs)'}.",
        "",
        "## Corrected answers",
        "",
        *case_lines,
        "",
        "## Not decided by a script",
        "",
        "- Whether a line \"tells a model what it already knows\" is a judgement. No script here makes it, so no line was left out for that reason.",
        "",
    ]
    for reason, items in sorted(by_reason.items(), key=lambda kv: -len(kv[1])):
        lines += [f"## {reason} ({len(items)})", "", *sorted(items), ""]
    if indexes["kernels"].get("sentences_left_out"):
        total = sum(indexes["kernels"]["sentences_left_out"].values())
        lines += [f"## Sentences left out of carried kernels ({total})", "", "A sentence that names something the harness does not have, or is about the Shovel's own parts. Count per teaching:", ""]
        lines += [f"- `{k}`: {v}" for k, v in sorted(indexes["kernels"]["sentences_left_out"].items())] + [""]
    (out / "NOT_CARRIED.md").write_text("\n".join(lines))
    print(f"ids checked: {len(wanted)}; unaccounted: {len(missing)}; corrected cases wrong: {wrong}; not carried: {sum(len(v) for v in by_reason.values())}")
    for i in missing[:40]:
        print("UNACCOUNTED", i, "-", wanted[i])
    return 1 if missing or wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
