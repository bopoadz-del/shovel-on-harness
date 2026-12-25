Source: the-shovel app/knowledge/construction_kb.json entry thermal.equilibrium_time @6ffec2d8; high-rise construction site-experience reference; owner-supplied course material, high-rise substructure and mass concrete notes, part 1 p55-56
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Mass concrete pour equilibrium time

Entry thermal.equilibrium_time (formula, construction.buildings).

Time for a mass concrete pour of full thickness X (m) to reach thermal equilibrium with ambient. Result is hours; the constant 168 carries the hour unit while (X / 1.5) is dimensionless (meter/meter): a 1.5 m thick pour takes 168 h (one week). WORKED EXAMPLES: a 1.2 m thick slab gives 168 x (1.2 / 1.5)^2 = 107.52 h; a 150 m thick dam gives 168 x 100^2 = 1,680,000 h = 10,000 weeks (about 192 years).

Expression: 168 * (X / 1.5)**2
Formula here: enterprise.thermal_equilibrium_time

Variables:

- X (meter): Full thickness of the pour (not the half-thickness)

Values:

- unit: hour

Applies to: construction.buildings, construction.concrete. Region specific: False. Project specific: False.
