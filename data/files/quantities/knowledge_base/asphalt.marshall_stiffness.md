Source: the-shovel app/knowledge/construction_kb.json entry asphalt.marshall_stiffness @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 3, p12 and p13
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Marshall stiffness of an asphalt mix

Entry asphalt.marshall_stiffness (formula, construction.roads).

Marshall stiffness (kg/mm) = Marshall stability (kg) / Marshall flow (mm), the quotient behind the course's mix requirement of at least 500 kg/mm for base, binder and wearing courses (with stability at least 1000 kg and flow 2-4 mm). The course's mix design result, stability 1633 kg at flow 2.6 mm, gives about 628 kg/mm. Site-practice knowledge from course material; not a code or standard requirement. Refused: a stability or a flow of 0 or less (both are measured positive at failure), and a flow above 8 mm, twice the top of the 2-4 mm range (a figure such as 150 is a reading in another unit, not millimetres).

Expression: marshall_stability / marshall_flow
Formula here: enterprise.asphalt_marshall_stiffness

Variables:

- marshall_stability (kilogram_force): Marshall stability of the compacted specimen
- marshall_flow (millimeter): Marshall flow at failure

Values:

- unit: kilogram_force/millimeter

Applies to: construction.roads. Region specific: False. Project specific: False.
