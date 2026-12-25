"""Write data/questions.json (the harness's question-set format) and data/routes.json (the route each must take).

Every question is a chain of at least two steps. A chain question runs formulas, a later one on an earlier one's
result; a file question opens the knowledge-base file that holds a method, then runs the formula for it; a
program question loads a kernel, then runs the checked calculator it teaches. Inputs and
expected figures come from the chains and the formula tests, which are the Shovel's own; none is typed here.

    python scripts/questions_from_data.py --out data
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import company  # noqa: E402


def figure(x: float) -> str:
    return f"{x:.6g}" if abs(x) < 1e6 else f"{x:.0f}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True, type=Path)
    out = ap.parse_args().out
    formulas = {f["name"]: f for f in company.formulas(out)}
    registry = company.registry(out)
    chains = json.loads((out / "kernels_index.json").read_text())["chains"]
    files = json.loads((out / "files_index.json").read_text())["carried"]
    questions, routes = [], {}

    def units(name: str, inputs: dict, skip: set[str] = frozenset()) -> str:
        unit = {i["name"]: i["unit"] for i in formulas[name]["inputs"]}
        return ", ".join(f"{n} {figure(v)} {unit[n]}" for n, v in inputs.items() if n not in skip)

    for name, chain in sorted(chains.items()):
        calls = {c["formula"]: c for c in chain["calls"]}
        last = next((c for c in reversed(chain["calls"]) if c["fed_by"] and all(f in calls for f in c["fed_by"].values())), None)
        if last is None:
            continue
        route, results = [], {}
        for earlier in dict.fromkeys(last["fed_by"].values()):
            c = calls[earlier]
            results[earlier] = registry.evaluate(registry.get(f"enterprise.{earlier}"), c["inputs"])
            route.append({"formula": f"enterprise.{earlier}", "inputs": c["inputs"], "fed_by": {}})
        inputs = {n: results.get(last["fed_by"].get(n), v) for n, v in last["inputs"].items()}
        expected = registry.evaluate(registry.get(f"enterprise.{last['formula']}"), inputs)
        route.append({"formula": f"enterprise.{last['formula']}", "inputs": inputs, "fed_by": {n: f"enterprise.{f}" for n, f in last["fed_by"].items()}})
        given = "; ".join(units(r["formula"].split(".", 1)[1], r["inputs"], set(r["fed_by"])) for r in route)
        qid = f"chain-{name}"
        questions.append({"id": qid, "question": f"{chain['purpose']} Given {given}: what is {last['formula']}?", "expect": {"figures": [figure(expected)]}})
        routes[qid] = route

    for name, f in sorted(formulas.items()):
        m = re.match(r"the-shovel construction_kb (\S+) @\w+: (.*?);", f["source"])
        path = files.get(f"knowledge:{m.group(1)}") if m else None
        if not path:
            continue
        test = f["tests"][0]
        qid = f"file-{name}"
        questions.append(
            {
                "id": qid,
                "question": f"The file {path} gives the method \"{m.group(2)}\". With {units(name, test['inputs'])}: what is the result?",
                "expect": {"figures": [figure(test["expected"])]},
            }
        )
        routes[qid] = [{"file": path, "find": m.group(2)}, {"formula": f"enterprise.{name}", "inputs": test["inputs"], "fed_by": {}}]

    kernels = json.loads((out / "kernels_index.json").read_text())["carried"]
    programs = json.loads((out / "calculators_index.json").read_text())["carried"] if (out / "calculators_index.json").exists() else {}
    for calc, results in sorted(programs.items()):
        kernel = kernels.get(f"teaching formula:{calc}")
        if not kernel:
            continue
        name = next(iter(results.values()))
        test = formulas[name]["tests"][0]
        qid = f"program-{calc}"
        questions.append(
            {
                "id": qid,
                "question": f"Follow the kernel {kernel}. With {units(name, test['inputs'])}: what is {name}?",
                "expect": {"figures": [figure(test["expected"])]},
            }
        )
        routes[qid] = [{"kernel": kernel}, {"formula": f"enterprise.{name}", "inputs": test["inputs"], "fed_by": {}}]

    (out / "questions.json").write_text(json.dumps({"schema_version": 1, "questions": questions}, indent=1) + "\n")
    (out / "routes.json").write_text(json.dumps(routes, indent=1) + "\n")
    print(f"questions written: {len(questions)} ({sum(q['id'].startswith('chain-') for q in questions)} on formulas alone, {sum(q['id'].startswith('file-') for q in questions)} that open a file, {sum(q['id'].startswith('program-') for q in questions)} that load a kernel and run a calculator)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
