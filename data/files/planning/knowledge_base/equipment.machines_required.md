Source: the-shovel app/knowledge/construction_kb.json entry equipment.machines_required @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p26-27
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Number of machines for a required hourly rate

Entry equipment.machines_required (formula, construction.roads).

Machines required = required hourly rate / production per machine per hour, rounded UP (a fraction of a machine is a machine); the loader also reports the unrounded quotient. Required rate = total quantity / working days / working hours per day; production per machine from equipment.cycle_production (trucks, scrapers, loaders, water tankers) or a production norm (graders in m2/hr, rollers). Both rates in the same unit. Site-practice knowledge from course material; not a code or standard requirement.

Expression: ceiling(required_rate / production_per_machine)
Formula here: enterprise.equipment_machines_required

Variables:

- required_rate (meter**3/hour): Required output per hour
- production_per_machine (meter**3/hour): Output of one machine per hour

Values:

- unit: machines

Applies to: construction.roads. Region specific: False. Project specific: False.
