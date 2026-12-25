Source: the-shovel app/knowledge/construction_kb.json entry ground_improvement.dynamic_compaction_vibration_radius @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 1, p33
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Dynamic compaction: radius beyond which vibration is not harmful

Entry ground_improvement.dynamic_compaction_vibration_radius (formula, construction.roads).

R = 130 x sqrt(M x H), with M the falling mass in tonnes and H the drop height in metres; R in metres is the distance beyond which the course states there is no harmful vibration. The coefficient 130 is the course's empirical constant (it carries the unit m per sqrt(t x m)); the pairing depth formula is ground_improvement.dynamic_compaction. WORKED EXAMPLE: M = 25 t, H = 20 m: 130 x sqrt(500) = 2,907 m, printed 2.9 km. Site-practice knowledge from course material; not a code or standard requirement.

Expression: 130 * sqrt(M * H)
Formula here: enterprise.ground_improvement_dynamic_compaction_vibration_radius

Variables:

- M (tonne): Falling (pounder) mass
- H (meter): Drop height

Values:

- unit: meter

Applies to: construction.roads. Region specific: False. Project specific: False.
