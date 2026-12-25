Source: the-shovel app/knowledge/construction_kb.json entry facade.sealant_joint_rules @6ffec2d8; high-rise construction site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Facade weatherseal joint design rules

Entry facade.sealant_joint_rules (rule, construction.buildings).

Rules for facade weatherseal (movement-joint) sealant. Minimum sealant depth 6 mm; minimum joint width 6 mm. Target width-to-depth ratio 2:1 (width twice the depth) so the bead can accommodate movement. Maximum sealant depth 15 mm. Joint widths greater than 45 mm are not recommended (use a different joint detail). Avoid eccentric anchors/fixings behind the joint - eccentricity induces prying/peel on the sealant and the substrate.

Variables:

- depth (millimeter): Sealant depth, min 6, max 15 mm
- width (millimeter): Joint width, min 6 mm, not recommended > 45 mm
- wd_ratio (dimensionless): Width:depth ratio target 2:1

Values:

- min_depth_mm: 6
- max_depth_mm: 15
- min_width_mm: 6
- max_recommended_width_mm: 45
- width_to_depth_ratio: 2:1
- unit: millimeter

Applies to: construction.buildings. Region specific: False. Project specific: False.
