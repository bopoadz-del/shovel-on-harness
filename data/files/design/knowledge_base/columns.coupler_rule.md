Source: the-shovel app/knowledge/construction_kb.json entry columns.coupler_rule @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Couplers required for bars > 32 mm; lap steel <= 6%

Entry columns.coupler_rule (rule, construction.buildings).

Reinforcement-splicing rule for columns: mechanical couplers are required for bars larger than 32 mm diameter (lapping such large bars is impractical and congests the section). Where lapping is used, the lapped (lapping) steel should not exceed ~6% of the gross section / reinforcement at a section to avoid congestion. Confirm against the structural spec and applicable code detailing limits.

Variables:

- bar_dia (millimeter): Bar diameter; > 32 mm requires couplers
- lap_steel_ratio (percent): Lapped steel proportion at a section; <= 6%

Values:

- coupler_required_above_mm: 32
- max_lap_steel_percent: 6
- unit: mixed

Applies to: construction.buildings. Region specific: False. Project specific: False.
