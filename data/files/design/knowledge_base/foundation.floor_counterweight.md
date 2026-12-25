Source: the-shovel app/knowledge/construction_kb.json entry foundation.floor_counterweight @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 1, p10
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Counterweight per unit area from the raft and the floor slabs above it

Entry foundation.floor_counterweight (formula, construction.buildings).

Counterweight per unit area that resists uplift = concrete unit weight x (raft thickness + number of floor slabs x slab thickness), the counterweight term of foundation.uplift_fos; dewatering stays on until this balances the uplift at the required factor. WORKED EXAMPLE (course dewatering uplift check): raft 0.9 m and 5 slabs of 0.3 m at 2.5 t/m3 give 2.5 x (0.9 + 5 x 0.3) = 2.25 + 3.75 = 6 t/m2; against an uplift of 23 t/m2 the factor is 6 / 23 = 0.26, below the course's 1.2, so tension piles anchor the foundation. Site-practice knowledge from course material; not a code or standard requirement.

Expression: concrete_unit_weight * (raft_thickness + slab_count * slab_thickness)
Formula here: enterprise.foundation_floor_counterweight

Variables:

- concrete_unit_weight (tonne/meter**3): Unit weight of reinforced concrete
- raft_thickness (meter): Raft (foundation slab) thickness
- slab_count (dimensionless): Number of floor slabs cast above the raft
- slab_thickness (meter): Typical floor slab thickness

Values:

- unit: tonne/meter**2

Applies to: construction.buildings. Region specific: False. Project specific: False.
