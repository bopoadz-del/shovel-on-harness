Source: the-shovel app/knowledge/construction_kb.json entry asphalt.theoretical_bitumen @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p35 and p39
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Theoretical bitumen consumption of laid asphalt

Entry asphalt.theoretical_bitumen (formula, construction.roads).

Theoretical bitumen (t) = tonnage of asphalt laid x the course's bitumen content (% by mass of mix) / 100, per course layer. The bitumen content is an input (the course's sheet notes base 3.6 %, binder 4.15 %, wearing 4.45 %; see asphalt.bitumen_content). The monthly material sheet sets this against the bitumen actually consumed and the budget. The bitumen content is in percent (4.45 for 4.45 %); a fraction such as 0.0445 is refused. Site-practice knowledge from course material; not a code or standard requirement. Refused: a bitumen content above 100 (a part of the mix cannot exceed the whole mix) or of 0 or less (asphalt is bound by its bitumen, so the content is more than 0), and a negative tonnage laid; 0 t laid is a real period figure and gives 0 t.

Expression: tonnage_laid * bitumen_content / 100
Formula here: enterprise.asphalt_theoretical_bitumen

Variables:

- tonnage_laid (tonne): Asphalt laid in the period for one course layer
- bitumen_content (percent): Bitumen content of that course, % by mass of total mix

Values:

- unit: tonne

Applies to: construction.roads. Region specific: False. Project specific: False.
