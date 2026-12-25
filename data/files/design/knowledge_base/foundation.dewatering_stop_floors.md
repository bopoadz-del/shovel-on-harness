Source: the-shovel app/knowledge/construction_kb.json entry foundation.dewatering_stop_floors @6ffec2d8; high-rise construction site-experience reference; owner-supplied course material, high-rise substructure notes, part 1 p9-10
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Dewatering can stop once enough floors are built to counter uplift

Entry foundation.dewatering_stop_floors (formula, construction.buildings).

Construction dewatering must continue until the permanent structure's accumulated dead load is sufficient to counter hydrostatic uplift. Floors required before dewatering can stop = (min_fos x uplift - raft_weight) / floor_weight, rounded UP to a whole floor (zero when the raft alone already satisfies the factor of safety). All loads are per unit plan area in the same unit: uplift = water unit weight x head (t/m2), raft_weight = raft thickness x concrete unit weight (t/m2), floor_weight = equivalent concrete thickness of one floor x concrete unit weight (t/m2 per floor). min_fos is the required uplift factor of safety, 1.2 per foundation.uplift_fos (owner-supplied course material, roads and earthworks section 1, p10); it is an input, not assumed here. The count includes basement levels: the above-ground level at which dewatering may stop = floors required - number of basement levels. WORKED EXAMPLE: head 23 m -> uplift 23 t/m2; 1.25 x 23 = 28.75 t/m2; raft 4 m x 2.5 t/m3 = 10 t/m2; floor 0.60 m equivalent x 2.5 t/m3 = 1.5 t/m2; (28.75 - 10) / 1.5 = 12.5, say 13 floors; less 5 basement levels = level 8 (that page applies 1.25). At the required 1.2: 1.2 x 23 = 27.6 t/m2; (27.6 - 10) / 1.5 = 11.73, say 12 floors; less 5 basement levels = level 7. Recompute with the actual staged dead load and design water table before stopping dewatering.

Expression: Max(0, ceiling((min_fos * uplift - raft_weight) / floor_weight))
Formula here: enterprise.foundation_dewatering_stop_floors

Variables:

- min_fos (dimensionless): Required uplift factor of safety (counterweight / uplift)
- uplift (ton/meter**2): Uplift pressure under the raft = water unit weight x head
- raft_weight (ton/meter**2): Raft self-weight per unit area = raft thickness x concrete unit weight
- floor_weight (ton/meter**2): Dead load of one floor per unit area = equivalent concrete thickness x concrete unit weight

Values:

- unit: floors

Applies to: construction.buildings. Region specific: False. Project specific: False.
