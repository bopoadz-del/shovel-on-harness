Source: the-shovel app/knowledge/construction_kb.json entry earthworks.moisture_content @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p10-11
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Moisture content from container weighings

Entry earthworks.moisture_content (formula, construction.roads).

Moisture content w (%) = (A - B) / (B - C) x 100, where A = container + wet soil, B = container + oven-dry soil, C = container. Used by both the laboratory compaction test and the field density test. WORKED EXAMPLE (compaction worksheet, point 1): (117.0 - 111.9) / (111.9 - 16.2) x 100 = 5.33%, printed 5.3. Site-practice knowledge from course material; not a code or standard requirement.

Expression: (wet_with_container - dry_with_container) / (dry_with_container - container_mass) * 100
Formula here: enterprise.earthworks_moisture_content

Variables:

- wet_with_container (gram): A: container plus wet soil
- dry_with_container (gram): B: container plus oven-dry soil
- container_mass (gram): C: empty container

Values:

- unit: percent

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180, AASHTO T 191
