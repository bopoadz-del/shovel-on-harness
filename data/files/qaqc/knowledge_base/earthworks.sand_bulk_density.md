Source: the-shovel app/knowledge/construction_kb.json entry earthworks.sand_bulk_density @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p14
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Calibrated bulk density of the sand-cone sand

Entry earthworks.sand_bulk_density (formula, construction.roads).

Sand bulk density = mass of sand filling the calibration container / container volume (the calibration step of the sand-cone field density test; the course's lb-unit form is W1 = 62.427 W2 / V1, with V1 from the water calibration). The result feeds earthworks.sand_cone_hole_volume. Masses in g and volume in cm3 give g/cm3 (= t/m3). Site-practice knowledge from course material; not a code or standard requirement.

Expression: sand_mass / container_volume
Formula here: enterprise.earthworks_sand_bulk_density

Variables:

- sand_mass (gram): Mass of sand filling the calibration container
- container_volume (centimeter**3): Calibrated volume of the container

Values:

- unit: gram/centimeter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
