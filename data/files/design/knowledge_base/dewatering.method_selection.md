Source: the-shovel app/knowledge/construction_kb.json entry dewatering.method_selection @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Dewatering / groundwater-control method selection

Entry dewatering.method_selection (reference_design, construction.roads).

Select a dewatering method by soil type, required water-table lowering, and permeability. (1) Interceptor / drainage ditches: open ditches for coarse soils and for fine sand/silt where the water table need only be lowered ~1-2 m. (2) Single-stage well points: each well point ~1 m long, 5 cm diameter; header pipe 15-30 cm; well-point spacing 1-3 m; lowers the water table 5-6 m in one stage; effective in soils of permeability 1e-4 to 10e-6 m/s. (3) Multi-stage well points: used where the water table must be lowered more than 6 m (stages stacked down the excavation). (4) Vacuum well points: for fine and silty sands (effective grain size < 0.05 mm, permeability 1e-5 to 1e-7 m/s); installed in a sand-filter hole ~25 cm diameter with the top ~1 m sealed with clay to hold the vacuum. (5) Deep wells: 30-60 cm diameter, 15-30 m deep, spacing 10-30 m, each with a submersible pump; for deep, high-volume drawdown. Operating rule: once deep-well pumping starts, NEVER stop pumping until the excavation/structure work below the water table is complete (loss of drawdown floods the excavation and can cause base heave/instability).

Values:

- interceptor_ditch_drawdown_m: 1-2
- single_stage_wellpoint_drawdown_m: 5-6
- single_stage_wellpoint_point_length_m: 1
- single_stage_wellpoint_point_dia_cm: 5
- single_stage_wellpoint_header_dia_cm: 15-30
- single_stage_wellpoint_spacing_m: 1-3
- single_stage_wellpoint_permeability_m_s: 1e-4 .. 10e-6
- multistage_wellpoint_trigger_drawdown_m: >6
- vacuum_wellpoint_effective_size_mm: <0.05
- vacuum_wellpoint_permeability_m_s: 1e-5 .. 1e-7
- vacuum_wellpoint_sand_filter_hole_cm: 25
- vacuum_wellpoint_clay_seal_top_m: 1
- deep_well_dia_cm: 30-60
- deep_well_depth_m: 15-30
- deep_well_spacing_m: 10-30

Remediation:

- If drawdown requirement exceeds 5-6 m, move from single-stage to multi-stage well points.
- If soil is fine/silty sand (eff size <0.05 mm), use vacuum well points with a clay-sealed top metre rather than gravity well points.
- Never stop deep-well pumping until below-water-table work is complete.

Applies to: construction.roads. Region specific: False. Project specific: False.
