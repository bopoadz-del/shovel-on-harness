Source: the-shovel app/knowledge/construction_kb.json entry earthworks.dry_density @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p10-11, p15
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Dry density from wet density and moisture content

Entry earthworks.dry_density (formula, construction.roads).

Dry density = wet density / (1 + w / 100), the course form W = W1 / (w + 100) x 100, with w the moisture content in percent (earthworks.moisture_content). The result is in the unit of the wet density. WORKED EXAMPLES: compaction worksheet point 1: 1.988 / 1.0533 = 1.887 Mg/m3; field density position 1: 2.267 / 1.0776 = 2.104 Mg/m3 (98.7% of a 2.131 laboratory maximum via compaction.field_density). The worksheets print the unit as mg/m3; Mg/m3 is meant. Site-practice knowledge from course material; not a code or standard requirement.

Expression: wet_density / (1 + moisture_percent / 100)
Formula here: enterprise.earthworks_dry_density

Variables:

- wet_density (megagram/meter**3): Wet (bulk) density
- moisture_percent (percent): Moisture content w in percent

Values:

- unit: megagram/meter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180, AASHTO T 191
