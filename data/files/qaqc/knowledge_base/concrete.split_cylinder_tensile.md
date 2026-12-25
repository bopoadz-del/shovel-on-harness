Source: the-shovel app/knowledge/construction_kb.json entry concrete.split_cylinder_tensile @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, pp36-37
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Splitting tensile strength of a cylinder

Entry concrete.split_cylinder_tensile (formula, construction.concrete).

Splitting tensile strength f = 2P / (pi x D x L), cylinder loaded along its full length (course standard cylinder 15 cm dia x 30 cm). P in kgf and lengths in cm give kgf/cm2. Site-practice knowledge from course material; not a code or standard requirement.

Expression: 2*failure_load/(pi*cylinder_diameter*cylinder_length)
Formula here: enterprise.concrete_split_cylinder_tensile

Variables:

- failure_load (kilogram_force): Load P at splitting failure
- cylinder_diameter (centimeter): Cylinder diameter D
- cylinder_length (centimeter): Cylinder length L

Values:

- unit: kilogram_force/centimeter**2

Applies to: construction.concrete. Region specific: False. Project specific: False.
