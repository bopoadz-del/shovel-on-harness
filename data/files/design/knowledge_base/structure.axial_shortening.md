Source: the-shovel app/knowledge/construction_kb.json entry structure.axial_shortening @6ffec2d8; concrete technology site-experience reference; owner-supplied course material, concrete technology part 1, pp33-34
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Elastic axial shortening of a member

Entry structure.axial_shortening (formula, construction.concrete).

Elastic shortening (or elongation) of an axially loaded member dL = P x L / (A x E), with E the concrete modulus (the course gives Ec = 15000 sqrt(f'c) in kg/cm2). Consistent units: P in N, L in mm, A in mm2, E in N/mm2 give dL in mm. Creep adds to this under sustained load. Site-practice knowledge from course material; not a code or standard requirement.

Expression: axial_load*member_length/(section_area*elastic_modulus)
Formula here: enterprise.structure_axial_shortening

Variables:

- axial_load (newton): Axial load P on the member
- member_length (millimeter): Member length L
- section_area (millimeter**2): Cross-section area A
- elastic_modulus (N/mm**2): Modulus of elasticity E

Values:

- unit: millimeter

Applies to: construction.concrete. Region specific: False. Project specific: False.
