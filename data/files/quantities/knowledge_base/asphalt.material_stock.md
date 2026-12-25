Source: the-shovel app/knowledge/construction_kb.json entry asphalt.material_stock @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p35 and p18
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Material in stock on the asphalt material sheet

Entry asphalt.material_stock (formula, construction.roads).

Quantity in stock = cumulative quantity received - cumulative actual consumption, for one material row of the monthly asphalt material sheet. The course's plant rules stop production on any shortage, so the stock is tracked for every material (bitumen grades, cutback, emulsion, diesel, aggregate sizes). Site-practice knowledge from course material; not a code or standard requirement. Refused: a negative cumulative received or consumed quantity (0 is a real figure before the first delivery or issue). A negative stock result means more was consumed than received and the records should be checked.

Expression: cumulative_received - cumulative_consumption
Formula here: enterprise.asphalt_material_stock

Variables:

- cumulative_received (tonne): Quantity received since the start, weighbridge-checked
- cumulative_consumption (tonne): Quantity actually consumed since the start

Values:

- unit: tonne

Applies to: construction.roads. Region specific: False. Project specific: False.
