Source: the-shovel app/knowledge/construction_kb.json entry equipment.cycle_production @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Hourly production of one machine from its cycle time

Entry equipment.cycle_production (formula, construction.roads).

Production per machine per hour = (60 / cycle time in minutes) x capacity per cycle; 60 / cycle time is the number of trips (cycles) per hour. The result is in the capacity's unit per hour (m3/hr for a bucket or body in m3, t/hr for a water tanker load in t). Apply any job efficiency to the cycle time or the result explicitly; none is assumed here. Machines needed follow from equipment.machines_required. Site-practice knowledge from course material; not a code or standard requirement.

Expression: 60 / cycle_time * unit_capacity
Formula here: enterprise.equipment_cycle_production

Variables:

- cycle_time (minute): Full cycle time of one machine
- unit_capacity (meter**3): Quantity moved per cycle (m3, or t for a tanker)

Values:

- unit: meter**3/hour

Applies to: construction.roads. Region specific: False. Project specific: False.
