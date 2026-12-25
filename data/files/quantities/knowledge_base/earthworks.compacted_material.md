Source: the-shovel app/knowledge/construction_kb.json entry earthworks.compacted_material @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Compacted volume from loose volume and swelling factor

Entry earthworks.compacted_material (formula, construction.roads).

Compacted (in-place) quantity = Loose quantity / Swelling factor, i.e. Compacted = E_loose / D where E_loose is the loose (tipper-loose) quantity (table column E) and D is the swelling factor (table column D). NOTE: the symbol is named E_loose, not bare E, because sympy treats E as Euler's number (2.71828) and would NOT substitute it -- pass the value as E_loose=18. WORKED EXAMPLE (Appendix V, Embankment row): E_loose = 18, D = 1.35 gives Compacted = 18 / 1.35 = 13.33, matching the table's tipper-compacted column F (approximately 13.3). Verified via loader (result 13.33). See earthworks.material_properties_table for the full row set and earthworks.swelling_factor for the swelling factor derivation. Refused: E_loose of 0 or less; D under 1 (the inverse, compacted-over-loose convention, such as 0.8) or above 2 (a percent such as 20, or loose material at less than half its compacted density), each refusal naming the factor form 1.31 for 31 percent swell. Every input must be given; a missing one is refused by name.

Expression: E_loose/D
Formula here: enterprise.earthworks_compacted_material

Variables:

- E_loose (meter**3): Loose (tipper-loose) quantity (table column E)
- D (dimensionless): Swelling factor (table column D), a factor of 1 or more: 1.31 for 31 percent swell

Values:

- unit: meter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180-93
