Source: the-shovel app/knowledge/construction_kb.json entry foundation.uplift_fos @6ffec2d8; high-rise construction site-experience reference; owner-supplied course material, roads and earthworks section 1, p10
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Foundation uplift factor of safety (counterweight vs uplift)

Entry foundation.uplift_fos (formula, construction.buildings).

Factor of safety against hydrostatic/buoyant uplift = available counterweight (dead load + ballast) divided by the uplift force. Result is dimensionless (force/force). Acceptance criterion: FOS >= 1.2 (owner-supplied course material, roads and earthworks section 1, p10). WORKED EXAMPLE: counterweight = 34 (kN), uplift = 100 (kN) gives FOS = 34/100 = 0.34, which is far below 1.2, so the basement/raft would float -> tension (anchor) piles are required. Units must be consistent on both inputs; the ratio cancels them.

Expression: counterweight / uplift
Formula here: enterprise.foundation_uplift_fos

Variables:

- counterweight (kN): Available resisting/counterweight force (self-weight + ballast)
- uplift (kN): Applied uplift / buoyancy force

Values:

- unit: dimensionless
- min_fos: 1.2
- criterion: >= 1.2

Remediation:

- If FOS < 1.2, provide tension/anchor piles to make up the deficit (see foundation.uplift_remediation_tension_piles).

Applies to: construction.buildings. Region specific: False. Project specific: False.
