Source: the-shovel app/knowledge/construction_kb.json entry equipment.fleet_study_machines @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26-30
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Fleet study: number of hauling machines by the course's route

Entry equipment.fleet_study_machines (formula, construction.roads).

Fleet study method of the course: machines = required hourly rate / hourly rate per machine, rounded UP, where the rate per machine is the combined output at the study's three haul distances (equipment.fleet_study_hourly_rate) and the required hourly rate is the cut quantity over the working days and all shift hours (equipment.required_hourly_rate). The loader also reports the unrounded quotient. Site-practice knowledge from course material; not a code or standard requirement.

Expression: ceiling(required_rate / (60 / cycle_time_short * unit_capacity + 60 / cycle_time_middle * unit_capacity + 60 / cycle_time_long * unit_capacity))
Formula here: enterprise.equipment_fleet_study_machines

Variables:

- required_rate (meter**3/hour): Required output per hour, all shifts
- unit_capacity (meter**3): Quantity carried per load by one hauling machine (scraper bowl, truck body)
- cycle_time_short (minute): Full cycle time of one machine at the shortest haul distance of the study
- cycle_time_middle (minute): Full cycle time of one machine at the middle haul distance of the study
- cycle_time_long (minute): Full cycle time of one machine at the longest haul distance of the study

Values:

- unit: machines

Applies to: construction.roads. Region specific: False. Project specific: False.
