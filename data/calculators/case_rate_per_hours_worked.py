"""the-shovel case_rate_per_hours_worked @6ffec2d8

Written by scripts/calculators_from_registry.py from the Shovel's own source. Not edited by hand.
"""

from __future__ import annotations

from typing import Any
import dataclasses
import math


def _rounded_rate(rate: float) -> float:
    """Three decimals, but never fewer than four significant figures, so a
    small rate is not shown as 0."""
    if rate == 0:
        return 0.0
    return round(rate, max(3, 3 - math.floor(math.log10(rate))))


def _figure_words(value: float) -> str:
    """A figure as it was used: thousands separators, and no ".0" on a whole one."""
    text = f"{value:,}"
    return text[:-2] if text.endswith(".0") else text


def case_rate_per_hours_worked(
    cases: float,
    hours_worked: float,
    base_hours: float,
) -> dict:
    """Incident rate = cases x base hours / hours worked.

    The base is a required input: the rate means nothing without the hours
    it is stated per, and the bases in use differ, so none is assumed. Hours
    worked and the base must be more than 0 (declared above, so a missing or
    zero figure is refused in words before this runs); a count of cases that
    is not a whole number is refused here.
    """
    n = float(cases)
    if n != int(n):
        return {
            "error": (
                f"The number of cases must be a whole number, not {cases}."
            ),
        }
    hours = float(hours_worked)
    base = float(base_hours)
    raw = n * base / hours
    if not math.isfinite(raw):
        # hours worked so small against the base that the rate overflows a
        # float: refused in words, never shown as a figure
        return {
            "error": (
                f"The rate of {int(n)} cases per {_figure_words(base)} hours over "
                f"{hours_worked} hours worked is too large to state as a number; "
                "check the hours worked."
            ),
        }
    rate = _rounded_rate(raw)
    return {
        "rate": rate,
        "cases": int(n),
        "hours_worked": hours,
        "base_hours": base,
        "note": (
            f"Rate = {int(n)} x {_figure_words(base)} / {_figure_words(hours)} "
            f"= {_figure_words(rate)} cases per {_figure_words(base)} hours worked."
        ),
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


def calculate(cases, hours_worked, base_hours):
    """The results of case_rate_per_hours_worked as numbers by name; a refusal is raised with the calculator's own words."""
    flat = _flat(case_rate_per_hours_worked(cases=cases, hours_worked=hours_worked, base_hours=base_hours))
    if "error" in flat:
        raise ValueError(flat["error"])
    return {name: float(value) for name, value in flat.items() if _number(value)}

