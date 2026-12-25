Source: the-shovel app/knowledge/construction_kb.json entry equipment.required_daily_rate @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p24-28
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Required daily output from quantity and working days

Entry equipment.required_daily_rate (formula, construction.roads).

Required daily output = total quantity / working days. Split by shift with equipment.shift_quantity; hourly target with equipment.required_hourly_rate. Site-practice knowledge from course material; not a code or standard requirement.

Expression: total_quantity / working_days
Formula here: enterprise.equipment_required_daily_rate

Variables:

- total_quantity (meter**3): Total quantity to move or place
- working_days (day): Working days available

Values:

- unit: meter**3/day

Applies to: construction.roads. Region specific: False. Project specific: False.
