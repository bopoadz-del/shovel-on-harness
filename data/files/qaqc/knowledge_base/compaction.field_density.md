Source: the-shovel app/knowledge/construction_kb.json entry compaction.field_density @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Field compaction percentage (sand-cone field density)

Entry compaction.field_density (formula, construction.roads).

Field compaction percentage = (field dry density / laboratory maximum dry density) * 100, i.e. %Compaction = field_dry_density / lab_mdd * 100. The result is a percentage (the *100 is embedded in the expression so the loader returns the percentage directly). In the sand-cone test the in-place volume is V = Wsand / Dsand (weight of sand poured into the hole divided by the calibrated sand density), and the material dry density is Dmat = W / V (weight of material from the hole divided by that volume). WORKED EXAMPLES (Appendix V6): field 2.104 / lab 2.131 -> 98.7%, and field 2.12 / lab 2.131 -> 99.5%. Both verified via loader (98.73 and 99.48, rounding to 98.7 and 99.5).

Expression: field_dry_density / lab_mdd * 100
Formula here: enterprise.compaction_field_density

Variables:

- field_dry_density (ton/meter**3): In-place (field) dry density from sand-cone test
- lab_mdd (ton/meter**3): Laboratory maximum dry density (Modified Proctor)

Values:

- unit: percent

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180-93
