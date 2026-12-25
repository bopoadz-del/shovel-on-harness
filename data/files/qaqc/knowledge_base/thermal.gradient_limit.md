Source: the-shovel app/knowledge/construction_kb.json entry thermal.gradient_limit @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Mass-concrete core-to-surface temperature differential limit = 20 degC

Entry thermal.gradient_limit (threshold, construction.buildings).

The temperature differential between the concrete core and its surface (T_core - T_surface) must be kept at or below 20 degC to control thermal-gradient cracking. Pair with thermal.core_temp_limit (absolute 70 degC cap) and thermal.monitoring_protocol.

Variables:

- T_core (degC): Core temperature
- T_surface (degC): Surface temperature

Values:

- value: 20
- unit: degC
- criterion: T_core - T_surface <= 20

Applies to: construction.buildings, construction.concrete. Region specific: False. Project specific: False.
