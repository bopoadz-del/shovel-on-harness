Source: the-shovel app/knowledge/construction_kb.json entry equipment.fleet_study_hourly_rate @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26-30
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Fleet study: hourly rate per hauling machine from its outputs at three haul distances

Entry equipment.fleet_study_hourly_rate (formula, construction.roads).

Fleet study method of the course: for each of the three haul distances of the study, output per machine per hour = (60 / cycle time in minutes) x load per trip; the three outputs are combined (added) into the hourly rate per machine used for the fleet count. The count follows from equipment.fleet_study_machines. This is the course's fleet study route and is kept separate from equipment.cycle_production / equipment.machines_required, which size a fleet for a single haul. Site-practice knowledge from course material; not a code or standard requirement.

Expression: 60 / cycle_time_short * unit_capacity + 60 / cycle_time_middle * unit_capacity + 60 / cycle_time_long * unit_capacity
Formula here: enterprise.equipment_fleet_study_hourly_rate

Variables:

- unit_capacity (meter**3): Quantity carried per load by one hauling machine (scraper bowl, truck body)
- cycle_time_short (minute): Full cycle time of one machine at the shortest haul distance of the study
- cycle_time_middle (minute): Full cycle time of one machine at the middle haul distance of the study
- cycle_time_long (minute): Full cycle time of one machine at the longest haul distance of the study

Values:

- unit: meter**3/hour

Applies to: construction.roads. Region specific: False. Project specific: False.
