Source: the-shovel app/knowledge/construction_kb.json entry earthworks.grading_area_rate @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26-30
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Area to grade and roll per working hour over the whole fill

Entry earthworks.grading_area_rate (formula, construction.roads).

Area rate (m2/hr) = number of layers x fill area (m2) / (working days x working hours per day); dividing it by one grader's area rate gives the graders needed (equipment.machines_required), and the course pairs one roller with every two graders. WORKED EXAMPLES (course fleet studies): 19 layers x 2,000,000 m2 / (210 x 20) = 9,047.6 m2/hr (printed 9,048); 20 layers x 2,000,000 m2 / (210 x 20) = 9,523.8 m2/hr (printed 9,524). Site-practice knowledge from course material; not a code or standard requirement.

Expression: layer_count * fill_area / (working_days * hours_per_day)
Formula here: enterprise.earthworks_grading_area_rate

Variables:

- layer_count (dimensionless): Number of compacted layers (earthworks.fill_layers)
- fill_area (meter**2): Plan area of the fill
- working_days (day): Working days in the programme
- hours_per_day (hour/day): Working hours per day, all shifts

Values:

- unit: meter**2/hour

Applies to: construction.roads. Region specific: False. Project specific: False.
