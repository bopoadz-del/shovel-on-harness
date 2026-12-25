Source: the-shovel app/knowledge/construction_kb.json entry ground_improvement.dynamic_compaction @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Dynamic compaction improvement depth

Entry ground_improvement.dynamic_compaction (formula, construction.roads).

Depth of ground improvement from dynamic (drop-weight) compaction: D = 0.5 * sqrt(M * H), where D is improvement depth in metres, M is the bounder (tamper) mass in tonnes and H is the drop height in metres. Typical drop height H = 7-35 m; weight M = 2-50 t. The constant 0.5 carries the m / sqrt(t.m) dimensional factor. WORKED EXAMPLE: M=20 t, H=20 m gives D = 0.5 * sqrt(20*20) = 0.5 * sqrt(400) = 0.5 * 20 = 10 m. Verified via loader (result 10.0 m).

Expression: 0.5*sqrt(M*H)
Formula here: enterprise.ground_improvement_dynamic_compaction

Variables:

- M (tonne): Bounder (tamper) mass, 2-50 t
- H (meter): Drop height, 7-35 m

Values:

- unit: meter
- drop_height_m: 7-35
- weight_t: 2-50

Applies to: construction.roads. Region specific: False. Project specific: False.
