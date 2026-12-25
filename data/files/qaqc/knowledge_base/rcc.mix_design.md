Source: the-shovel app/knowledge/construction_kb.json entry rcc.mix_design @6ffec2d8; concrete construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Roller-compacted concrete (RCC) reference mix and placement

Entry rcc.mix_design (reference_design, construction.concrete).

Reference RCC mix and placement envelope. Aggregate grading (percent passing): 38 mm = 100%, 19 mm = 67-100%, 9.5 mm = 37-75%, No.10 = 25-55%, No.40 = 15-36%, No.200 = 5-15%. Cement content approximately 5% by mass (~100 kg/m3) to be confirmed by field trial. Water content approximately 5-6%. A typical blend is 70% borrow material + 30% 25 mm aggregate + 3% filler. Transport time from plant to placement no more than 2 hours. Place in paver layers no thicker than 300 mm. Keep each layer wet-cured before the next is placed. All proportions are starting points to be validated by trial mix and field density.

Values:

- grading_percent_passing: {"38mm": [100, 100], "19mm": [67, 100], "9.5mm": [37, 75], "No.10": [25, 55], "No.40": [15, 36], "No.200": [5, 15]}
- cement_percent: 5
- cement_kg_per_m3: 100
- water_percent_range: [5, 6]
- blend: {"borrow_percent": 70, "agg_25mm_percent": 30, "filler_percent": 3}
- max_transport_hours: 2
- max_paver_layer_mm: 300

Remediation:

- Confirm cement content (~100 kg/m3) and water content by laboratory and field trial mix.
- Reject loads exceeding the 2-hour transport limit.
- Limit each compacted paver layer to 300 mm and wet-cure between layers.

Applies to: construction.concrete, construction.roads. Region specific: False. Project specific: False.
