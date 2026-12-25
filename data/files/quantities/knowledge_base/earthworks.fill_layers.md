Source: the-shovel app/knowledge/construction_kb.json entry earthworks.fill_layers @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p27
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Number of compacted fill layers

Entry earthworks.fill_layers (formula, construction.roads).

Layers = fill volume / (plan area x compacted layer thickness), rounded UP to a whole layer; the loader also reports the unrounded quotient. Total area to spread and compact = layers x plan area; the area rate per hour (for grader and roller counts via equipment.machines_required) = total area / (days x hours per day). Site-practice knowledge from course material; not a code or standard requirement. The layer thickness is in metres (0.25 for 250 mm); a thickness above 2 m, such as 250 given as millimetres, is refused naming metres, and so is a fill volume, area or thickness of 0 or less.

Expression: ceiling(fill_volume / (area * layer_thickness))
Formula here: enterprise.earthworks_fill_layers

Variables:

- fill_volume (meter**3): Compacted fill volume
- area (meter**2): Plan area of the fill
- layer_thickness (meter): Compacted layer thickness in metres (0.25 for 250 mm)

Values:

- unit: layers

Applies to: construction.roads. Region specific: False. Project specific: False.
