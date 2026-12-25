Source: the-shovel app/knowledge/construction_kb.json entry earthworks.swelling_factor @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Earthworks swelling factor from Proctor density and compaction

Entry earthworks.swelling_factor (formula, construction.roads).

Swelling factor = (Proctor density A x Compaction C / 100) / Loose density B, with C in percent as the source table gives it (96 for 96 percent). Reference table sub-base row: A=2.18, B=1.6, C=96 gives D=1.308, the published 1.31. C is always a percent; a fraction such as 0.96 is the wrong convention and is refused, and so is a value of 0 or less or above 110 (field compaction does not reach 110 percent of the modified Proctor density). A and B are densities in t/m3 and are refused at 0 or less or above 3 (a kg/m3 figure such as 2180 is refused naming t/m3: no soil is denser than 3 t/m3). B above A, or above the compacted density A x C / 100, is refused: loose material is lighter than the same material compacted, so the swelling factor D is never under 1 (earthworks.compacted_material refuses a D under 1).

Expression: (A * C) / (100 * B)
Formula here: enterprise.earthworks_swelling_factor

Variables:

- A (ton/meter**3): Modified Proctor density
- B (ton/meter**3): Loose density
- C (percent): Compaction, percent (96 for 96 percent)

Values:

- unit: dimensionless

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180-93
