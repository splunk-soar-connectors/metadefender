# Copyright (c) 2016-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.
#
#
from soar_sdk.app import App
from soar_sdk.logging import getLogger

from .actions.file_reputation import (
    FileReputationOutput,
    FileReputationSummary,
    file_reputation,
    render_scan_details,
)
from .actions.ip_reputation import (
    IpReputationOutput,
    IpReputationSummary,
    ip_reputation,
)
from .asset import Asset
from .client import get_client, get_json


logger = getLogger()

app = App(
    name="Metadefender",
    app_type="reputation",
    logo="logo_opswatmetadefender.svg",
    logo_dark="logo_opswatmetadefender_dark.svg",
    product_vendor="OPSWAT",
    product_name="Metadefender",
    publisher="Splunk",
    appid="650d2167-b32d-4624-b5ba-374df0e6f0ea",
    fips_compliant=True,
    asset_cls=Asset,
)


@app.test_connectivity()
def test_connectivity(asset: Asset) -> None:
    """Validates the asset configuration for connectivity."""
    logger.progress("Querying Metadefender...")
    with get_client(asset.api_key) as client:
        get_json(client, "ip", "8.8.8.8")
    logger.info("Test Connectivity succeeded")


app.action(
    identifier="ip_reputation",
    description="Gets information about an IP",
    action_type="investigate",
    read_only=True,
    render_as="table",
    output_class=IpReputationOutput,
    summary_type=IpReputationSummary,
)(ip_reputation)

app.register_action(
    file_reputation,
    identifier="file_reputation",
    description="Gets information about a hash",
    verbose="If additional_info is checked, additional_details will be populated with available data.",
    action_type="investigate",
    read_only=True,
    output_class=FileReputationOutput,
    summary_type=FileReputationSummary,
    view_handler=render_scan_details,
    view_template="scan_details.html",
)


if __name__ == "__main__":
    app.cli()
