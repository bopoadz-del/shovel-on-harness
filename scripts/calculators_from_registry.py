"""Write data/calculators/<name>.py and data/calculator_formulas.json: the Shovel's calculators that are programs.

A calculator that could not be written as one expression (data/formulas_index.json says which, and why) and takes
numbers only is lifted out of the Shovel as it is: its function and only the definitions it needs, found by
reading the Shovel's source. The file imports the standard library and the packages listed in
data/calculators.requirements.txt, and nothing of the Shovel. Each result becomes a harness formula that names
the file, with tests that are the Shovel's own answers; every test is then run through the harness's own child
process on the file written, and a result that does not match is not carried.

    python scripts/calculators_from_registry.py --shovel <path to the-shovel> --out data
"""

from __future__ import annotations

import argparse
import ast
import builtins
import hashlib
import importlib
import importlib.metadata
import inspect
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import formulas_from_registry as ffr  # noqa: E402
from formulas_from_registry import NotCarried  # noqa: E402

from kharness.calculators import Calculators  # noqa: E402
from kharness.formulas import MAX_MAGNITUDE, Calculator, FormulaError, FormulaRegistry  # noqa: E402

SAMPLES = 300  # input sets tried per set of inputs
ENTRY = "calculate"  # the function of each file that the formulas name
RESULT_ID = re.compile(r"^formula:(\w+)(?: \(result (\w+)\))?$")


# ---------- lifting a function out of the Shovel ----------


class Lift:
    """A function of the Shovel and the definitions it needs, as one file that imports nothing of the Shovel."""

    def __init__(self, shovel: Path) -> None:
        self.shovel = str(shovel)
        self.parsed: dict[str, tuple[str, dict[str, ast.stmt]]] = {}
        self.seen: dict[tuple[str, str], None] = {}
        self.owner: dict[str, str] = {}  # a name in the file -> the Shovel module it came from
        self.imports: list[str] = []
        self.body: list[str] = []
        self.packages: set[str] = set()

    def ours(self, module: Any) -> bool:
        return (getattr(module, "__file__", None) or "").startswith(self.shovel)

    def module(self, module: Any) -> tuple[str, dict[str, ast.stmt]]:
        """A Shovel module's source and its top-level names, each with the statement that binds it."""
        if module.__name__ not in self.parsed:
            source = Path(module.__file__).read_text(encoding="utf-8")
            names: dict[str, ast.stmt] = {}

            def bind(statements: list[ast.stmt]) -> None:
                for node in statements:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        names[node.name] = node
                    elif isinstance(node, (ast.Import, ast.ImportFrom)):
                        for alias in node.names:
                            names[alias.asname or alias.name.split(".")[0]] = node
                    elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                        for target in targets:
                            for leaf in ast.walk(target):
                                if isinstance(leaf, ast.Name):
                                    names[leaf.id] = node
                    elif isinstance(node, (ast.If, ast.Try)):
                        bind(node.body + node.orelse + [s for h in getattr(node, "handlers", []) for s in h.body])

            bind(ast.parse(source).body)
            self.parsed[module.__name__] = (source, names)
        return self.parsed[module.__name__]

    def need(self, module: Any, name: str) -> None:
        key = (module.__name__, name)
        if key in self.seen:
            return
        self.seen[key] = None
        source, names = self.module(module)
        node = names.get(name)
        if node is None:
            if hasattr(builtins, name):
                return
            raise NotCarried(f"uses {name} of {module.__name__}, which that file does not define in plain sight")
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            self.imported(module, name, node)
            return
        if self.owner.setdefault(name, module.__name__) != module.__name__:
            raise NotCarried(f"needs two different things named {name} ({self.owner[name]} and {module.__name__})")
        kept = []
        for decorator in getattr(node, "decorator_list", []):
            root = next(n.id for n in ast.walk(decorator) if isinstance(n, ast.Name))
            bound = names.get(root)
            outside = isinstance(bound, (ast.Import, ast.ImportFrom)) and not self.from_shovel(module, bound)
            if outside or (bound is None and hasattr(builtins, root)):
                kept.append(decorator)  # the Shovel's own decorators register a function; they do not change it
        dropped = [d for d in getattr(node, "decorator_list", []) if d not in kept]
        skip = {id(n) for d in dropped for n in ast.walk(d)}
        for leaf in ast.walk(node):
            if isinstance(leaf, ast.Name) and id(leaf) not in skip and leaf.id != name and leaf.id in names:
                self.need(module, leaf.id)
        text = ast.get_source_segment(source, node)
        self.body.append("".join(f"@{ast.get_source_segment(source, d)}\n" for d in kept) + text)

    def from_shovel(self, module: Any, node: ast.Import | ast.ImportFrom) -> bool:
        if isinstance(node, ast.Import):
            return any(self.ours(importlib.import_module(a.name.split(".")[0])) for a in node.names)
        return node.level > 0 or self.ours(importlib.import_module((node.module or "").split(".")[0]))

    def imported(self, module: Any, name: str, node: ast.Import | ast.ImportFrom) -> None:
        alias = next(a for a in node.names if (a.asname or a.name.split(".")[0]) == name)
        if not self.from_shovel(module, node):
            root = (alias.name if isinstance(node, ast.Import) else node.module or "").split(".")[0]
            if root not in sys.stdlib_module_names:
                self.packages.add(root)
            as_name = f" as {alias.asname}" if alias.asname else ""
            line = f"import {alias.name}{as_name}" if isinstance(node, ast.Import) else f"from {node.module} import {alias.name}{as_name}"
            if line not in self.imports:
                self.imports.append(line)
            return
        if isinstance(node, ast.Import):
            raise NotCarried(f"uses the Shovel module {alias.name} as a whole, which cannot be lifted out by name")
        package = module.__name__ if hasattr(module, "__path__") else module.__name__.rpartition(".")[0]
        source = importlib.import_module("." * node.level + (node.module or ""), package) if node.level else importlib.import_module(node.module)
        if inspect.ismodule(getattr(source, alias.name, None)):
            raise NotCarried(f"uses the Shovel module {source.__name__}.{alias.name} as a whole, which cannot be lifted out by name")
        self.need(source, alias.name)
        if alias.asname and alias.asname != alias.name:
            self.body.append(f"{alias.asname} = {alias.name}")

    def text(self, fn: Any, params: dict[str, Any], given: list[str], source: str) -> str:
        """The whole file: the lifted definitions, then the function the formulas name."""
        module = inspect.getmodule(fn)
        self.need(module, fn.__name__)
        own = [inspect.getsource(ffr._flat), inspect.getsource(ffr._number)]
        for helper in ("_flat", "_number", ENTRY):
            if helper in self.owner:
                raise NotCarried(f"defines {helper}, the name of a function this file needs for itself")
        cast = {"integer": "int({0})", "flag": "bool({0})"}
        arguments = ", ".join(f"{n}={cast.get(params[n].kind, '{0}').format(n)}" for n in given)
        entry = (
            f"def {ENTRY}({', '.join(given)}):\n"
            f'    """The results of {fn.__name__} as numbers by name; a refusal is raised with the calculator\'s own words."""\n'
            f"    flat = _flat({fn.__name__}({arguments}))\n"
            '    if "error" in flat:\n'
            '        raise ValueError(flat["error"])\n'
            "    return {name: float(value) for name, value in flat.items() if _number(value)}\n"
        )
        imports = sorted(set(self.imports) | {"import dataclasses", "import math", "from typing import Any"})
        head = f'"""{source}\n\nWritten by scripts/calculators_from_registry.py from the Shovel\'s own source. Not edited by hand.\n"""\n'
        return "\n\n\n".join([head + "\nfrom __future__ import annotations\n\n" + "\n".join(imports), *self.body, *(s.rstrip() for s in own), entry])


# ---------- one calculator ----------


def lift_calculator(spec: Any, params: dict[str, Any], wanted: set[str] | None, shovel: Path, commit: str) -> tuple[str, list[dict], set[str]]:
    """(the file's text, its formulas without names, the packages it imports); raises NotCarried with the reason."""
    fn = inspect.unwrap(spec.fn)
    kinds = {n: p.kind for n, p in params.items()}
    stuck = [f"{n} ({kinds[n]})" for n, p in params.items() if p.required and kinds[n] not in ffr.NUMERIC]
    if stuck:
        raise NotCarried(f"takes {', '.join(stuck)}: {ffr.WAITS_FOR_INPUTS}")
    numeric = [n for n in params if kinds[n] in ffr.NUMERIC]
    if not numeric:
        raise NotCarried("takes no input, so there is one input set and one answer: a formula needs five tests")
    seed = int(hashlib.sha256(spec.name.encode()).hexdigest()[:12], 16)
    chosen: dict[str, tuple[list[str], list[tuple[dict, float]]]] = {}
    why_nothing = "gives no figure worked out from its numeric inputs"
    for given in ffr.input_sets(spec, params):
        rng = random.Random(seed + len(given))
        runs = [(v, ffr.run_plain(fn, v, kinds)) for v in (ffr.sample(rng, params, given) for _ in range(SAMPLES))]
        ok = [(v, got) for v, got in runs if "error" not in got]
        if not ok:
            why_nothing = "refuses every input set tried inside its declared ranges: " + runs[0][1]["error"][:160]
            continue
        for name in dict.fromkeys(n for _, got in ok for n in got):
            cases = [(v, got[name]) for v, got in ok if name in got and abs(got[name]) <= MAX_MAGNITUDE / 1000]
            fixed = len({e for _, e in cases}) < 2
            echo = any(all(v[n] == e for v, e in cases) for n in given)
            if name not in chosen and len(cases) >= ffr.MIN_TESTS and not fixed and not echo:
                chosen[name] = (given, cases)
    if wanted is not None:
        chosen = {n: c for n, c in chosen.items() if n in wanted}
    if not chosen:
        raise NotCarried(why_nothing)
    sets = {tuple(given) for given, _ in chosen.values()}
    if len(sets) > 1:  # one function, one set of inputs: the widest set whose results are asked for
        widest = max(sets, key=len)
        chosen = {n: c for n, c in chosen.items() if tuple(c[0]) == widest}
    given = next(iter(chosen.values()))[0]
    source = f"the-shovel {spec.name} @{commit}" + (f"; {spec.standard}" if spec.standard else "")
    lift = Lift(shovel)
    text = lift.text(fn, params, given, source)
    formulas = [
        {
            "calculator": spec.name,
            "output": name,
            "unit": (spec.outputs.get(name) or "-")[:40],
            "inputs": [
                {
                    "name": n,
                    "unit": ffr.FLAG_UNIT if kinds[n] == "flag" else params[n].unit or "-",
                    **({"min": 0, "max": 1} if kinds[n] == "flag" else {}),
                    **({"min": params[n].lo} if params[n].lo is not None else {}),
                    **({"max": params[n].hi} if params[n].hi is not None and params[n].hi <= MAX_MAGNITUDE else {}),
                }
                for n in given
            ],
            "cases": ffr.spread(cases),
            "source": source[:500],
        }
        for name, (_, cases) in chosen.items()
    ]
    return text + "\n", formulas, lift.packages


def checked(folder: Path, drafts: list[dict]) -> tuple[list[dict], list[tuple[dict, str]]]:
    """The drafts whose every test the harness's own child process answers as the Shovel did, from the files written."""
    work = Path(tempfile.mkdtemp(prefix="calculators-"))
    try:
        harness = [sys.executable, "-m", "kharness"]
        subprocess.run([*harness, "init", str(work / "company"), "--name", "Calculator check"], check=True, capture_output=True)
        data = work / "company" / "data"
        shutil.copytree(folder, data / "calculators")
        subprocess.run([*harness, "lock-calculators", "--config", str(work / "company" / "harness.json")], check=True, capture_output=True)
        calculators = Calculators(data)
        kept, refused = [], []
        for d in drafts:
            calc = Calculator(**d["calculator"])
            try:
                for test in d["tests"]:
                    got = calculators.run(calc, test["inputs"], d["name"])
                    if abs(got - test["expected"]) > max(test["tolerance"], abs(test["expected"]) * 1e-9):
                        raise FormulaError(f"the file gives {got:g} where the Shovel gave {test['expected']:g}")
                kept.append(d)
            except FormulaError as exc:
                refused.append((d, f"lifted out of the Shovel, it does not give the Shovel's answers: {str(exc)[:240]}"))
        registry = FormulaRegistry(calculators=calculators)
        registry.load([{**d, "author": "the-shovel"} for d in kept], seed=True)  # as a company loads them
        return kept, refused
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shovel", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    shovel, out = args.shovel.resolve(), args.out
    sys.path.insert(0, str(shovel))
    from app.lib import formula_registry as fr

    index = json.loads((out / "formulas_index.json").read_text())
    commit = index["shovel_commit"]
    specs = {s.name: s for s in fr.all_specs()}
    taken = {f["name"] for f in json.loads((out / "formulas.json").read_text())}
    asked: dict[str, set[str] | None] = {}  # calculator -> the results not carried as expressions; None: all of it
    for item in index["not_carried"]:
        m = RESULT_ID.match(item["id"])
        if not m or m.group(1) not in specs or item["reason"].startswith("waits for"):
            continue
        if m.group(2):
            asked.setdefault(m.group(1), set()).add(m.group(2))  # type: ignore[union-attr]
        else:
            asked[m.group(1)] = None

    folder = out / "calculators"
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    drafts: list[dict] = []
    not_carried: list[dict] = []
    packages: set[str] = set()
    for name in sorted(asked):
        try:
            text, formulas, needs = lift_calculator(specs[name], fr.parameters(specs[name]), asked[name], shovel, commit)
        except NotCarried as exc:
            for result in sorted(asked[name] or [None], key=str):
                not_carried.append({"id": f"formula:{name}" + (f" (result {result})" if result else ""), "kind": "calculator" + (" result" if result else ""), "reason": str(exc)})
            continue
        (folder / f"{name}.py").write_text(text, encoding="utf-8")
        packages |= needs
        for f in formulas:
            local = f["output"] if f["output"] not in taken and not any(d["name"] == f["output"] for d in drafts) else f"{name}_{f['output']}"
            drafts.append(
                {
                    "name": ffr.identifier(local)[:64],
                    "namespace": "enterprise",
                    "quantity": ffr.identifier(local)[:64],
                    "unit": f["unit"],
                    "inputs": f["inputs"],
                    "calculator": {"file": f"calculators/{name}.py", "function": ENTRY, "result": f["output"]},
                    "tests": [{"inputs": c, "expected": e, "tolerance": max(1e-9, abs(e) * 1e-9)} for c, e in f["cases"]],
                    "source": f["source"],
                    "_of": name,
                }
            )
        missed = (asked[name] or set()) - {f["output"] for f in formulas}
        for result in sorted(missed):
            not_carried.append({"id": f"formula:{name} (result {result})", "kind": "calculator result", "reason": "the calculator gave it on fewer than five of the input sets tried, or it never changed"})

    kept, refused = checked(folder, [{k: v for k, v in d.items() if k != "_of"} for d in drafts])
    of = {d["name"]: d["_of"] for d in drafts}
    for d, why in refused:
        not_carried.append({"id": f"formula:{of[d['name']]} (result {d['calculator']['result']})", "kind": "calculator result", "reason": why})
    carried: dict[str, dict[str, str]] = {}
    for d in kept:
        carried.setdefault(of[d["name"]], {})[d["calculator"]["result"]] = d["name"]
    for path in sorted(folder.glob("*.py")):
        if path.stem not in carried:
            path.unlink()  # a file no formula names is not shipped
    versions = sorted(f"{p}=={importlib.metadata.version(p)}" for p in packages)
    (out / "calculators.requirements.txt").write_text("".join(v + "\n" for v in versions))
    (out / "calculator_formulas.json").write_text(json.dumps(kept, indent=1) + "\n")
    (out / "calculators_index.json").write_text(
        json.dumps({"shovel_commit": commit, "tried": sorted(asked), "carried": carried, "not_carried": sorted(not_carried, key=lambda n: n["id"])}, indent=1) + "\n"
    )
    print(f"calculators tried: {len(asked)}; files written: {len(carried)}; calculator formulas: {len(kept)}; not carried: {len(not_carried)}; packages: {versions or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
