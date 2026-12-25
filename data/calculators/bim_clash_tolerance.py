"""the-shovel bim_clash_tolerance @6ffec2d8

Written by scripts/calculators_from_registry.py from the Shovel's own source. Not edited by hand.
"""

from __future__ import annotations

from typing import Any
import dataclasses
import math


_LOD_CLASH_MM = {100: None, 200: 50.0, 300: 25.0, 350: 12.0, 400: 6.0, 500: 3.0}


def bim_clash_tolerance(lod: int = 350) -> dict:
    """Typical hard-clash tolerance for a BIM level of development. This is a
    BEP convention, NOT a standard constant — confirm in the project BEP."""
    if int(lod) not in _LOD_CLASH_MM:
        return {
            "error": (
                "The level of development must be 100, 200, 300, 350, 400 or 500, "
                f"not {lod}."
            ),
        }
    tol = _LOD_CLASH_MM.get(int(lod))
    return {
        "kind": "reference_table",
        "lod": int(lod),
        "clash_tolerance_mm": tol,
        "standard": "BIM BEP convention (indicative)",
        "note": (f"LOD {lod}: typical hard-clash tolerance "
                 f"{'undefined' if tol is None else f'±{tol} mm'}. "
                 "Project BEP governs; not a standard constant."),
    }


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


def calculate(lod):
    """The results of bim_clash_tolerance as numbers by name; a refusal is raised with the calculator's own words."""
    flat = _flat(bim_clash_tolerance(lod=int(lod)))
    if "error" in flat:
        raise ValueError(flat["error"])
    return {name: float(value) for name, value in flat.items() if _number(value)}

