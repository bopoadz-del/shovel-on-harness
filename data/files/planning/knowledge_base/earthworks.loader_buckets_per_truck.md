Source: the-shovel app/knowledge/construction_kb.json entry earthworks.loader_buckets_per_truck @6ffec2d8; roads / earthworks / geotech site-experience reference; owner-supplied course material, roads and earthworks section 2, p3
Date: 2026-12-15
Currency: none stated
Credibility tier: 3

# Loader buckets needed to fill one truck

Entry earthworks.loader_buckets_per_truck (formula, construction.roads).

Number of loader passes (buckets) to fill one truck = truck body capacity / loader bucket capacity, rounded UP to a whole bucket (a part bucket is still a pass); the loader also reports the unrounded quotient. Both capacities in the same volume unit (loose m3). WORKED EXAMPLE: bucket 3.1 m3, 6-wheel truck body 18 m3: 18 / 3.1 = 5.81, say 6 buckets. Site-practice knowledge from course material; not a code or standard requirement.

Expression: ceiling(truck_capacity / bucket_capacity)
Formula here: enterprise.earthworks_loader_buckets_per_truck

Variables:

- truck_capacity (meter**3): Truck body capacity (loose volume)
- bucket_capacity (meter**3): Loader bucket capacity (loose volume)

Values:

- unit: buckets

Applies to: construction.roads. Region specific: False. Project specific: False.
