Source: the-shovel app/knowledge/construction_kb.json entry concrete.grade_selection @6ffec2d8; concrete construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Concrete grade selection by structural element

Entry concrete.grade_selection (rule, construction.concrete).

Select compressive strength grade by element function. Core walls, columns and other primary vertical load-bearing elements typically use high-strength concrete in the 60 / 80 / 100 N/mm2 range, with the higher grades reserved for the most heavily loaded lower-storey columns. Suspended and ground slabs are typically 40-55 N/mm2. Always confirm against the structural designer's specification and mix-design trials; grade also interacts with durability/exposure class.

Values:

- core_columns_grades_Nmm2: [60, 80, 100]
- slabs_grade_range_Nmm2: [40, 55]
- unit: N/mm2

Remediation:

- Confirm the element classification (core/column vs slab) before assigning a grade.
- Cross-check the selected grade against the structural drawings and the project specification.
- Verify the grade is achievable by field trial mix before production.

Applies to: construction.concrete, construction.buildings. Region specific: False. Project specific: False.
