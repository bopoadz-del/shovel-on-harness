"""Load the data of a shovel-on-harness image into its running company.

The container must have started once (the first start makes the empty company). This copies the files and their
permissions and the calculator files from /opt/company-data onto the company's volume, locks the calculators with
the harness's own command, restarts the container, and publishes the formulas
and kernels through POST /api/admin/knowledge. The admin's token is read from the environment variable named, and
is never printed.

    python scripts/load_company.py --container <name> --url http://localhost:8080 --token-env ADMIN_TOKEN
"""

from __future__ import annotations

import argparse
import io
import json
import os
import subprocess
import tarfile
import time

import httpx

DATA, COMPANY = "/opt/company-data", "/var/lib/kharness/company/data"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--container", required=True)
    ap.add_argument("--url", required=True)
    ap.add_argument("--token-env", required=True, help="the variable that holds the admin's token")
    args = ap.parse_args()
    auth = {"Authorization": f"Bearer {os.environ[args.token_env]}"}
    copy = (
        f"cp -r {DATA}/files/. {COMPANY}/files/ && cp {DATA}/permissions.json {COMPANY}/permissions.json"
        f" && mkdir -p {COMPANY}/calculators && cp -r {DATA}/calculators/. {COMPANY}/calculators/"
        f" && kharness lock-calculators --config {COMPANY}/../harness.json"
    )
    subprocess.run(["docker", "exec", args.container, "sh", "-c", copy], check=True, capture_output=True)
    subprocess.run(["docker", "restart", args.container], check=True, capture_output=True)
    for _ in range(120):
        try:
            if httpx.get(args.url + "/api/health", timeout=2).status_code == 200:
                break
        except httpx.HTTPError:
            time.sleep(0.5)
    packed = subprocess.run(["docker", "exec", args.container, "tar", "-C", DATA, "-cf", "-", "formulas.json", "calculator_formulas.json", "kernels/enterprise"], check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(packed)) as tar:
        files = [("files", (m.name.rsplit("/", 1)[-1], tar.extractfile(m).read(), "application/json")) for m in tar.getmembers() if m.isfile()]
    loaded = httpx.post(args.url + "/api/admin/knowledge", headers=auth, files=files, data={"publish": "true"}, timeout=600).json()
    known = httpx.get(args.url + "/api/admin/knowledge", headers=auth, timeout=60).json()
    seen = len(httpx.get(args.url + "/api/files", headers=auth, timeout=60).json())
    print(json.dumps({"published": loaded.get("published"), "errors": loaded.get("errors"), "files": seen, "formulas": len(known["formulas"]), "kernels": len(known["kernels"])}))
    return 0 if loaded.get("published") and not loaded.get("errors") else 1


if __name__ == "__main__":
    raise SystemExit(main())
