"""Write data/files/: the Shovel's approved reference documents and knowledge-base entries as files the harness reads.

One file per source. Its first lines give the source, the date, the currencies it states and its credibility tier;
its data class is in data/permissions.json. A document the Shovel keeps as pending is not carried and is listed.

    python scripts/files_from_knowledge.py --shovel <path to the-shovel> --out data
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

from kharness.iso4217 import CODES

DATA_CLASS = "internal"  # general reference, the same for every project: not public, readable by every signed-in user
SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def git(shovel: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(shovel), *args], capture_output=True, text=True).stdout.strip()


def currencies(text: str) -> str:
    found = sorted({w for w in re.findall(r"\b[A-Z]{3}\b", text) if w in CODES})
    return ", ".join(found) if found else "none stated"


def header(source: str, date: str, text: str, tier: Any) -> str:
    return (
        f"Source: {source}\n"
        f"Date: {date or 'not recorded'}\n"
        f"Currency: {currencies(text)}\n"
        f"Credibility tier: {tier if tier is not None else 'none recorded in the source'}\n\n"
    )


def _rows(columns: list[str], rows: list[dict]) -> str:
    def cell(v: Any) -> str:
        return "" if v is None else str(v).replace("|", "/").replace("\n", " ")

    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(cell(r.get(c)) for c in columns) + " |" for r in rows]
    return "\n".join(lines)


def _value(v: Any) -> str:
    return json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)


def entry_text(e: dict, formula_names: dict[str, list[str]]) -> str:
    """A knowledge-base entry written out: every field it holds, in the words it holds them."""
    out = [f"# {e.get('title') or e['id']}", "", f"Entry {e['id']} ({e['type']}, {e.get('domain', '')}).", "", e.get("statement") or ""]
    if e.get("expression"):
        out += ["", f"Expression: {e['expression']}"]
        if formula_names.get(e["id"]):
            out += [f"Formula here: {', '.join('enterprise.' + n for n in formula_names[e['id']])}"]
    if e.get("variables"):
        out += ["", "Variables:", ""]
        out += [f"- {name} ({v.get('unit') or 'no unit'}): {v.get('desc') or ''}" for name, v in e["variables"].items()]
    if e.get("thresholds"):
        out += ["", "Values:", ""] + [f"- {k}: {_value(v)}" for k, v in e["thresholds"].items()]
    for key in ("checklist", "remediation", "states", "required_documents", "approval_roles"):
        if e.get(key):
            out += ["", f"{key.replace('_', ' ').capitalize()}:", ""] + [f"- {_value(item)}" for item in e[key]]
    if e.get("transitions"):
        out += ["", "Transitions:", "", _rows(["from", "to", "guard"], e["transitions"])]
    if e.get("table"):
        columns = [c["name"] for c in e["table"]["columns"]]
        out += ["", "Columns:", ""]
        out += [f"- {c['name']} ({c.get('unit') or 'no unit'}): {c.get('desc') or ''}" for c in e["table"]["columns"]]
        out += ["", _rows(columns, e["table"]["rows"])]
    applies = e.get("applicability") or {}
    if applies:
        out += ["", "Applies to: " + ", ".join(applies.get("applies_to") or []) + f". Region specific: {applies.get('region_specific')}. Project specific: {applies.get('project_specific')}."]
        if applies.get("standards_cross_ref"):
            out += ["Standards: " + ", ".join(map(str, applies["standards_cross_ref"]))]
    if e.get("needs_review"):
        out += ["", "Marked in the source as needing review."]
    return "\n".join(out).strip() + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shovel", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    shovel, out = args.shovel.resolve(), args.out
    commit = git(shovel, "rev-parse", "--short=8", "HEAD")
    approved: dict[str, str] = {}  # knowledge id -> the department whose pack approves it
    for pack in sorted((shovel / "catalogue_packs").glob("*.json")):
        data = json.loads(pack.read_text())
        for k in data.get("knowledge", []) if isinstance(data, dict) else []:
            if k.get("approved"):
                approved.setdefault(k["id"], pack.stem)
    kb_path = shovel / "app/knowledge/construction_kb.json"
    kb = {e["id"]: e for e in json.loads(kb_path.read_text())["entries"]}
    kb_date = git(shovel, "log", "-1", "--format=%cs", "--", str(kb_path.relative_to(shovel)))
    index_path = out / "formulas_index.json"
    carried = json.loads(index_path.read_text())["carried"] if index_path.exists() else {}

    files = out / "files"
    if files.exists():
        shutil.rmtree(files)
    written: dict[str, str] = {}
    not_carried: list[dict] = []
    for kid, dept in sorted(approved.items()):
        fact = shovel / "catalogue/knowledge" / (kid.split(":", 1)[1] + ".json")
        source = json.loads(fact.read_text())["facts"]["source"] if fact.exists() else {}
        rel = source.get("file", "")
        if source.get("entry") in kb:
            e = kb[source["entry"]]
            prov = e.get("provenance") or {}
            where = f"the-shovel {rel} entry {e['id']} @{commit}; " + "; ".join(str(v) for k, v in prov.items() if k in ("source", "course_reference") and v)
            body = entry_text(e, carried)
            dest = Path(dept) / "knowledge_base" / (SAFE.sub("_", e["id"]) + ".md")
            text = header(where, kb_date, body, e.get("credibility_tier")) + body
        elif rel and (shovel / rel).is_file():
            body = (shovel / rel).read_text(encoding="utf-8")
            stated = re.search(r"^Sources?:\s*(.+?)(?:\n\s*\n|\Z)", body, re.MULTILINE | re.DOTALL)
            where = f"the-shovel {rel} @{commit}" + (f"; {' '.join(stated.group(1).split())}" if stated else "")
            dest = Path(dept) / "reference" / Path(rel).name
            tier = (json.loads(fact.read_text())["facts"].get("cites") or {}).get("credibility_tier")
            text = header(where, git(shovel, "log", "-1", "--format=%cs", "--", rel), body, tier) + body
        else:
            not_carried.append({"id": kid, "kind": "knowledge", "reason": "its source file is not in the Shovel at this commit"})
            continue
        (files / dest).parent.mkdir(parents=True, exist_ok=True)
        (files / dest).write_text(text, encoding="utf-8")
        written[kid] = dest.as_posix()
    for e in kb.values():
        if f"knowledge:{e['id']}" not in approved:
            not_carried.append({"id": f"knowledge:{e['id']}", "kind": "knowledge", "reason": "not approved in any teaching pack"})
    for doc in sorted((shovel / "docs/knowledge").glob("*.md")):
        if f"knowledge:{doc.stem}" not in approved:
            not_carried.append({"id": f"knowledge:{doc.stem}", "kind": "knowledge", "reason": "not approved in any teaching pack"})
    for doc in sorted((shovel / "docs/knowledge_pending").glob("*")):
        not_carried.append({"id": f"pending:{doc.stem}", "kind": "knowledge", "reason": "pending in the Shovel: written but not switched on"})

    departments = sorted({Path(p).parts[0] for p in written.values()})
    rules = {f"{d}/**": {"owner": "admin", "readers": ["*"], "data_class": DATA_CLASS} for d in departments}
    (out / "permissions.json").write_text(json.dumps(rules, indent=1) + "\n")
    (out / "files_index.json").write_text(
        json.dumps({"shovel_commit": commit, "carried": written, "not_carried": not_carried}, indent=1) + "\n"
    )
    print(f"files written: {len(written)}; not carried: {len(not_carried)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
