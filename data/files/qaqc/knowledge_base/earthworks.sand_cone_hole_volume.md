Source: the-shovel app/knowledge/construction_kb.json entry earthworks.sand_cone_hole_volume @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p14-15
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Sand-replacement test: volume of the test hole

Entry earthworks.sand_cone_hole_volume (formula, construction.roads).

Hole volume V = (mass of sand before test - mass of sand after test - mass of sand held in the cone) / calibrated sand density. Masses in g and sand density in g/cm3 give V in cm3. The in-place wet density is then the net wet soil mass / V (earthworks.wet_density), dry density via earthworks.dry_density and the percentage via compaction.field_density. WORKED EXAMPLE (field density worksheet, position 1): (8000 - 2514 - 1564) / 1.512 = 2593.9 cm3. Site-practice knowledge from course material; not a code or standard requirement.

Expression: (sand_before - sand_after - sand_in_cone) / sand_density
Formula here: enterprise.earthworks_sand_cone_hole_volume

Variables:

- sand_before (gram): Mass of sand and jar before the test
- sand_after (gram): Mass of sand and jar after the test
- sand_in_cone (gram): Mass of sand that fills the cone (calibration)
- sand_density (gram/centimeter**3): Calibrated bulk density of the test sand

Values:

- unit: centimeter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 191
