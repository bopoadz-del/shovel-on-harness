Source: the-shovel app/knowledge/construction_kb.json entry equipment.required_hourly_rate @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p24-28
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Required hourly output from quantity, days and hours per day

Entry equipment.required_hourly_rate (formula, construction.roads).

Required hourly output = total quantity / (working days x working hours per day). Equal to each shift's quantity divided by its hours (see equipment.shift_quantity). Feeds equipment.machines_required. Site-practice knowledge from course material; not a code or standard requirement.

Expression: total_quantity / (working_days * hours_per_day)
Formula here: enterprise.equipment_required_hourly_rate

Variables:

- total_quantity (meter**3): Total quantity to move or place
- working_days (day): Working days available
- hours_per_day (hour): Working hours per day, all shifts

Values:

- unit: meter**3/hour

Applies to: construction.roads. Region specific: False. Project specific: False.
