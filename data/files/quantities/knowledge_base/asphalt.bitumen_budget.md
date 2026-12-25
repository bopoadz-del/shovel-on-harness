Source: the-shovel app/knowledge/construction_kb.json entry asphalt.bitumen_budget @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p35 and p39
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Budgeted bitumen for laid asphalt

Entry asphalt.bitumen_budget (formula, construction.roads).

Budget bitumen (t) = tonnage of asphalt laid x the budget allowance (%) / 100. The allowance is an input and depends on the bitumen grade (the course's sheet notes 4.5 % for 60/70 and 4.8 % for 40/50). The material sheet sets the budget against theoretical and actual consumption. The allowance is in percent (4.5 for 4.5 %); a fraction such as 0.045 is refused. Site-practice knowledge from course material; not a code or standard requirement. Refused: an allowance above 100 (a part of the mix cannot exceed the whole mix) or of 0 or less (a budget for an asphalt mix allows for its bitumen, so the allowance is more than 0), and a negative tonnage laid; 0 t laid is a real period figure and gives 0 t.

Expression: tonnage_laid * budget_allowance / 100
Formula here: enterprise.asphalt_bitumen_budget

Variables:

- tonnage_laid (tonne): Asphalt laid in the period
- budget_allowance (percent): Budget bitumen allowance for the grade used, % of mix

Values:

- unit: tonne

Applies to: construction.roads. Region specific: False. Project specific: False.
