Source: the-shovel app/knowledge/construction_kb.json entry earthworks.material_properties_table @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Earthworks material properties reference table (Appendix V)

Entry earthworks.material_properties_table (reference_design, construction.roads).

Reference properties per material layer. Columns: A = Modified Proctor density (t/m3), B = Loose density (t/m3), C = Compaction (%), D = Swelling factor, E = Tipper loose quantity, F = Tipper compacted quantity. Rows -- Embankment: A=1.843, B=1.235, C=91, D=1.35, E=18, F=13.3. Sub-grade: A=1.893, B=1.301, C=93, D=1.35, E=18, F=13.3. Sub-base: A=2.18, B=1.6, C=96, D=1.31, E=18, F=13.7. (F derived as E/D, see earthworks.compacted_material; D derived as (A*C)/B with C in percent divided by 100, see earthworks.swelling_factor.)

Values:

- embankment: {"proctor_A": 1.843, "loose_density_B": 1.235, "compaction_pct_C": 91, "swelling_D": 1.35, "tipper_loose_E": 18, "tipper_compacted_F": 13.3}
- subgrade: {"proctor_A": 1.893, "loose_density_B": 1.301, "compaction_pct_C": 93, "swelling_D": 1.35, "tipper_loose_E": 18, "tipper_compacted_F": 13.3}
- subbase: {"proctor_A": 2.18, "loose_density_B": 1.6, "compaction_pct_C": 96, "swelling_D": 1.31, "tipper_loose_E": 18, "tipper_compacted_F": 13.7}

Applies to: construction.roads. Region specific: False. Project specific: False.
Standards: AASHTO T 180-93
