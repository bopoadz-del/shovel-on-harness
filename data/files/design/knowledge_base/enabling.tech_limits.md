Source: the-shovel app/knowledge/construction_kb.json entry enabling.tech_limits @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# High-rise enabling-works technology limits (typical envelopes)

Entry enabling.tech_limits (reference_design, construction.buildings).

Indicative technology envelopes used on high-rise enabling/superstructure works. Deep foundations typically extend to >=50 m depth; bored piles up to 2.0 m diameter. Lift (elevator) speeds range from 2.5 m/s for buildings up to ~25 floors, rising to ~7.0 m/s for tall high-rise. Concrete can be pumped to ~800 m in a single lift with high-pressure pumps. Slip-form rises at ~1.0-1.5 m/day. Concrete grades: 60/80/100 N/mm2 for core and columns; 40-55 N/mm2 for slabs. These are project-observed envelopes, not code limits; verify against specialist sub-contractor capability and spec for each project.

Variables:

- deep_foundation_depth (meter): Typical deep-foundation depth, >=50 m
- pile_diameter_max (meter): Max bored pile diameter, <=2.0 m
- lift_speed_low (meter/second): Lift speed up to ~25 floors, 2.5 m/s
- lift_speed_high (meter/second): Lift speed for tall high-rise, up to 7.0 m/s
- concrete_pump_height (meter): Single-lift concrete pumping reach, up to ~800 m
- slip_form_rate (meter/day): Slip-form climb rate, 1.0-1.5 m/day
- grade_core_columns (N/mm**2): Core/column concrete grades: 60, 80, 100
- grade_slabs (N/mm**2): Slab concrete grades: 40-55

Values:

- deep_foundation_depth_m: 50
- pile_diameter_max_m: 2.0
- lift_speed_low_mps: 2.5
- lift_speed_low_max_floors: 25
- lift_speed_high_mps: 7.0
- concrete_pump_single_lift_m: 800
- slip_form_rate_m_per_day: [1.0, 1.5]
- grade_core_columns_Nmm2: [60, 80, 100]
- grade_slabs_Nmm2: [40, 55]
- unit: mixed

Applies to: construction.buildings. Region specific: False. Project specific: False.
