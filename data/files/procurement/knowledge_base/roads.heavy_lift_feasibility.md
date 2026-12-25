Source: the-shovel app/knowledge/construction_kb.json entry roads.heavy_lift_feasibility @6ffec2d8; roads / earthworks / geotech site-experience reference
Date: 2026-12-15
Currency: none stated
Credibility tier: 4

# Heavy-lift required capacity per crane

Entry roads.heavy_lift_feasibility (formula, construction.roads).

Required lifted capacity per crane for a multi-crane (tandem) beam erection = beam weight x rigging factor / number of cranes. The rigging factor de-rates for spreader beams, slings and dynamic effects. Worked example: beam_wt=66.6 T, rigging_factor=1.1, n_cranes=2 gives 36.63 T per crane. The lift is feasible only if this value is below each crane's rated capacity at the actual boom length and radius (e.g. a rated 52.30 T at the lift configuration leaves margin over 36.63 T).

Expression: beam_wt * rigging_factor / n_cranes
Formula here: enterprise.roads_heavy_lift_feasibility

Variables:

- beam_wt (ton): Beam (girder) weight
- rigging_factor (dimensionless): De-rating multiplier for rigging, spreader and dynamic effects
- n_cranes (dimensionless): Number of cranes sharing the lift

Values:

- unit: ton

Remediation:

- Compare the per-crane required capacity against the crane's rated-load chart at the actual boom/radius.
- Keep a margin; do not plan a lift at 100% of rated capacity.

Applies to: construction.roads. Region specific: False. Project specific: False.
