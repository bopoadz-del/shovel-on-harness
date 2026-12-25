Source: the-shovel app/knowledge/construction_kb.json entry asphalt.material_overconsumption @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p35 and p39
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Material consumed beyond the theoretical quantity

Entry asphalt.material_overconsumption (formula, construction.roads).

Over-consumption = actual consumption - theoretical consumption, for one material row of the monthly asphalt material sheet (this period or cumulative). A positive result is material used beyond what the laid tonnage accounts for; a negative result means the actual figure is below theory and should be checked. Site-practice knowledge from course material; not a code or standard requirement. Refused: a negative actual or theoretical consumption (a quantity consumed is 0 or more; 0 is a real figure for a period with none).

Expression: actual_consumption - theoretical_consumption
Formula here: enterprise.asphalt_material_overconsumption

Variables:

- actual_consumption (tonne): Material actually consumed (from issues / stock count)
- theoretical_consumption (tonne): Material the laid tonnage should have used

Values:

- unit: tonne

Applies to: construction.roads. Region specific: False. Project specific: False.
