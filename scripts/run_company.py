"""Start an empty company on the harness, load this repository's data into it, and ask it the question set.

    kharness init <folder> --name <the company's name>      an empty company
    data/files, data/permissions.json                       its files
    data/calculators, kharness lock-calculators             its calculator files, locked
    POST /api/admin/knowledge  the formula files, data/kernels/enterprise/*.json  (publish)
    every question of data/questions.json, through the stand-in model (scripts/stand_in_model.py)

A question passes when its route is the one data/routes.json names, the expected figure is in the answer, every
figure carries a tag and the exit check removed none. Also checks that a figure of every file is found by search
and that the pointer returned opens it.

    python scripts/run_company.py --data data --name "<the company's name>" --work <an empty folder>
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent))
import company as company_data  # noqa: E402
import stand_in_model  # noqa: E402

FIGURE = re.compile(r"(?<![\w.,-])\d{2,}(?:\.\d+)?(?![\w-])")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--name", required=True, help="the company's name")
    ap.add_argument("--work", required=True, type=Path, help="an empty folder for the company")
    args = ap.parse_args()
    data, company = args.data.resolve(), args.work.resolve() / "company"
    model_port, port = free_port(), free_port()
    kharness = [sys.executable, "-m", "kharness"]
    made = subprocess.run(
        [*kharness, "init", str(company), "--name", args.name, "--local-model", "stand-in", "--local-url", f"http://127.0.0.1:{model_port}/v1"],
        capture_output=True, text=True, check=True,
    )
    token = re.search(r"token[^:]*:\s*(\S+)", made.stdout).group(1)
    config = company / "harness.json"
    shutil.copytree(data / "files", company / "data" / "files", dirs_exist_ok=True)
    shutil.copy(data / "permissions.json", company / "data" / "permissions.json")
    company_data.lock_calculators(data, company)  # the calculator files on disk, locked, before the first start
    server = subprocess.Popen([*kharness, "serve", "--config", str(config), "--port", str(port), "--log-level", "warning"])
    failures: list[str] = []
    try:
        base, auth = f"http://127.0.0.1:{port}", {"Authorization": f"Bearer {token}"}
        for _ in range(120):
            try:
                if httpx.get(base + "/api/admin/status", headers=auth, timeout=2).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.5)
        paths = [*(data / n for n in company_data.FORMULA_FILES), *sorted((data / "kernels" / "enterprise").glob("*.json"))]
        files = [("files", (p.name, p.read_bytes(), "application/json")) for p in paths]
        loaded = httpx.post(base + "/api/admin/knowledge", headers=auth, files=files, data={"publish": "true"}, timeout=600)
        answer = loaded.json()
        errors = [i for i in answer.get("items", []) if i.get("error")]
        if loaded.status_code != 200 or errors or not answer.get("published"):
            failures.append(f"knowledge not published: HTTP {loaded.status_code} {json.dumps(errors or answer)[:600]}")
        status = httpx.get(base + "/api/admin/status", headers=auth, timeout=30).json()
        if status.get("files_without_permission_rule"):
            failures.append(f"files no rule covers: {status['files_without_permission_rule'][:5]}")
        known = httpx.get(base + "/api/admin/knowledge", headers=auth, timeout=60).json()
        active = sum(f["status"] == "active" for f in known["formulas"])
        approved = sum(k["status"] == "approved" for k in known["kernels"])
        print(f"published: {active} formulas active, {approved} kernels approved")
    finally:
        server.terminate()
        server.wait(30)
    if failures:
        print("\n".join("FAIL " + f for f in failures))
        return 1

    model = stand_in_model.serve(data, model_port)
    threading.Thread(target=model.serve_forever, daemon=True).start()
    from kharness.cli import _pick_user, load_question_set, restrict_router, score_answer
    from kharness.harness import load_config

    h = load_config(config)
    h.router = restrict_router(h.router, "local")  # the profile init gives the model on your own machines
    user = _pick_user(h, None)

    # every file: a figure of it is found by search, and the pointer returned opens that figure
    session = h.session(user, "files-check")
    opened = 0
    ids = {f["path"]: f["file_id"] for f in session.sandbox.list_files()}
    for path in sorted((data / "files").rglob("*.md")):
        body = path.read_text(encoding="utf-8").split("\n\n", 1)[1]
        found = FIGURE.search(body)
        if not found:
            continue  # a file of words alone holds no figure to find
        file_id = ids[path.relative_to(data / "files").as_posix()]
        hit = next((x for x in session.sandbox.grep(re.escape(found.group(0)), [file_id]) if "text" in x), None)
        text = ""
        if hit:  # open the pointer the search returned: the paragraph it names, read again from the file
            number = int(hit["pointer"].rsplit("#", 1)[1])
            again = session.sandbox.read_span(file_id, number, 1)["paragraphs"]
            text = again[0]["text"] if again and again[0]["pointer"] == hit["pointer"] else ""
        if hit is None or found.group(0) not in text:
            failures.append(f"{path.relative_to(data / 'files')}: figure {found.group(0)} not found by search with a pointer that opens it")
        else:
            opened += 1
    print(f"files: a figure found and opened in {opened}")

    routes = json.loads((data / "routes.json").read_text())
    passed = 0
    for q in load_question_set(data / "questions.json"):
        r = h.ask_once(user, q["question"])
        problems = list(score_answer(q, r.answer, r.declined, r.removed, r.sources))
        kinds = {"grep": "file", "call_formula": "formula", "load_kernel": "kernel"}
        took = [(kinds[t["tool"]], None if t["tool"] == "grep" else t["arguments"].get("name")) for t in r.trace if t["tool"] in kinds]
        named = [("file", None) if "file" in s else ("kernel", s["kernel"]) if "kernel" in s else ("formula", s["formula"]) for s in routes[q["id"]]]
        if took != named:
            problems.append(f"route taken {took} is not the one named {named}")
        if not all(t["ok"] for t in r.trace):
            problems.append("a step was refused: " + "; ".join(t["result"][:160] for t in r.trace if not t["ok"]))
        file_steps = [s for s in routes[q["id"]] if "file" in s]
        for s, t in zip(file_steps, [t for t in r.trace if t["tool"] == "grep"]):
            if ids[s["file"]] not in t["result"]:
                problems.append(f"the search did not reach {s['file']}")
        if r.removed:
            problems.append(f"the exit check removed {len(r.removed)} figure(s)")
        passed += not problems
        if problems:
            failures.append(f"{q['id']}: " + "; ".join(problems))
    total = len(routes)
    print(f"questions: {passed} of {total} passed")
    model.shutdown()
    print("\n".join("FAIL " + f for f in failures))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
