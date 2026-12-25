Source: the-shovel app/knowledge/construction_kb.json entry thermal.monitoring_protocol @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Mass-concrete thermal monitoring protocol

Entry thermal.monitoring_protocol (checklist, construction.buildings).

Thermocouple monitoring protocol for mass-concrete pours, used to enforce thermal.core_temp_limit and thermal.gradient_limit.

Values:

- thermocouple_spacing_mm: 300
- directions: 3
- reading_interval: hourly
- min_duration_days: 7
- unit: mixed

Checklist:

- Embed thermocouples at 300 mm spacing through the pour depth.
- Monitor in 3 directions (e.g. core, mid, surface / orthogonal axes) to capture the gradient.
- Log readings hourly.
- Continue monitoring for at least 7 days (until peak has passed and the differential is falling).
- Compare against thermal.core_temp_limit (<=70 degC) and thermal.gradient_limit (<=20 degC); act on cooling/insulation if breached.

Applies to: construction.buildings, construction.concrete. Region specific: False. Project specific: False.
