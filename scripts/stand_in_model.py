"""A stand-in for a model: an OpenAI-compatible server that takes each question's named route and nothing else.

It proves the company's formulas, kernels and files answer the question set when a model follows the route. It
knows no answer: every figure it writes is what a harness tool returned, with that tool's tag.

    python scripts/stand_in_model.py --data data --port 8765
"""

from __future__ import annotations

import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import company  # noqa: E402


def figure(x: float) -> str:
    return f"{x:.6g}" if abs(x) < 1e6 else f"{x:.0f}"


def reply(data: dict, by_question: dict[str, list[dict]], units: dict[str, dict[str, str]]) -> dict:
    messages = data["messages"]
    asked = next((i for i in range(len(messages) - 1, -1, -1) if messages[i]["role"] == "user" and messages[i]["content"] in by_question), None)
    if not data.get("tools"):  # the harness's scope check: no tools offered, a verdict wanted
        verdict = {"in_scope": asked is not None, "reason": "a question of the question set" if asked is not None else "not of the question set"}
        return {"role": "assistant", "content": json.dumps(verdict)}
    if asked is None:
        return {"role": "assistant", "content": "This stand-in answers only the questions of its question set."}
    route = by_question[messages[asked]["content"]]
    done = [json.loads(m["content"]) for m in messages[asked:] if m["role"] == "tool"]
    if len(done) < len(route):
        step = route[len(done)]
        if "kernel" in step:
            call = {"name": "load_kernel", "arguments": {"name": step["kernel"]}}
        elif "file" in step:
            call = {"name": "grep", "arguments": {"pattern": re.escape(step["find"])}}
        else:
            name = step["formula"].split(".", 1)[1]
            inputs = dict(step["inputs"])
            for n, earlier in step["fed_by"].items():  # an earlier step's result, as the tool gave it
                at = next(i for i, r in enumerate(route) if r.get("formula") == earlier)
                inputs[n] = done[at]["output"]
            call = {"name": "call_formula", "arguments": {"name": step["formula"], "inputs": {n: {"value": v, "unit": units[name][n]} for n, v in inputs.items()}}}
        return {
            "role": "assistant",
            "content": "",
            "tool_calls": [{"id": f"call_{len(done)}", "type": "function", "function": {"name": call["name"], "arguments": json.dumps(call["arguments"])}}],
        }
    last = done[-1]
    if "error" in last:
        return {"role": "assistant", "content": f"The formula refused: {last['error']}"}
    return {"role": "assistant", "content": f"The result is {figure(last['output'])} [[calc:{last['call_id']}]]."}


def serve(data: Path, port: int) -> ThreadingHTTPServer:
    questions = json.loads((data / "questions.json").read_text())["questions"]
    routes = json.loads((data / "routes.json").read_text())
    by_question = {q["question"]: routes[q["id"]] for q in questions}
    units = {f["name"]: {i["name"]: i["unit"] for i in f["inputs"]} for f in company.formulas(data)}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self) -> None:
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            message = reply(body, by_question, units)
            out = json.dumps({"choices": [{"message": message, "finish_reason": "tool_calls" if message.get("tool_calls") else "stop"}], "usage": {"prompt_tokens": 0, "completion_tokens": 0}}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out)

        def log_message(self, *args: object) -> None:
            pass

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", required=True, type=Path)
    ap.add_argument("--port", required=True, type=int)
    a = ap.parse_args()
    serve(a.data, a.port).serve_forever()
