Source: the-shovel app/knowledge/construction_kb.json entry earthworks.compaction_water @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p27-28
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Water to add for compaction per day

Entry earthworks.compaction_water (formula, construction.roads).

Water to add (t/day) = daily fill quantity x material density x (optimum moisture - natural moisture) / 100, moisture in percent. A negative result means the fill is wetter than optimum: no water is added and the fill needs drying out, which this formula does not size. Water per hour = daily water / working hours; tankers = water per hour / (tanker load x trips per hour) rounded up (equipment.cycle_production then equipment.machines_required, with the tanker load in t). The optimum moisture is in percent (8 for 8 %); a fraction such as 0.08 is refused, and so is a negative moisture, an optimum moisture of 0 (a soil compacts best with some water, so its laboratory optimum is more than 0) and an optimum moisture above 100 (more water than dry soil by mass is not a compactable fill). The natural moisture has no upper bound: a wet clay or peat can hold more than 100 percent. A natural moisture under 1 is read as under 1 percent (0.5 for half a percent), not as a fraction. A daily quantity or density of 0 or less is refused, and so is a density above 3 t/m3 (a kg/m3 figure such as 2000 is refused naming t/m3). Site-practice knowledge from course material; not a code or standard requirement.

Expression: daily_quantity * density * (optimum_moisture - natural_moisture) / 100
Formula here: enterprise.earthworks_compaction_water

Variables:

- daily_quantity (meter**3): Fill quantity placed per day
- density (tonne/meter**3): Material density the daily quantity is measured at
- optimum_moisture (percent): Optimum moisture content (laboratory)
- natural_moisture (percent): Natural moisture content of the fill

Values:

- unit: tonne

Applies to: construction.roads. Region specific: False. Project specific: False.
