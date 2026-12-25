Source: the-shovel app/knowledge/construction_kb.json entry asphalt.paving_hours @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p20 and p23
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Paver hours to lay an asphalt quantity

Entry asphalt.paving_hours (formula, construction.roads).

Paving time (hr) = asphalt tonnage to lay / paver production rate (t/hr). The rate is an input taken from the cited production norm for the layer (the course's paver norms: stabilized sub-base 280, asphalt base course 320, wearing course 240 t/hr); truck numbers follow from plant and paver capacity, paver speed and the haul distance. A tonnage or a paver rate of 0 or less is refused by name. Site-practice knowledge from course material; not a code or standard requirement.

Expression: tonnage_to_lay / paver_rate
Formula here: enterprise.asphalt_paving_hours

Variables:

- tonnage_to_lay (tonne): Asphalt (or stabilized material) to be laid
- paver_rate (tonne/hour): Paver production rate for the layer

Values:

- unit: hour

Applies to: construction.roads. Region specific: False. Project specific: False.
