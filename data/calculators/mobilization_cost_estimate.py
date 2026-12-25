"""the-shovel mobilization_cost_estimate @6ffec2d8

Written by scripts/calculators_from_registry.py from the Shovel's own source. Not edited by hand.
"""

from __future__ import annotations

from typing import Any
from typing import Dict
from typing import Optional
import dataclasses
import math


def mobilization_cost_estimate(
    num_personnel: int,
    duration_months: int,
    camp_type: str = "",
    include_offices: bool = True,
    include_camp: bool = True,
    include_transport: bool = True,
    include_safety_medical: bool = True,
    include_it: bool = True,
    include_warehouse_equipment: bool = True,
    include_demobilization: bool = True,
    remote_area_factor: Optional[float] = None,
    office_rate_per_person_month: Optional[float] = None,
    camp_rate_per_person_month: Optional[float] = None,
    transport_rate_per_person_month: Optional[float] = None,
    safety_medical_rate_per_person_month: Optional[float] = None,
    it_rate_per_person_month: Optional[float] = None,
    office_setup_cost: Optional[float] = None,
    camp_setup_cost: Optional[float] = None,
    safety_setup_cost: Optional[float] = None,
    warehouse_equipment_cost: Optional[float] = None,
    demobilization_cost: Optional[float] = None,
    currency: str = "",
) -> Dict[str, Any]:
    """
    Mobilisation cost for site set-up: offices, camp, transport,
    safety/medical, IT, warehouse equipment, demobilisation.

    The headcount and the duration are required: neither is ever filled
    in. Every rate and lump sum is the PROJECT's (priced BOQ / quotation),
    a required input for each item that is included; every item is
    included unless the caller switches it off, and an item switched off
    asks for nothing. ``camp_type`` is a label only. ``remote_area_factor``
    multiplies all lines; it is a commercial choice, so it is required and
    never assumed (1 for no uplift).
    """
    def _v(x):
        return float(x)

    if remote_area_factor in (None, ""):
        return {"error": "remote_area_factor not given: give 1 for no remote-area uplift",
                "needs_input": ["remote_area_factor"]}
    remote_area_factor = float(remote_area_factor)

    need = {
        "office_rate_per_person_month": include_offices,
        "office_setup_cost": include_offices,
        "camp_rate_per_person_month": include_camp,
        "camp_setup_cost": include_camp,
        "transport_rate_per_person_month": include_transport,
        "safety_medical_rate_per_person_month": include_safety_medical,
        "safety_setup_cost": include_safety_medical,
        "it_rate_per_person_month": include_it,
        "warehouse_equipment_cost": include_warehouse_equipment,
        "demobilization_cost": include_demobilization,
    }
    given = dict(locals())
    missing = [k for k, on in need.items() if on and given.get(k) in (None, "")]
    if missing:
        return {"error": "project rates not given", "needs_input": missing}

    office_pp = _v(office_rate_per_person_month) if include_offices else 0.0
    camp_pp = _v(camp_rate_per_person_month) if include_camp else 0.0
    transport_pp = _v(transport_rate_per_person_month) if include_transport else 0.0
    safety_pp = _v(safety_medical_rate_per_person_month) if include_safety_medical else 0.0

    total_monthly = (office_pp + camp_pp + transport_pp + safety_pp) * num_personnel * remote_area_factor

    office_setup = _v(office_setup_cost) if include_offices else 0.0
    camp_setup = _v(camp_setup_cost) if include_camp else 0.0
    safety_setup = _v(safety_setup_cost) if include_safety_medical else 0.0
    demobilization = _v(demobilization_cost) if include_demobilization else 0.0
    it_costs = (num_personnel * _v(it_rate_per_person_month) * duration_months) if include_it else 0.0
    warehouse_equip = _v(warehouse_equipment_cost) if include_warehouse_equipment else 0.0

    recurring = total_monthly * duration_months
    fixed = (office_setup + camp_setup + demobilization + safety_setup +
             it_costs + warehouse_equip) * remote_area_factor
    f = remote_area_factor
    return {
        "num_personnel": num_personnel,
        "duration_months": duration_months,
        "camp_type": camp_type,
        "remote_area_factor": remote_area_factor,
        "breakdown": {
            "offices": round((office_setup + office_pp * num_personnel * duration_months) * f, 0),
            "camp": round((camp_setup + camp_pp * num_personnel * duration_months) * f, 0),
            "transport": round(transport_pp * num_personnel * duration_months * f, 0),
            "safety_medical": round((safety_setup + safety_pp * num_personnel * duration_months) * f, 0),
            "it": round(it_costs * f, 0),
            "warehouse_equipment": round(warehouse_equip * f, 0),
            "demobilization": round(demobilization * f, 0),
        },
        "recurring_monthly": round(total_monthly, 0),
        "total_recurring": round(recurring, 0),
        "total_fixed": round(fixed, 0),
        "grand_total": round(recurring + fixed, 0),
        "currency": currency,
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


def calculate(num_personnel, duration_months, include_offices, include_camp, include_transport, include_safety_medical, include_it, include_warehouse_equipment, include_demobilization, remote_area_factor, office_rate_per_person_month, camp_rate_per_person_month, transport_rate_per_person_month, safety_medical_rate_per_person_month, it_rate_per_person_month, office_setup_cost, camp_setup_cost, safety_setup_cost, warehouse_equipment_cost, demobilization_cost):
    """The results of mobilization_cost_estimate as numbers by name; a refusal is raised with the calculator's own words."""
    flat = _flat(mobilization_cost_estimate(num_personnel=int(num_personnel), duration_months=int(duration_months), include_offices=bool(include_offices), include_camp=bool(include_camp), include_transport=bool(include_transport), include_safety_medical=bool(include_safety_medical), include_it=bool(include_it), include_warehouse_equipment=bool(include_warehouse_equipment), include_demobilization=bool(include_demobilization), remote_area_factor=remote_area_factor, office_rate_per_person_month=office_rate_per_person_month, camp_rate_per_person_month=camp_rate_per_person_month, transport_rate_per_person_month=transport_rate_per_person_month, safety_medical_rate_per_person_month=safety_medical_rate_per_person_month, it_rate_per_person_month=it_rate_per_person_month, office_setup_cost=office_setup_cost, camp_setup_cost=camp_setup_cost, safety_setup_cost=safety_setup_cost, warehouse_equipment_cost=warehouse_equipment_cost, demobilization_cost=demobilization_cost))
    if "error" in flat:
        raise ValueError(flat["error"])
    return {name: float(value) for name, value in flat.items() if _number(value)}

