Source: the-shovel app/knowledge/construction_kb.json entry foundation.uplift_remediation_tension_piles @6ffec2d8; high-rise construction site-experience reference; owner-supplied course material, roads and earthworks section 1, p10
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Uplift remediation: provide tension/anchor piles when FOS < 1.2

Entry foundation.uplift_remediation_tension_piles (decision_pattern, construction.buildings).

Decision pattern paired with foundation.uplift_fos. WHEN the uplift factor of safety (counterweight / uplift) falls below 1.2, THEN the gravity counterweight alone is insufficient and tension/anchor piles must be provided to resist the residual uplift. Size the tension-pile group for the deficit (uplift x 1.2 - available counterweight).

Variables:

- fos (dimensionless): Computed uplift FOS from foundation.uplift_fos

Values:

- unit: dimensionless
- trigger_below: 1.2

Remediation:

- provide tension/anchor piles

Applies to: construction.buildings. Region specific: False. Project specific: False.
