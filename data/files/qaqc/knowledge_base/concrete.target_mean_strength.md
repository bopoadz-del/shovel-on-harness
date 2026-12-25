Source: the-shovel app/knowledge/construction_kb.json entry concrete.target_mean_strength @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, p28
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Target mean strength of a concrete mix

Entry concrete.target_mean_strength (formula, construction.concrete).

Target mean strength fm = characteristic strength fk + 1.64 x standard deviation S of the test results (fk = fm - 1.64 S; 1.64 S is the current margin, the 5 % defective fractile). Strengths in N/mm2. Site-practice knowledge from course material; not a code or standard requirement.

Expression: characteristic_strength + 1.64*standard_deviation
Formula here: enterprise.concrete_target_mean_strength

Variables:

- characteristic_strength (N/mm**2): Specified characteristic 28-day strength fk (the grade)
- standard_deviation (N/mm**2): Standard deviation S of the strength test results

Values:

- unit: N/mm**2

Applies to: construction.concrete. Region specific: False. Project specific: False.
