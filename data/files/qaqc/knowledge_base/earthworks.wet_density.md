Source: the-shovel app/knowledge/construction_kb.json entry earthworks.wet_density @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p11 (formula p9-10)
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Wet (bulk) density from a weighed sample of known volume

Entry earthworks.wet_density (formula, construction.roads).

Wet density = (mass of container + soil - mass of container) / volume. In the compaction (Proctor) test the container is the mould and the volume is the mould volume; in the sand-replacement field test the soil from the hole is weighed net (container_mass = 0, stated) and the volume is the hole volume (earthworks.sand_cone_hole_volume). Masses in g and volume in cm3 give g/cm3, numerically equal to Mg/m3 (t/m3). WORKED EXAMPLE (compaction worksheet, point 1): (8764 - 4562) / 2114 = 1.988 Mg/m3. The worksheet prints no unit on the mould volume; cm3 is inferred from the result. Site-practice knowledge from course material; not a code or standard requirement.

Expression: (gross_mass - container_mass) / volume
Formula here: enterprise.earthworks_wet_density

Variables:

- gross_mass (gram): Mass of container (mould) plus wet soil
- container_mass (gram): Mass of the empty container (mould); 0 when the soil is weighed net
- volume (centimeter**3): Volume the soil occupies (mould volume or test-hole volume)

Values:

- unit: megagram/meter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180
