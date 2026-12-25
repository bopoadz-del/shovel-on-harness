Source: the-shovel app/knowledge/construction_kb.json entry highrise.pt_floor_five_day_cycle_chart @6ffec2d8; high-rise construction site-experience reference; owner-supplied course material, high-rise structure part 3, p10
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Post-tensioned floor: five-day cycle bar chart (quarter-day cells)

Entry highrise.pt_floor_five_day_cycle_chart (table, construction.buildings).

Bar positions of a post-tensioned floor cycle chart titled a five-day cycle time program: columns, slab formwork, anchorages, steel and tendons, concrete, stripping, grouting, and the next floor's column formwork. Each printed day column is divided into four equal cells; a bar is given as its day column and its first and last cell (1-4). The chart does not print what time one cell stands for. Two rows (strip edge, stress tendon) carry no bar on the chart and are recorded as such, not given a position. Day columns after the fifth hold the floor's tail activities overlapping the next cycle. Step references are as printed. Site-practice knowledge from course material; not a code or standard requirement.

Columns:

- chart_row (no unit): Row order on the chart, top to bottom
- step_ref (no unit): Step reference as printed (blank where none is printed)
- activity (no unit): Activity as printed
- bar_printed (no unit): False where the chart row carries no bar
- day (no unit): Printed day column number of this bar segment
- first_quarter (no unit): First of the four cells of the day column the bar covers (1-4)
- last_quarter (no unit): Last of the four cells of the day column the bar covers (1-4)

| chart_row | step_ref | activity | bar_printed | day | first_quarter | last_quarter |
|---|---|---|---|---|---|---|
| 1 |  | Column Formwork | True | 1 | 1 | 2 |
| 2 |  | Column Reinforcement | True | 1 | 2 | 3 |
| 2 |  | Column Reinforcement | True | 2 | 1 | 2 |
| 3 |  | Concrete Columns | True | 2 | 2 | 4 |
| 4 | 1.2 | Slab Formwork | True | 3 | 1 | 4 |
| 4 | 1.2 | Slab Formwork | True | 4 | 1 | 1 |
| 5 | 3 | Fix Anchorage | True | 4 | 1 | 2 |
| 6 | 4-7 | Steel and Tendons | True | 4 | 1 | 4 |
| 7 | 8 | Concrete | True | 5 | 1 | 3 |
| 8 | 9,10 | Strip Edge | False |  |  |  |
| 9 | 12 | Stress Tendon | False |  |  |  |
| 10 | 13 | Strip Forms and Back props | True | 8 | 1 | 4 |
| 11 | 14 | Grout and Finish | True | 9 | 1 | 3 |
| 12 |  | Column Formwork | True | 6 | 1 | 3 |
| 12 |  | Column Formwork | True | 9 | 1 | 3 |

Applies to: construction.buildings. Region specific: False. Project specific: False.
