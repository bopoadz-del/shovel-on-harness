# The Store pack's image with this repository's data beside it. No engine code is added or changed.
#   docker build -t kernel-harness block_store/packs/kernel_harness          (the Store pack, as it is)
#   docker build --build-arg PACK_IMAGE=kernel-harness -t shovel-on-harness .
# The company still starts empty (the pack's release gate runs again below and must pass); the data waits in
# /opt/company-data and is loaded into the running company by scripts/load_company.py.
ARG PACK_IMAGE
FROM ${PACK_IMAGE}
COPY --chown=10001:10001 data/files /opt/company-data/files
COPY --chown=10001:10001 data/permissions.json data/formulas.json data/calculator_formulas.json /opt/company-data/
COPY --chown=10001:10001 data/calculators /opt/company-data/calculators
COPY --chown=10001:10001 data/kernels /opt/company-data/kernels
RUN python scripts/release_gate.py
