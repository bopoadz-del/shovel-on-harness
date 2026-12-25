"""Write data/kernels/enterprise/*.json: the Shovel's approved teachings as harness kernels.

A harness kernel is a method with a worked example the harness runs. So a teaching is carried where it rests on a
calculator that is carried as a formula: each approved calculator entry of a teaching pack, each approved chain, and
each approved skill or craft note that names such a calculator. Its sentences are the Shovel's own; a sentence that
names something the harness does not have (a tool, a sheet, a calculator not carried) is left out. A condition the
calculator refuses on is a line of the kernel. Everything else is listed with its reason.

    python scripts/kernels_from_packs.py --shovel <path to the-shovel> --out data
"""

from __future__ import annotations

import argparse
import inspect
import json
import re
import shutil
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import company  # noqa: E402

from kharness.kernels import KernelError, KernelStore, kernel_from_draft

MAX_STEPS, MAX_EXAMPLES, MAX_TEXT = 50, 20, 2000
MAX_REFUSALS = 8  # refusal lines per calculator in one kernel
SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z(\"'])")
REFERENCE = re.compile(r"\b(formula|knowledge|tool|workflow|skill|kernel|chain):([A-Za-z0-9_.]+[A-Za-z0-9_])")
IDENTIFIER = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")
OWN_MACHINERY = ("working sheet", "catalogue", "calculator list", "plan step")  # the Shovel's own parts, by the order


class Shelf:
    """What the company holds: its formulas by calculator, its files by knowledge id."""

    def __init__(self, out: Path) -> None:
        self.formulas = {f["name"]: f for f in company.formulas(out)}
        index = json.loads((out / "formulas_index.json").read_text())
        self.by_calculator: dict[str, list[str]] = index["carried"]
        self.results: dict[str, dict[str, str]] = index["results"]  # calculator -> its result -> the formula for it
        if (out / "calculators_index.json").exists():  # the calculators carried as programs
            for calc, results in json.loads((out / "calculators_index.json").read_text())["carried"].items():
                self.by_calculator.setdefault(calc, []).extend(results.values())
                self.results.setdefault(calc, {}).update(results)
        self.chains: dict[str, dict] = {}  # each carried chain as formula calls, a later one fed by an earlier one
        self.refusals: dict[str, list[dict]] = {}
        for r in index["refusals"]:
            self.refusals.setdefault(r["calculator"], []).append(r)
        files = out / "files_index.json"
        self.files: dict[str, str] = json.loads(files.read_text())["carried"] if files.exists() else {}
        self.known = set(self.formulas) | {i["name"] for f in self.formulas.values() for i in f["inputs"]}
        self.registry = company.registry(out)

    def call(self, name: str) -> str:
        f = self.formulas[name]
        return f"enterprise.{name} ({', '.join(i['name'] + ' in ' + i['unit'] for i in f['inputs'])}) gives {name} in {f['unit']}"


def carried_text(text: str, shelf: Shelf) -> tuple[list[str], list[str]]:
    """(sentences kept, sentences left out) of a teaching, with each reference in the company's own names."""
    kept, left = [], []
    for sentence in (s.strip() for s in SENTENCE.split(" ".join(str(text).split()))):
        if not sentence:
            continue
        missing = False

        def named(m: re.Match) -> str:
            nonlocal missing
            kind, name = m.group(1), m.group(2)
            if kind == "formula" and name in shelf.by_calculator:
                return " / ".join("enterprise." + n for n in shelf.by_calculator[name][:3])
            if kind == "knowledge" and m.group(0) in shelf.files:
                return "the file " + shelf.files[m.group(0)]
            missing = True
            return m.group(0)

        sentence = REFERENCE.sub(named, sentence)
        words = {w for w in IDENTIFIER.findall(re.sub(r"enterprise\.\w+|the file \S+", "", sentence))}
        if missing or words - shelf.known or any(w in sentence.lower() for w in OWN_MACHINERY):
            left.append(sentence)
        else:
            kept.append(sentence[:MAX_TEXT])
    return kept, left


def refusal_lines(calculators: list[str], shelf: Shelf) -> list[str]:
    out = []
    for c in calculators:
        for r in shelf.refusals.get(c, [])[:MAX_REFUSALS]:
            names = " / ".join("enterprise." + n for n in shelf.by_calculator[c][:3])
            out.append(f"Do not use {names} when {r['when']}: the formula would still give a figure, and there is none ({r['says']})"[:MAX_TEXT])
    return out


def examples_of(names: list[str], shelf: Shelf, given: dict[str, dict] | None = None) -> list[dict]:
    """Worked examples: for a formula, the given inputs where they are all there, else its first test."""
    out = []
    for name in names:
        f = shelf.formulas[name]
        inputs = (given or {}).get(name)
        if inputs is None:
            test = f["tests"][0]
            out.append({"formula": f"enterprise.{name}", "inputs": test["inputs"], "expected": test["expected"], "tolerance": test["tolerance"]})
            continue
        try:
            expected = shelf.registry.evaluate(shelf.registry.get(f"enterprise.{name}"), inputs)
        except Exception:
            continue
        out.append({"formula": f"enterprise.{name}", "inputs": inputs, "expected": expected, "tolerance": max(1e-9, abs(expected) * 1e-9)})
    return out[:MAX_EXAMPLES]


def kernel_name(ident: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", ident.split(":", 1)[-1]).strip("_.-")[:64]


def from_calculator(entry: dict, spec: Any, shelf: Shelf) -> dict:
    calc = entry["id"].split(":", 1)[1]
    names = shelf.by_calculator[calc]
    purpose, _ = carried_text(entry["purpose"], shelf)
    steps = [f"Call {shelf.call(n)}" for n in names]
    not_for, _ = carried_text(entry.get("when_not", ""), shelf)
    steps += ["Not for this: " + s for s in not_for]
    for other in entry.get("not_to_be_confused_with", []):
        told, _ = carried_text(f"Not {other['id']}: {other['difference']}", shelf)
        steps += told
    steps += refusal_lines([calc], shelf)
    when = " ".join(carried_text(getattr(spec, "when_to_use", "") or "", shelf)[0]) or " ".join(purpose[:1])
    return {
        "name": kernel_name(calc),
        "purpose": (" ".join(purpose) or spec.description)[:MAX_TEXT],
        "when_to_use": (when or spec.display_name)[:MAX_TEXT],
        "steps": steps[:MAX_STEPS],
        "examples": examples_of(names, shelf),
        "source": f"the-shovel teaching pack entry {entry['id']} ({spec.display_name})"[:500],
    }


def from_chain(chain: dict, specs: dict[str, Any], params: dict[str, Any], run: Any, shelf: Shelf) -> dict:
    steps, calculators, given = [], [], {}
    results: list[dict] = []
    calls: list[dict] = []
    for i, step in enumerate(chain["steps"]):
        calc = step["formula"].split(":", 1)[1]
        inputs = {}
        for name, value in step["inputs"].items():
            if isinstance(value, dict) and "from" in value:
                value = results[value["from"]["step"]].get(value["from"]["output"])
            inputs[name] = value
        results.append(run(calc, inputs))
        feeds = ", ".join(
            f"{n} from step {v['from']['step'] + 1} ({v['from']['output']})" for n, v in step["inputs"].items() if isinstance(v, dict) and "from" in v
        )
        if calc not in shelf.by_calculator:
            steps.append(f"Step {i + 1}: {specs[calc].display_name}. There is no formula for it here: work it out with your own arithmetic and say so." + (f" It takes {feeds}." if feeds else ""))
            continue
        calculators.append(calc)
        names = ", ".join("enterprise." + n for n in shelf.by_calculator[calc])
        steps.append((f"Step {i + 1}: {specs[calc].display_name}: {names}." + (f" Takes {feeds}." if feeds else ""))[:MAX_TEXT])
        defaults = {n: p.default for n, p in params[calc].items()}
        for name in shelf.by_calculator[calc]:
            wanted = [x["name"] for x in shelf.formulas[name]["inputs"]]
            have = {n: inputs.get(n, defaults.get(n)) for n in wanted}
            if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in have.values()):
                given[name] = {n: float(v) for n, v in have.items()}
                fed = {}
                for n in wanted:
                    v = step["inputs"].get(n)
                    if isinstance(v, dict) and "from" in v:
                        earlier = chain["steps"][v["from"]["step"]]["formula"].split(":", 1)[1]
                        fed[n] = shelf.results.get(earlier, {}).get(v["from"]["output"])
                calls.append({"step": i + 1, "formula": name, "inputs": given[name], "fed_by": {n: f for n, f in fed.items() if f}})
    if not calculators:
        raise KernelError("none of its calculators is carried as a formula, and a kernel needs a worked example")
    not_for, _ = carried_text(chain.get("when_not", ""), shelf)
    purpose, _ = carried_text(chain["purpose"], shelf)
    examples = examples_of(list(given), shelf, given)
    if not examples:
        raise KernelError("no step of it can be run as a formula on the figures the chain gives")
    shelf.chains[kernel_name(chain["id"])] = {"purpose": " ".join(purpose), "calls": [c for c in calls if c["formula"] in given]}
    return {
        "name": kernel_name(chain["id"]),
        "purpose": " ".join(purpose)[:MAX_TEXT] or chain["id"],
        "when_to_use": (purpose[0] if purpose else chain["id"])[:MAX_TEXT],
        "steps": (steps + ["Not for this: " + s for s in not_for] + refusal_lines(calculators, shelf) + ["The figures in the examples are examples, never a project's."])[:MAX_STEPS],
        "examples": examples,
        "source": f"the-shovel teaching pack chain {chain['id']}"[:500],
    }


def from_teaching(item: dict, text: str, kind: str, shelf: Shelf) -> dict:
    calculators = [c for c in dict.fromkeys(m.group(2) for m in REFERENCE.finditer(text) if m.group(1) == "formula") if c in shelf.by_calculator]
    if not calculators:
        raise KernelError("names no calculator that is carried as a formula; a harness kernel must hold a worked example the harness can run")
    kept, _ = carried_text(text, shelf)
    if not kept:
        raise KernelError("every sentence of it is about the Shovel's own parts or names something the harness does not have")
    names = [n for c in calculators for n in shelf.by_calculator[c][:2]]
    return {
        "name": kernel_name(item["id"]),
        "purpose": kept[0],
        "when_to_use": kept[0],
        "steps": (kept + refusal_lines(calculators, shelf))[:MAX_STEPS],
        "examples": examples_of(names, shelf),
        "source": f"the-shovel teaching pack {kind} {item['id']}; {item.get('source', '')}"[:500],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shovel", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    shovel, out = args.shovel.resolve(), args.out
    sys.path.insert(0, str(shovel))
    from app.lib import formula_registry as fr

    specs = {s.name: s for s in fr.all_specs()}
    params = {name: fr.parameters(s) for name, s in specs.items()}
    shelf = Shelf(out)

    def run(calc: str, inputs: dict) -> dict:
        try:
            result = inspect.unwrap(specs[calc].fn)(**inputs)
        except Exception:
            return {}
        if hasattr(result, "__dataclass_fields__"):
            result = {k: getattr(result, k) for k in result.__dataclass_fields__}
        return result if isinstance(result, dict) else {}

    store = KernelStore(shelf.registry)
    folder = out / "kernels" / "enterprise"
    if folder.parent.exists():
        shutil.rmtree(folder.parent)
    folder.mkdir(parents=True)
    carried: dict[str, str] = {}
    not_carried: list[dict] = []
    left_out: dict[str, int] = {}

    def publish(ident: str, kind: str, build: Any, text: str = "") -> None:
        try:
            draft = build()
            store.publish(kernel_from_draft(draft, "enterprise", "the-shovel", None), "deployment")
        except (KernelError, KeyError) as exc:
            not_carried.append({"id": ident, "kind": kind, "reason": str(exc)})
            return
        (folder / f"{draft['name']}.json").write_text(json.dumps(draft, indent=1) + "\n")
        carried[ident] = draft["name"]
        dropped = len(carried_text(text, shelf)[1]) if text else 0
        if dropped:
            left_out[ident] = dropped

    for pack in sorted((shovel / "catalogue_packs").glob("*.json")):
        data = json.loads(pack.read_text())
        if not isinstance(data, dict) or "formulas" not in data:
            continue
        for entry in data.get("formulas", []):
            calc = entry["id"].split(":", 1)[1]
            if not entry.get("approved"):
                not_carried.append({"id": "teaching " + entry["id"], "kind": "calculator teaching", "reason": "not approved in the Shovel"})
            elif calc not in shelf.by_calculator:
                not_carried.append({"id": "teaching " + entry["id"], "kind": "calculator teaching", "reason": "its calculator is not carried as a formula (see the formulas list)"})
            else:
                publish("teaching " + entry["id"], "calculator teaching", lambda e=entry, c=calc: from_calculator(e, specs[c], shelf), entry["purpose"] + " " + entry.get("when_not", ""))
        for chain in data.get("chains", []):
            if not chain.get("approved"):
                not_carried.append({"id": chain["id"], "kind": "chain", "reason": "not approved in the Shovel"})
            else:
                publish(chain["id"], "chain", lambda c=chain: from_chain(c, specs, params, run, shelf), chain["purpose"])
        for skill in data.get("skills", []):
            text = " ".join([skill["purpose"], *skill.get("steps", []), "Done when " + skill.get("done_when", ""), *("Never: " + r for r in skill.get("refusals", [])), skill.get("when_not", "")])
            if not skill.get("approved"):
                not_carried.append({"id": skill["id"], "kind": "skill", "reason": "not approved in the Shovel"})
            else:
                publish(skill["id"], "skill", lambda s=skill, t=text: from_teaching(s, t, "skill", shelf), text)
        for note in data.get("craft", []):
            if not note.get("approved"):
                not_carried.append({"id": note["id"], "kind": "craft " + note["kind"], "reason": "not approved in the Shovel"})
            else:
                publish(note["id"], "craft " + note["kind"], lambda n=note: from_teaching(n, n["text"], "craft " + n["kind"], shelf), note["text"])

        dept = pack.stem
        for tool in data.get("rag", []):
            not_carried.append({"id": tool["id"], "kind": "tool description", "reason": "describes one of the Shovel's own tools, which the harness does not have"})
        for n, link in enumerate(data.get("links", []), 1):
            not_carried.append({"id": f"{dept} hand-over {n} (to {link['to']})", "kind": "hand-over", "reason": "hands over to one of the Shovel's own departments, which the harness does not have"})
        for n, _rule in enumerate(data.get("rules", []), 1):
            not_carried.append({"id": f"{dept} rule {n}", "kind": "department rule", "reason": "names no calculator that is carried as a formula; a harness kernel must hold a worked example the harness can run"})
        for part in ("kernel", "guidance", "point_of_view", "sources"):
            if data.get(part):
                not_carried.append({"id": f"{dept} {part}", "kind": "department text", "reason": "the Shovel's own instructions to its departments: its machinery, not a teaching with an id"})

    (out / "kernels_index.json").write_text(
        json.dumps(
            {
                "carried": carried,
                "not_carried": not_carried,
                "sentences_left_out": left_out,
                "chains": {k: v for k, v in shelf.chains.items() if k in carried.values()},
            },
            indent=1,
        ) + "\n"
    )
    print(f"kernels written: {len(carried)}; not carried: {len(not_carried)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
