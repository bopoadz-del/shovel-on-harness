"""Write data/formulas.json: the Shovel's calculators and knowledge-base formulas as harness formulas.

Each registered calculator is run many times on numbers that record their own arithmetic (scripts/symbolic.py).
The runs give its branches; each numeric result becomes one harness formula, checked against the calculator's own
figures on inputs it was not derived from. A later result that contains an earlier one calls it by its dotted name.
Every test is the calculator's own answer. What cannot be a formula goes to data/NOT_CARRIED.md with the reason.

    python scripts/formulas_from_registry.py --shovel <path to the-shovel> --out data
"""

from __future__ import annotations

import argparse
import ast
import dataclasses
import hashlib
import inspect
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import symbolic as sym  # noqa: E402
from kharness.formulas import (  # noqa: E402
    MAX_EXPRESSION_CHARS,
    MAX_MAGNITUDE,
    FormulaError,
    FormulaRegistry,
    formula_from_draft,
)

NUMERIC = ("number", "integer", "flag")  # a flag is given as 1 (yes) or 0 (no)
FLAG_UNIT = "1 yes, 0 no"
RUNS = 400  # runs a calculator's branches are read from
CHECKS = 200  # further inputs each formula is compared with the calculator on
MIN_TESTS, MAX_TESTS = 5, 12
NAME = re.compile(r"[^A-Za-z0-9_]+")


class NotCarried(Exception):
    pass


# ---------- inputs ----------


def _three_figures(x: float) -> float:
    return float(f"{x:.3g}") if x else 0.0


def sample(rng: random.Random, params: dict[str, Any], given: list[str]) -> dict[str, float]:
    """One set of inputs inside the declared ranges. Now and then two inputs of one unit are equal or a bound."""
    out: dict[str, float] = {}
    for name in given:
        p = params[name]
        if p.kind == "flag":
            out[name] = float(rng.random() < 0.5)
            continue
        lo = 0.0 if p.lo is None else float(p.lo)
        hi = max(1000.0, lo * 100) if p.hi is None else float(p.hi)
        top = min(hi, 1e6) if lo < 1e6 else hi
        roll = rng.random()
        same = [out[n] for n in out if params[n].unit == p.unit and lo <= out[n] <= hi]
        if roll < 0.1 and same:
            v = rng.choice(same)
        elif roll < 0.17 and not p.above_lo:
            v = lo
        elif roll < 0.22 and hi <= 1e6:
            v = hi
        else:
            floor = max(lo, top * 1e-5, 1e-3)
            v = _three_figures(10 ** rng.uniform(math.log10(floor), math.log10(max(top, floor * 1.0001))))
            v = min(max(v, lo), hi)
            if p.above_lo and v <= lo:
                v = _three_figures(lo + (top - lo) * rng.uniform(0.01, 1)) or top
        if p.kind == "integer":
            v = float(max(math.ceil(lo), min(round(v), math.floor(hi))))
        out[name] = v
    return out


# ---------- one run ----------


def _flat(result: Any, prefix: str = "") -> dict[str, Any]:
    if dataclasses.is_dataclass(result) and not isinstance(result, type):
        result = {f.name: getattr(result, f.name) for f in dataclasses.fields(result)}
    elif hasattr(result, "model_dump") and not isinstance(result, dict):
        result = result.model_dump()
    if isinstance(result, dict):
        if not prefix and ("error" in result or "missing" in result):
            return {"error": str(result.get("error") or f"missing: {result.get('missing')}")}
        if prefix and set(result) >= {"value"} and isinstance(result["value"], (int, float)):
            return {prefix: result["value"]}
        out: dict[str, Any] = {}
        for key, value in result.items():
            out.update(_flat(value, f"{prefix}_{key}" if prefix else str(key)))
        return out
    return {prefix or "result": result}


def _number(x: Any) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def run_plain(fn: Any, values: dict[str, float], kinds: dict[str, str]) -> dict[str, Any]:
    """The calculator's own answer: its figures by name, or {"error": why}."""
    args = {k: (int(v) if kinds[k] == "integer" else bool(v) if kinds[k] == "flag" else v) for k, v in values.items()}
    try:
        flat = _flat(fn(**args))
    except Exception as exc:  # the calculator refused by raising
        return {"error": f"{type(exc).__name__}: {exc}"}
    if "error" in flat:
        return flat
    return {k: float(v) for k, v in flat.items() if _number(v)}


def run_traced(fn: Any, values: dict[str, float], prefix: str) -> tuple[list, dict[str, Any]]:
    args = {k: sym.Sym(v, ("in", k)) for k, v in values.items()}
    with sym.traced(prefix) as trace:
        try:
            flat = _flat(fn(**args))
        except sym.Unsupported:
            raise
        except sym.NoFigure as exc:
            return trace.path, {"error": str(exc)}
        except Exception as exc:
            return trace.path, {"error": f"{type(exc).__name__}: {exc}"}
    if trace.lookups:
        raise sym.Unsupported("reads a table by one of its inputs: a formula holds no table")
    if "error" in flat:
        return trace.path, flat
    return trace.path, {k: sym.node_of(v) for k, v in flat.items() if _number(v) or isinstance(v, sym.Sym)}


# ---------- one calculator ----------


def identifier(text: str) -> str:
    name = NAME.sub("_", text).strip("_")
    return name if name[:1].isalpha() or name[:1] == "_" else f"f_{name}"


def words(cond: tuple) -> str:
    return sym.emit(cond)[1:-1] if cond[0] in ("cmp", "and", "or") else sym.emit(cond)


def derive(spec: Any, params: dict[str, Any], prefix: str, commit: str) -> tuple[list[dict], list[dict], dict]:
    """(formulas, refusals, facts) of one calculator; raises NotCarried with the reason."""
    fn = inspect.unwrap(spec.fn)
    kinds = {n: p.kind for n, p in params.items()}
    required = [n for n, p in params.items() if p.required]
    stuck = [f"{n} ({kinds[n]})" for n in required if kinds[n] not in NUMERIC]
    if stuck:
        raise NotCarried(f"takes {', '.join(stuck)}: a harness formula takes numbers only")
    numeric = [n for n, p in params.items() if kinds[n] in NUMERIC]
    if not numeric:
        raise NotCarried("takes no number: it gives fixed values, which a formula does not hold")
    with_default = [n for n in numeric if not params[n].required and params[n].default is not None]
    plain_first = [n for n in numeric if params[n].required or n in with_default]
    first = list(plain_first)
    for group in spec.required_groups:  # one of each set of alternatives
        if not set(group) & set(first):
            first += [n for n in group if n in numeric][:1]
    first = [n for n in numeric if n in first]
    # then each further input on its own, then all of them: a result only some inputs give is still found
    sets = [first, plain_first] + [[n for n in numeric if n in first or n == extra] for extra in numeric if extra not in first]
    sets.append(numeric)
    sets = [s for i, s in enumerate(sets) if s and s not in sets[:i]]
    seed = int(hashlib.sha256(spec.name.encode()).hexdigest()[:12], 16)
    results: dict[str, tuple[tuple, list[str], list[tuple[dict, float]]]] = {}
    refusals: dict[tuple[str, str], dict] = {}
    facts = {"runs": 0}
    why_nothing = ""
    for given in sets:
        if not given:
            continue
        rng = random.Random(seed + len(given))
        tree: dict = {}
        plain: list[tuple[dict, dict]] = []
        runs = RUNS if given is sets[0] else RUNS // 2
        for _ in range(runs):
            values = sample(rng, params, given)
            try:
                path, leaf = run_traced(fn, values, prefix)
            except sym.Unsupported as exc:
                raise NotCarried(str(exc)) from None
            try:
                sym.add_run(tree, path, leaf)
            except sym.Inconsistent as exc:
                raise NotCarried(f"its branches cannot be read as conditions on its inputs ({exc})") from None
            plain.append((values, run_plain(fn, values, kinds)))
        facts["runs"] += runs
        for conds, message in sym.branches(tree, lambda leaf: leaf.get("error")):
            when = " and ".join(words(c) for c in conds) or "always"
            refusals.setdefault((when, message), {"calculator": spec.name, "when": when, "says": message})
        ok = [(v, got) for v, got in plain if "error" not in got]
        if not ok:
            why_nothing = "refuses every input set tried inside its declared ranges: " + plain[0][1]["error"][:160]
            continue
        names: list[str] = []
        for _, got in ok:
            names += [n for n in got if n not in names]
        for out_name in names:
            if out_name in results:
                continue
            node = sym.assemble(tree, lambda leaf, o=out_name: leaf.get(o) if "error" not in leaf else None)
            if node is None or node[0] == "in" or not sym.inputs_of(node):
                continue  # a fixed value, an input handed back, or a figure the runs lost track of: no formula
            if any(node == other for other, _, _ in results.values()):
                continue  # the same figure under a second name
            cases = [(v, got[out_name]) for v, got in ok if out_name in got and abs(got[out_name]) <= 1e15]
            results[out_name] = (node, given, cases)
    if not results:
        raise NotCarried(why_nothing or "gives no figure worked out from its numeric inputs")

    declared = list(spec.outputs)
    order = sorted(results, key=lambda n: (declared.index(n) if n in declared else len(declared), n))
    source = f"the-shovel {spec.name} @{commit}" + (f"; {spec.standard}" if spec.standard else "")
    held = [n for n in params if n not in numeric and not params[n].required]
    formulas = []
    for out_name in order:
        node, given, cases = results[out_name]
        used = [n for n in given if n in sym.inputs_of(node)]
        note = source
        left_out = [n for n in params if n not in used and n not in held and kinds[n] in NUMERIC and n not in given]
        if held or left_out:
            note += "; not given, so as the calculator has them by default: " + ", ".join(held + left_out)
        formulas.append(
            {
                "calculator": spec.name,
                "output": out_name,
                "node": node,
                "inputs": [
                    {
                        "name": n,
                        "unit": FLAG_UNIT if kinds[n] == "flag" else params[n].unit or "-",
                        **({"min": 0, "max": 1} if kinds[n] == "flag" else {}),
                        **({"min": params[n].lo} if params[n].lo is not None else {}),
                        **({"max": params[n].hi} if params[n].hi is not None and params[n].hi <= MAX_MAGNITUDE else {}),
                    }
                    for n in used
                ],
                "unit": (spec.outputs.get(out_name) or "-")[:40],
                "cases": [({n: v[n] for n in used}, expected) for v, expected in cases],
                "source": note[:500],
            }
        )
    for name, p in params.items():
        if p.above_lo and p.lo is not None:
            refusals.setdefault(
                (name, "above"), {"calculator": spec.name, "when": f"{name} <= {p.lo:g}", "says": f"{p.label or name} must be more than {p.lo:g}"}
            )
    return formulas, list(refusals.values()), facts


# ---------- the knowledge base's formulas ----------

_KB_WORDS = {"Max": "max", "Min": "min", "Abs": "abs"}


class _KB(ast.NodeTransformer):
    def visit_Call(self, node: ast.Call) -> ast.AST:
        self.generic_visit(node)
        name = node.func.id if isinstance(node.func, ast.Name) else ""
        if name in ("ceiling", "floor") and len(node.args) == 1:
            x = node.args[0]
            down = ast.BinOp(ast.UnaryOp(ast.USub(), x) if name == "ceiling" else x, ast.FloorDiv(), ast.Constant(1))
            return ast.UnaryOp(ast.USub(), down) if name == "ceiling" else down
        if name in _KB_WORDS:
            node.func = ast.Name(_KB_WORDS[name], ast.Load())
        return node

    def visit_Name(self, node: ast.Name) -> ast.AST:
        return ast.Constant(math.pi) if node.id == "pi" else node


def kb_formula(entry: dict, evaluate: Any, commit: str) -> dict:
    variables = entry.get("variables") or {}
    try:
        tree = _KB().visit(ast.parse(entry["expression"], mode="eval"))
        expression = ast.unparse(ast.fix_missing_locations(tree))
    except SyntaxError as exc:
        raise NotCarried(f"its expression does not parse: {exc.msg}") from None
    rename = {v: identifier(v) for v in variables}
    used = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in variables]
    used = list(dict.fromkeys(used))
    rng = random.Random(int(hashlib.sha256(entry["id"].encode()).hexdigest()[:12], 16))
    cases = []
    for _ in range(CHECKS * 3):
        values = {v: _three_figures(10 ** rng.uniform(-1, 3)) for v in used}
        try:
            got = evaluate(entry["id"], **values)
        except Exception:
            continue
        result = got.get("result", got.get("value")) if isinstance(got, dict) else got
        if _number(result):
            cases.append(({rename[v]: x for v, x in values.items()}, float(result)))
        if len(cases) >= CHECKS:
            break
    if len(cases) < MIN_TESTS:
        raise NotCarried("the knowledge base's own evaluator gives no figure for it on the inputs tried")
    if rename != {v: v for v in variables}:
        tree = ast.parse(expression, mode="eval")
        for n in ast.walk(tree):
            if isinstance(n, ast.Name) and n.id in rename:
                n.id = rename[n.id]
        expression = ast.unparse(tree)
    prov = entry.get("provenance") or {}
    unit = str((entry.get("thresholds") or {}).get("unit") or "-")[:40]
    return {
        "calculator": entry["id"],
        "output": "result",
        "expression": expression,
        "inputs": [{"name": rename[v], "unit": str(variables[v].get("unit") or "-")[:40]} for v in used],
        "unit": unit,
        "cases": cases,
        "source": (
            f"the-shovel construction_kb {entry['id']} @{commit}: {entry.get('title', '')}; "
            f"{prov.get('source', '')}; credibility tier {entry.get('credibility_tier')}"
        )[:500],
    }


# ---------- names, calls, the harness's own check ----------


def name_all(found: list[dict]) -> None:
    """A formula is named after its result; where two results share a name, after its calculator too."""
    count: dict[str, int] = {}
    for f in found:
        count[f["output"]] = count.get(f["output"], 0) + 1
    taken: set[str] = set()
    for f in found:
        own = identifier(f["calculator"])
        name = own if f["output"] == "result" else identifier(f["output"])
        if f["output"] != "result" and (count[f["output"]] > 1 or name in taken):
            name = f"{own}_{name}"
        name = name[:64]
        if name in taken:
            name = (name[:55] + "_" + hashlib.sha256(f"{own}.{f['output']}".encode()).hexdigest()[:8])[:64]
        taken.add(name)
        f["name"] = name


def write_expression(f: dict, calls: dict[tuple, str]) -> None:
    """Formula text; a result that holds an earlier result of its calculator calls it by its dotted name."""
    if "node" not in f:
        return
    usable = {n: c for n, c in calls.items() if n in sym.subnodes(f["node"]) and n != f["node"]}
    f["expression"] = sym.emit(f["node"], usable)
    called = sym.inputs_of(_parsed_inputs(f["expression"]))
    f["inputs"] = [i for i in f["inputs"] if i["name"] in called]
    f["cases"] = [({k: v for k, v in c.items() if k in called}, e) for c, e in f["cases"]]


def places(x: float) -> int:
    """Decimal places of a figure as the calculator gave it."""
    text = repr(float(x))
    return 0 if "e" in text else len(text.split(".")[1].rstrip("0"))


TIE_SHARE = 0.02  # at most this share of a formula's cases may be last-place ties


def _parsed_inputs(expression: str) -> tuple:
    names = [n.id for n in ast.walk(ast.parse(expression, mode="eval")) if isinstance(n, ast.Name)]
    return ("fn", "x", *(("in", n) for n in dict.fromkeys(names)))


def draft(f: dict, tests: list[tuple[dict, float]]) -> dict:
    return {
        "name": f["name"],
        "namespace": "enterprise",
        "quantity": f["name"],
        "unit": f["unit"] or "-",
        "inputs": f["inputs"],
        "expression": f["expression"],
        "tests": [{"inputs": c, "expected": e, "tolerance": max(1e-9, abs(e) * 1e-9)} for c, e in tests],
        "source": f["source"],
    }


def spread(cases: list[tuple[dict, float]]) -> list[tuple[dict, float]]:
    """Tests picked across the range of results the calculator gave."""
    ranked = sorted(cases, key=lambda c: c[1])
    if len(ranked) <= MAX_TESTS:
        return ranked
    step = (len(ranked) - 1) / (MAX_TESTS - 1)
    return [ranked[round(i * step)] for i in range(MAX_TESTS)]


def admit(found: list[dict]) -> tuple[list[dict], list[tuple[dict, str]]]:
    """Load each formula into a fresh harness registry and compare it with every figure its calculator gave."""
    registry = FormulaRegistry()
    kept, refused = [], []
    calls: dict[str, dict[tuple, str]] = {}
    for f in found:
        try:
            write_expression(f, calls.setdefault(f["calculator"], {}))
            if len(f["expression"]) > MAX_EXPRESSION_CHARS:  # the harness's own limit
                raise FormulaError(
                    f"its expression is {len(f['expression'])} characters; the harness takes {MAX_EXPRESSION_CHARS}"
                )
            if len(f["cases"]) < MIN_TESTS:
                raise FormulaError(f"the calculator gave it on {len(f['cases'])} input sets; a formula needs {MIN_TESTS}")
            trial = formula_from_draft(
                {k: v for k, v in draft(f, f["cases"][:1]).items() if k != "namespace"}, "enterprise", "the-shovel"
            )
            registry._formulas[trial.qualified] = trial  # held only to compare it; saved below through its tests
            good, wrong, ties = [], [], 0
            for case, expected in f["cases"]:
                try:
                    got = registry.evaluate(trial, case)
                except FormulaError as exc:
                    if "allowed magnitude" in str(exc):
                        continue  # a figure on the way is beyond what the harness holds: not a case it can run
                    got = str(exc)
                if isinstance(got, float) and math.isclose(got, expected, rel_tol=1e-9, abs_tol=1e-9):
                    good.append((case, expected))
                elif isinstance(got, float) and abs(got - expected) <= 1.000001 * 10.0 ** -max(places(got), places(expected)):
                    # an exact half: the calculator rounds it on decimal figures, a formula on binary ones
                    ties += 1
                else:
                    wrong.append((case, expected, got))
            registry._formulas.pop(trial.qualified)
            if ties > TIE_SHARE * len(f["cases"]):
                raise FormulaError(f"differs from the calculator in the last place on {ties} of {len(f['cases'])} input sets")
            f["ties"] = ties
            if wrong:
                case, expected, got = wrong[0]
                raise FormulaError(
                    f"the script could not follow its arithmetic: what it read differs from the calculator on {len(wrong)} of {len(f['cases'])} input sets"
                    f" (first: {case} gives {expected}, the formula {got})"
                )
            if len(good) < MIN_TESTS:
                raise FormulaError(f"the harness can run it on {len(good)} of the input sets; a formula needs {MIN_TESTS}")
            d = draft(f, spread(good))
            registry.save(formula_from_draft({k: v for k, v in d.items() if k != "namespace"}, "enterprise", "the-shovel"))
            kept.append(d)
            if "node" in f and f["node"][0] not in ("in", "c"):
                args = ", ".join(f"{i['name']}={i['name']}" for i in f["inputs"])
                calls[f["calculator"]].setdefault(f["node"], f"enterprise.{f['name']}({args})")
        except FormulaError as exc:
            refused.append((f, str(exc)))
    return kept, refused


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shovel", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--cases", type=Path, help="corrected answers (data/corrected_cases.json)")
    args = ap.parse_args()
    shovel = args.shovel.resolve()
    sys.path.insert(0, str(shovel))
    from app.lib import formula_registry as fr

    commit = subprocess.run(["git", "-C", str(shovel), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    specs = fr.all_specs()
    found: list[dict] = []
    not_carried: list[dict] = []
    refusals: list[dict] = []
    facts: dict[str, dict] = {}
    for spec in specs:
        try:
            formulas, refuse, fact = derive(spec, fr.parameters(spec), "app", commit)
            found += formulas
            refusals += refuse
            facts[spec.name] = fact
        except NotCarried as exc:
            not_carried.append({"id": f"formula:{spec.name}", "kind": "calculator", "reason": str(exc)})

    from app.blocks import _knowledge as kb

    kb_entries = [e for e in json.loads((shovel / "app/knowledge/construction_kb.json").read_text())["entries"] if e["type"] == "formula"]
    for entry in kb_entries:
        try:
            found.append(kb_formula(entry, kb.evaluate, commit))
        except NotCarried as exc:
            not_carried.append({"id": entry["id"], "kind": "knowledge-base formula", "reason": str(exc)})

    name_all(found)
    kept, refused = admit(found)
    if args.cases:  # answers the owner corrected: a formula that gives the old answer is not carried
        defaults = {s.name: {n: p.default for n, p in fr.parameters(s).items()} for s in specs}
        check = FormulaRegistry()
        check.load([{**d, "author": "the-shovel"} for d in kept], seed=True)
        for case in json.loads(args.cases.read_text())["cases"]:
            f = next((f for f in found if f["calculator"] == case["calculator"] and f["output"] == case["result"]), None)
            d = next((d for d in kept if f and d["name"] == f["name"]), None)
            if d is None:
                continue
            inputs = {i["name"]: case.get("inputs", {}).get(i["name"], defaults[case["calculator"]].get(i["name"])) for i in d["inputs"]}
            got = check.evaluate(check.get("enterprise." + d["name"]), inputs)
            if not math.isclose(got, case["right_answer"], rel_tol=1e-9, abs_tol=1e-9):
                why = (f"the Shovel at {commit} gives {got:g} for the corrected case \"{case['case']}\"; the right answer is "
                       f"{case['right_answer']:g}. Carried once the Shovel's calculator is corrected")
                dependants = {x["name"] for x in kept if f"enterprise.{d['name']}(" in x["expression"]} | {d["name"]}
                for g in found:
                    if g.get("name") in dependants and not any(g is r for r, _ in refused):
                        refused.append((g, why if g is f else f"calls enterprise.{d['name']}, which is not carried: " + why))
                kept = [x for x in kept if x["name"] not in dependants]
    gone = {id(f) for f, _ in refused}
    kept_found = [f for f in found if id(f) not in gone]
    kept_names = {d["name"] for d in kept}
    by_calc: dict[str, list[str]] = {}
    for f in found:
        if f["name"] in kept_names:
            by_calc.setdefault(f["calculator"], []).append(f["name"])
    for f, why in refused:
        whole = f["calculator"] not in by_calc
        not_carried.append(
            {
                "id": (f"formula:{f['calculator']}" if "node" in f else f["calculator"]) + ("" if whole else f" (result {f['output']})"),
                "kind": ("calculator" if "node" in f else "knowledge-base formula") + ("" if whole else " result"),
                "reason": why,
            }
        )
    seen: set[str] = set()
    not_carried = [n for n in not_carried if not (n["id"] in seen or seen.add(n["id"]))]

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    (out / "formulas.json").write_text(json.dumps(kept, indent=1) + "\n")
    index = {
        "shovel_commit": commit,
        "calculators": len(specs),
        "knowledge_base_formulas": len(kb_entries),
        "carried": {c: names for c, names in sorted(by_calc.items())},
        "results": {c: {f["output"]: f["name"] for f in kept_found if f["calculator"] == c} for c in sorted(by_calc)},
        "not_carried": sorted(not_carried, key=lambda n: n["id"]),
        "refusals": sorted((r for r in refusals if r["calculator"] in by_calc), key=lambda r: (r["calculator"], r["when"])),
        "last_place_ties": {d["name"]: f["ties"] for f, d in zip(kept_found, kept) if f.get("ties")},
    }
    (out / "formulas_index.json").write_text(json.dumps(index, indent=1) + "\n")
    whole = [n for n in not_carried if not n["kind"].endswith("result")]
    carried_ids = len(by_calc)
    print(f"formulas written: {len(kept)}")
    print(f"calculators and knowledge-base formulas carried: {carried_ids}; not carried: {len(whole)}; "
          f"together {carried_ids + len(whole)} of {len(specs)} + {len(kb_entries)}")
    return 0 if carried_ids + len(whole) == len(specs) + len(kb_entries) else 1


if __name__ == "__main__":
    raise SystemExit(main())
