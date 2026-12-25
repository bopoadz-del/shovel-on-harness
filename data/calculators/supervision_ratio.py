"""the-shovel supervision_ratio @6ffec2d8

Written by scripts/calculators_from_registry.py from the Shovel's own source. Not edited by hand.
"""

from __future__ import annotations

from typing import Any
from typing import Dict
from typing import Optional
import dataclasses
import math


def supervision_ratio(
    concrete_m3: Optional[float] = None,
    structural_steel_t: Optional[float] = None,
    piping_dia_inch: Optional[float] = None,
    electrical_cable_km: Optional[float] = None,
    area_m2: Optional[float] = None,
    concrete_m3_per_supervisor: Optional[float] = None,
    steel_t_per_supervisor: Optional[float] = None,
    dia_inch_per_supervisor: Optional[float] = None,
    cable_km_per_supervisor: Optional[float] = None,
    area_m2_per_supervisor: Optional[float] = None,
    supervisors_per_hse_officer: Optional[float] = None,
    staff_per_document_controller: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Supervision manpower from quantities at the PROJECT's own ratios
    (staffing plan / tender). No ratio is built in: each quantity given
    needs its ratio, and the HSE / document-control ratios are needed
    whenever any supervisor results. Only the disciplines whose quantity is
    given are counted and reported: a discipline not given is left out of
    the result, never reported as 0 supervisors.
    """
    pairs = [
        ("civil_supervisors", concrete_m3, "concrete_m3_per_supervisor", concrete_m3_per_supervisor),
        ("structural_supervisors", structural_steel_t, "steel_t_per_supervisor", steel_t_per_supervisor),
        ("piping_supervisors", piping_dia_inch, "dia_inch_per_supervisor", dia_inch_per_supervisor),
        ("electrical_supervisors", electrical_cable_km, "cable_km_per_supervisor", cable_km_per_supervisor),
        ("general_supervisors", area_m2, "area_m2_per_supervisor", area_m2_per_supervisor),
    ]
    given = [(o, float(q), rn, r) for o, q, rn, r in pairs if q not in (None, "")]
    if not given:
        return {"error": "no quantity given: give at least one discipline's quantity",
                "needs_input": ["concrete_m3"]}
    missing = [rn for _o, q, rn, r in given if q > 0 and r in (None, "")]
    if any(q > 0 for _o, q, _rn, _r in given):
        for rn, r in (("supervisors_per_hse_officer", supervisors_per_hse_officer),
                      ("staff_per_document_controller", staff_per_document_controller)):
            if r in (None, ""):
                missing.append(rn)
    if missing:
        return {"error": "project supervision ratios not given", "needs_input": missing}

    out: Dict[str, Any] = {}
    for o, q, _rn, r in given:
        out[o] = math.ceil(q / float(r)) if q > 0 else 0
    total_sup = sum(out.values())
    hse = math.ceil(total_sup / float(supervisors_per_hse_officer)) if total_sup else 0
    docs = math.ceil(total_sup / float(staff_per_document_controller)) if total_sup else 0
    out.update({
        "total_supervisors": total_sup,
        "hse_officers": hse,
        "document_controllers": docs,
        "total_supervision_staff": total_sup + hse + docs,
    })
    return out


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


def calculate(concrete_m3, structural_steel_t, piping_dia_inch, electrical_cable_km, area_m2, concrete_m3_per_supervisor, steel_t_per_supervisor, dia_inch_per_supervisor, cable_km_per_supervisor, area_m2_per_supervisor, supervisors_per_hse_officer, staff_per_document_controller):
    """The results of supervision_ratio as numbers by name; a refusal is raised with the calculator's own words."""
    flat = _flat(supervision_ratio(concrete_m3=concrete_m3, structural_steel_t=structural_steel_t, piping_dia_inch=piping_dia_inch, electrical_cable_km=electrical_cable_km, area_m2=area_m2, concrete_m3_per_supervisor=concrete_m3_per_supervisor, steel_t_per_supervisor=steel_t_per_supervisor, dia_inch_per_supervisor=dia_inch_per_supervisor, cable_km_per_supervisor=cable_km_per_supervisor, area_m2_per_supervisor=area_m2_per_supervisor, supervisors_per_hse_officer=supervisors_per_hse_officer, staff_per_document_controller=staff_per_document_controller))
    if "error" in flat:
        raise ValueError(flat["error"])
    return {name: float(value) for name, value in flat.items() if _number(value)}

