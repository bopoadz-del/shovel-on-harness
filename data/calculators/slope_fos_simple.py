"""the-shovel slope_fos_simple @6ffec2d8

Written by scripts/calculators_from_registry.py from the Shovel's own source. Not edited by hand.
"""

from __future__ import annotations

from typing import Any
import dataclasses
import math


def slope_fos_simple(
    friction_angle_deg: float,
    slope_angle_deg: float,
    cohesion_kpa: float = 0.0,
    unit_weight_kn_m3: float = 18.0,
    depth_m: float = 0.0,
) -> dict:
    """Infinite-slope factor of safety (dry). Cohesionless: FoS = tan(phi)/tan(beta).
    With cohesion: FoS = c'/(gamma*z*sin(beta)*cos(beta)) + tan(phi)/tan(beta)."""
    phi = math.radians(float(friction_angle_deg))
    beta = math.radians(float(slope_angle_deg))
    frictional = math.tan(phi) / math.tan(beta)
    cohesive = 0.0
    if cohesion_kpa > 0 and depth_m > 0:
        cohesive = cohesion_kpa / (unit_weight_kn_m3 * depth_m
                                   * math.sin(beta) * math.cos(beta))
    fos = cohesive + frictional
    return {
        "factor_of_safety": round(fos, 3),
        "frictional_term": round(frictional, 3),
        "cohesive_term": round(cohesive, 3),
        "standard": "infinite-slope stability",
        "note": (f"tan(phi)/tan(beta) = tan{friction_angle_deg}/tan{slope_angle_deg} "
                 f"= {frictional:.3f}; cohesive term = {cohesive:.3f}; FoS = {fos:.3f}."),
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


def calculate(friction_angle_deg, slope_angle_deg, cohesion_kpa, unit_weight_kn_m3, depth_m):
    """The results of slope_fos_simple as numbers by name; a refusal is raised with the calculator's own words."""
    flat = _flat(slope_fos_simple(friction_angle_deg=friction_angle_deg, slope_angle_deg=slope_angle_deg, cohesion_kpa=cohesion_kpa, unit_weight_kn_m3=unit_weight_kn_m3, depth_m=depth_m))
    if "error" in flat:
        raise ValueError(flat["error"])
    return {name: float(value) for name, value in flat.items() if _number(value)}

