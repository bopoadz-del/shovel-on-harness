Source: the-shovel app/knowledge/construction_kb.json entry asphalt.haul_ton_km @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p36 and p40
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Ton-kilometres of asphalt haulage

Entry asphalt.haul_ton_km (formula, construction.roads).

Ton-km = asphalt quantity laid (t) x average haul distance (km) from the plant, per course layer; the monthly summary of asphalt operations reports it with the tonnage laid and the average haul distance. Site-practice knowledge from course material; not a code or standard requirement. Refused: a negative quantity laid (0 is a real period figure and gives 0 t-km) and an average haul distance of 0 or less (asphalt is hauled from a plant, so the distance is more than 0 km).

Expression: quantity_laid * average_haul_distance
Formula here: enterprise.asphalt_haul_ton_km

Variables:

- quantity_laid (tonne): Asphalt laid in the period
- average_haul_distance (kilometer): Average haul distance from plant to laying point

Values:

- unit: tonne*kilometer

Applies to: construction.roads. Region specific: False. Project specific: False.
