Source: the-shovel app/knowledge/construction_kb.json entry equipment.shift_quantity @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p24-28
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Share of the daily output for one shift

Entry equipment.shift_quantity (formula, construction.roads).

Shift quantity = daily output x shift hours / working hours per day (the course splits a 20 h day as 11 h day shift and 9 h night shift). The hourly rate is then the same on every shift: shift quantity / shift hours = daily output / working hours per day. Site-practice knowledge from course material; not a code or standard requirement. Refused: a daily output of 0 or less, and shift hours or working hours per day of 0 or less or above 24.

Expression: daily_quantity * shift_hours / hours_per_day
Formula here: enterprise.equipment_shift_quantity

Variables:

- daily_quantity (meter**3/day): Required daily output
- shift_hours (hour): Working hours of this shift
- hours_per_day (hour): Working hours per day, all shifts

Values:

- unit: meter**3

Applies to: construction.roads. Region specific: False. Project specific: False.
