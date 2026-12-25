Source: the-shovel app/knowledge/construction_kb.json entry concrete.modulus_of_rupture_beam @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, pp36-37
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Modulus of rupture from a centre-point beam test

Entry concrete.modulus_of_rupture_beam (formula, construction.concrete).

Flexural tensile strength fr = M / Z with M = P x L / 4 (central load P at failure, span L) and Z = b x d^2 / 6. The course's standard beam is 15 x 15 cm on a 55 cm span (Z = 562.5 cm3). P in kgf and lengths in cm give kgf/cm2. Site-practice knowledge from course material; not a code or standard requirement.

Expression: (failure_load*span/4)/(beam_width*beam_depth**2/6)
Formula here: enterprise.concrete_modulus_of_rupture_beam

Variables:

- failure_load (kilogram_force): Central load P at failure
- span (centimeter): Test span L
- beam_width (centimeter): Beam width b
- beam_depth (centimeter): Beam depth d

Values:

- unit: kilogram_force/centimeter**2

Applies to: construction.concrete. Region specific: False. Project specific: False.
