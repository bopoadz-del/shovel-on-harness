Source: the-shovel app/knowledge/construction_kb.json entry concrete.workability_water @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, pp25-26
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Mix water beyond what hydration needs

Entry concrete.workability_water (formula, construction.concrete).

Water added for workability = mix water (w/c x cement) - water needed for hydration (hydration fraction x cement). The course states hydration needs about 20-25 % of the cement weight as water; the fraction is an input, not fixed. Cement in kg gives litres of water. Site-practice knowledge from course material; not a code or standard requirement.

Expression: water_cement_ratio*cement_content - hydration_fraction*cement_content
Formula here: enterprise.concrete_workability_water

Variables:

- water_cement_ratio (dimensionless): Free water / cement ratio of the mix
- cement_content (kilogram): Cement in the batch or per m3
- hydration_fraction (dimensionless): Water needed for hydration as a fraction of cement weight (course: 0.20-0.25)

Values:

- unit: liter

Applies to: construction.concrete. Region specific: False. Project specific: False.
