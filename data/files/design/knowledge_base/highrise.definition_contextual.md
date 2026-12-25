Source: the-shovel app/knowledge/construction_kb.json entry highrise.definition_contextual @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# High-rise definition is contextual, not a fixed constant

Entry highrise.definition_contextual (rule, construction.buildings).

There is no single universal floor-count that defines a 'high-rise'. The threshold is jurisdiction- and era-dependent (driven by the local fire-fighting reach, life-safety code, and structural/wind design regime of the day). Treat the floor-count cut-off as a PARAMETER to be looked up per code/era, never as a hard-coded constant. Take the local authority's current definition; do not transfer a number to another city or another code cycle.

Variables:

- floor_count_threshold (floors): Jurisdiction/era-dependent cut-off above which a building is treated as high-rise; look up per local code, do not assume

Values:

- unit: floors
- note: parameter, not a constant

Applies to: construction.buildings. Region specific: False. Project specific: False.
