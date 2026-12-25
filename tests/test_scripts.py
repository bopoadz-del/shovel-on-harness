"""Each script, run on two different inputs. The Shovel is read from the path in SHOVEL (a checkout of the-shovel).

    SHOVEL=<path to the-shovel> python -m pytest tests
"""

from __future__ import annotations

import ast
import json
import os
import sys
from pathlib import Path

import pytest
from kharness.formulas import FormulaRegistry

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SHOVEL = Path(os.environ["SHOVEL"]).resolve()
sys.path[:0] = [str(ROOT / "scripts"), str(SHOVEL)]

import calculators_from_registry as cfr  # noqa: E402
import company  # noqa: E402
import coverage as coverage_script  # noqa: E402
import files_from_knowledge  # noqa: E402
import formulas_from_registry as ffr  # noqa: E402
import kernels_from_packs  # noqa: E402
import questions_from_data  # noqa: E402
import stand_in_model  # noqa: E402
import symbolic as sym  # noqa: E402
from app.lib import formula_registry as fr  # noqa: E402

INDEX = json.loads((DATA / "formulas_index.json").read_text())
CARRIED = sorted(INDEX["carried"])
REGISTERED = sorted(set(CARRIED) & {s.name for s in fr.all_specs()})  # the calculators among them
PROGRAMS = sorted(json.loads((DATA / "calculators_index.json").read_text())["carried"])
QUESTIONS = json.loads((DATA / "questions.json").read_text())["questions"]
ROUTES = json.loads((DATA / "routes.json").read_text())


@pytest.mark.parametrize("values", [{"a": 3.0, "b": 4.0}, {"a": -2.5, "b": 0.5}])
def test_a_traced_run_writes_the_expression_it_ran(values):
    trace = sym.Trace()
    sym.Trace.current = trace
    a, b = (sym.Sym(v, ("in", n)) for n, v in values.items())
    result = (a * b + 2) / (b if a > 0 else b * 2)
    expression = sym.emit(sym.node_of(result))
    assert eval(expression, {}, dict(values)) == pytest.approx(float(result))
    assert sorted(sym.inputs_of(sym.node_of(result))) == ["a", "b"]


@pytest.mark.parametrize("calculator", [REGISTERED[0], REGISTERED[len(REGISTERED) // 2]])
def test_a_calculator_becomes_formulas_that_give_its_own_answers(calculator):
    spec = next(s for s in fr.all_specs() if s.name == calculator)
    found, _refusals, _facts = ffr.derive(spec, fr.parameters(spec), "app", "test")
    ffr.name_all(found)
    kept, _refused = ffr.admit(found)
    assert kept
    registry = FormulaRegistry()
    registry.load([{**d, "author": "test"} for d in kept], seed=True)  # the load runs every test of every formula
    assert all(len(d["tests"]) >= ffr.MIN_TESTS for d in kept)


@pytest.mark.parametrize("calculator", [PROGRAMS[0], PROGRAMS[-1]])
def test_a_program_is_lifted_out_of_the_shovel_and_answers_as_it_did(calculator, tmp_path):
    spec = next(s for s in fr.all_specs() if s.name == calculator)
    text, formulas, _packages = cfr.lift_calculator(spec, fr.parameters(spec), None, SHOVEL, "test")
    imported = [n for n in ast.walk(ast.parse(text)) if isinstance(n, (ast.Import, ast.ImportFrom))]
    roots = {(n.module if isinstance(n, ast.ImportFrom) else n.names[0].name).split(".")[0] for n in imported}
    assert roots <= set(sys.stdlib_module_names)  # nothing of the Shovel, and no package the image lacks
    (tmp_path / f"{calculator}.py").write_text(text)
    drafts = [
        {
            "name": f["output"], "namespace": "enterprise", "quantity": f["output"], "unit": f["unit"], "inputs": f["inputs"],
            "calculator": {"file": f"calculators/{calculator}.py", "function": cfr.ENTRY, "result": f["output"]},
            "tests": [{"inputs": c, "expected": e, "tolerance": max(1e-9, abs(e) * 1e-9)} for c, e in f["cases"]],
            "source": f["source"],
        }
        for f in formulas
    ]
    kept, refused = cfr.checked(tmp_path, drafts)  # every test, through the harness's own child process
    assert kept and not refused and all(len(d["tests"]) >= ffr.MIN_TESTS for d in kept)


@pytest.mark.parametrize("text, codes", [("priced at 120 SAR per m3", "SAR"), ("a ratio of 0.45 by mass", "none stated")])
def test_a_file_header_names_the_currency_its_text_states(text, codes):
    assert files_from_knowledge.currencies(text) == codes
    head = files_from_knowledge.header("the-shovel x", "2026-01-01", text, 2)
    assert head.splitlines()[:4] == ["Source: the-shovel x", "Date: 2026-01-01", f"Currency: {codes}", "Credibility tier: 2"]


@pytest.fixture(scope="module")
def shelf():
    return kernels_from_packs.Shelf(DATA)


@pytest.mark.parametrize("calculator", [CARRIED[1], CARRIED[-1]])
def test_a_teaching_keeps_what_the_harness_has_and_leaves_out_what_it_has_not(shelf, calculator):
    kept, left = kernels_from_packs.carried_text(f"Use formula:{calculator} for it. Then call tool:generate_wbs to draw it.", shelf)
    assert len(kept) == 1 and "enterprise." + shelf.by_calculator[calculator][0] in kept[0]
    assert left == ["Then call tool:generate_wbs to draw it."]
    for example in kernels_from_packs.examples_of(shelf.by_calculator[calculator][:1], shelf):
        got = shelf.registry.evaluate(shelf.registry.get(example["formula"]), example["inputs"])
        assert got == pytest.approx(example["expected"], abs=example["tolerance"])


@pytest.mark.parametrize(
    "reason, group",
    [
        ("takes bidders (table), weights (table): a harness formula takes numbers only", "a harness formula takes numbers only"),
        ("its expression is 4868 characters; the harness takes 2000", "its expression is N characters; the harness takes N"),
    ],
)
def test_reasons_are_grouped_without_what_is_particular_to_one_item(reason, group):
    assert coverage_script.group(reason) == group
    assert coverage_script.bare("teaching formula:x") == coverage_script.bare("formula:x") == "x"


@pytest.mark.parametrize("value, written", [(26762.5, "26762.5"), (0.4444444444, "0.444444")])
def test_a_figure_is_written_the_same_in_the_question_set_and_by_the_stand_in(value, written):
    assert questions_from_data.figure(value) == stand_in_model.figure(value) == written


@pytest.mark.parametrize("question", [QUESTIONS[0], QUESTIONS[-1]])  # a chain of formulas, and a kernel with a calculator
def test_the_stand_in_takes_the_named_route_and_writes_only_what_a_tool_returned(question):
    route = ROUTES[question["id"]]
    units = {f["name"]: {i["name"]: i["unit"] for i in f["inputs"]} for f in company.formulas(DATA)}
    by_question = {question["question"]: route}
    messages = [{"role": "user", "content": question["question"]}]
    assert json.loads(stand_in_model.reply({"messages": messages}, by_question, units)["content"])["in_scope"] is True
    registry = company.registry(DATA)
    for n, step in enumerate(route):
        call = stand_in_model.reply({"messages": messages, "tools": [{}]}, by_question, units)["tool_calls"][0]["function"]
        arguments = json.loads(call["arguments"])
        if "kernel" in step:
            assert (call["name"], arguments["name"]) == ("load_kernel", step["kernel"])
            result = {"name": step["kernel"]}
        elif "file" in step:
            assert call["name"] == "grep"
            result = [{"file_id": "f", "text": step["find"], "pointer": "p"}]
        else:
            assert (call["name"], arguments["name"]) == ("call_formula", step["formula"])
            output = registry.evaluate(registry.get(step["formula"]), {k: v["value"] for k, v in arguments["inputs"].items()})
            result = {"call_id": f"calc_{n}", "output": output, "unit": "u"}
        messages.append({"role": "tool", "content": json.dumps(result)})
    answer = stand_in_model.reply({"messages": messages, "tools": [{}]}, by_question, units)["content"]
    assert question["expect"]["figures"][0] in answer and f"[[calc:calc_{len(route) - 1}]]" in answer
