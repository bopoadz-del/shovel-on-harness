Source: the-shovel app/knowledge/construction_kb.json entry earthworks.grader_volume_rate @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26-30
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Grader output in volume from its area rate and the layer thickness

Entry earthworks.grader_volume_rate (formula, construction.roads).

Grader volume rate (m3/hr) = grader area rate (m2/hr) x compacted layer thickness (m), used to size graders against a volume target. WORKED EXAMPLES (course fleet studies): 750 m2/hr at 0.25 m = 187.5 m3/hr (printed 187); 700 m2/hr at 0.25 m = 175 m3/hr. Site-practice knowledge from course material; not a code or standard requirement. The layer thickness is in metres (0.25 for 250 mm); a thickness above 2 m, such as 250 given as millimetres, is refused naming metres, and so is a rate or thickness of 0 or less.

Expression: grader_area_rate * layer_thickness
Formula here: enterprise.earthworks_grader_volume_rate

Variables:

- grader_area_rate (meter**2/hour): Grader spreading/levelling rate per hour
- layer_thickness (meter): Compacted layer thickness in metres (0.25 for 250 mm)

Values:

- unit: meter**3/hour

Applies to: construction.roads. Region specific: False. Project specific: False.
