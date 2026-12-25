Source: the-shovel app/knowledge/construction_kb.json entry equipment.truck_cycle_time @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2 p24 and section 3, p26
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Haul truck cycle time

Entry equipment.truck_cycle_time (formula, construction.roads).

Truck cycle time (min) = fixed time + 60 x haul distance / loaded speed + 60 x return distance / empty speed. The fixed time is loading + manoeuvre at the tip + weighing (the course's borrow-pit example: 6 + 3 + 3 = 12 min) and is an input, not assumed. Distances in km, speeds in km/hr; 60 converts hours to minutes. Course average speeds (loaded / empty): asphalt road 65 / 75, well graded and compacted 45 / 50, fair haul road 35 / 40, narrow poorly graded dusty 25 / 30 km/hr. Trips per hour and hourly output follow from equipment.cycle_production. Site-practice knowledge from course material; not a code or standard requirement.

Expression: fixed_time + 60 * haul_distance / loaded_speed + 60 * return_distance / empty_speed
Formula here: enterprise.equipment_truck_cycle_time

Variables:

- fixed_time (minute): Fixed time per cycle: loading + manoeuvre + weighing/tipping
- haul_distance (kilometer): One-way loaded haul distance
- loaded_speed (kilometer/hour): Average loaded speed
- return_distance (kilometer): Empty return distance
- empty_speed (kilometer/hour): Average empty speed

Values:

- unit: minute

Applies to: construction.roads. Region specific: False. Project specific: False.
