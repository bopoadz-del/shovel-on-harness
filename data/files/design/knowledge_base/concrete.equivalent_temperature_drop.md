Source: the-shovel app/knowledge/construction_kb.json entry concrete.equivalent_temperature_drop @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, p35
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Temperature drop equivalent to a strain

Entry concrete.equivalent_temperature_drop (formula, construction.concrete).

Thermal strain = alpha x dT, so a strain (for example a shrinkage strain) equals a temperature drop dT = strain / alpha. The course quotes alpha 7.2e-6 to 10.8e-6 per C, 10e-6 per C usually used; alpha is an input. Site-practice knowledge from course material; not a code or standard requirement.

Expression: strain/thermal_coefficient
Formula here: enterprise.concrete_equivalent_temperature_drop

Variables:

- strain (dimensionless): Strain to express as a temperature change
- thermal_coefficient (1/delta_degC): Coefficient of thermal expansion alpha

Values:

- unit: delta_degC

Applies to: construction.concrete. Region specific: False. Project specific: False.
